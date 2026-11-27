"""SQLite design log (BRIEF section 7: log every design with inputs, code version, results)."""
from __future__ import annotations

import json
import sqlite3
import subprocess
from pathlib import Path

SCHEMA = """
PRAGMA foreign_keys = ON;
CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value TEXT NOT NULL);
-- one optimiser/search run (checkpointed; can be killed any time)
CREATE TABLE IF NOT EXISTS runs (
  id INTEGER PRIMARY KEY,
  started_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  ended_at TEXT,
  kind TEXT NOT NULL,                 -- baseline | search | validation | finalist
  code_version TEXT NOT NULL,         -- git commit, +dirty if uncommitted
  model_version TEXT,
  spec_lock_ok INTEGER NOT NULL,      -- hash lock verified at start (1/0)
  status TEXT NOT NULL DEFAULT 'running'  -- running | done | killed | failed
);
-- one candidate design
CREATE TABLE IF NOT EXISTS designs (
  id INTEGER PRIMARY KEY,
  run_id INTEGER NOT NULL REFERENCES runs(id),
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now')),
  architecture TEXT NOT NULL,         -- open | duct | contra | multi | tip-drive | other
  params_json TEXT NOT NULL,          -- all inputs
  holdout INTEGER NOT NULL DEFAULT 0, -- 1 = never seen by the optimiser
  on_bound INTEGER NOT NULL DEFAULT 0,        -- sits on a variable bound
  outside_validated_range INTEGER NOT NULL DEFAULT 0,
  verification TEXT NOT NULL DEFAULT 'UNVERIFIED'  -- UNVERIFIED | CFD | FEA | CFD+FEA
);
-- who computed it: the optimiser's own model, or the referee (trust metric = gap)
CREATE TABLE IF NOT EXISTS evaluations (
  id INTEGER PRIMARY KEY,
  design_id INTEGER NOT NULL REFERENCES designs(id),
  evaluator TEXT NOT NULL CHECK (evaluator IN ('optimiser','referee','external')),
  evaluator_version TEXT NOT NULL,
  electrical_power_w REAL,
  thrust_n REAL,
  mass_kg REAL,
  results_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ','now'))
);
-- per-requirement outcome with uncertainty (R1..R12)
CREATE TABLE IF NOT EXISTS requirement_results (
  evaluation_id INTEGER NOT NULL REFERENCES evaluations(id),
  req_id TEXT NOT NULL,               -- R1..R12
  value REAL,
  limit_value REAL,
  margin REAL,
  uncertainty REAL,
  passed INTEGER NOT NULL,
  PRIMARY KEY (evaluation_id, req_id)
);
CREATE TABLE IF NOT EXISTS validation_cases (
  id INTEGER PRIMARY KEY,
  run_id INTEGER REFERENCES runs(id),
  case_name TEXT NOT NULL,
  passed INTEGER NOT NULL,
  detail TEXT
);
CREATE INDEX IF NOT EXISTS ix_designs_run ON designs(run_id);
CREATE INDEX IF NOT EXISTS ix_eval_design ON evaluations(design_id);

-- trust metric: relative gap optimiser vs referee, per design
CREATE VIEW IF NOT EXISTS model_gap AS
SELECT d.id AS design_id, d.run_id,
       o.electrical_power_w AS opt_power_w, r.electrical_power_w AS ref_power_w,
       ABS(o.electrical_power_w - r.electrical_power_w) / r.electrical_power_w AS rel_gap
FROM designs d
JOIN evaluations o ON o.design_id = d.id AND o.evaluator = 'optimiser'
JOIN evaluations r ON r.design_id = d.id AND r.evaluator = 'referee'
WHERE r.electrical_power_w > 0;
"""


def code_version(root: Path) -> str:
    try:
        sha = subprocess.run(["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
                             capture_output=True, text=True, check=True).stdout.strip()
        dirty = subprocess.run(["git", "-C", str(root), "status", "--porcelain"],
                               capture_output=True, text=True, check=True).stdout.strip()
        return sha + ("+dirty" if dirty else "")
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def connect(path: Path | str) -> sqlite3.Connection:
    con = sqlite3.connect(str(path))
    con.row_factory = sqlite3.Row
    con.executescript(SCHEMA)
    con.execute("INSERT OR IGNORE INTO meta VALUES ('schema_version','1')")
    con.commit()
    return con


def start_run(con: sqlite3.Connection, kind: str, version: str, lock_ok: bool, model_version: str | None = None) -> int:
    cur = con.execute("INSERT INTO runs (kind, code_version, model_version, spec_lock_ok) VALUES (?,?,?,?)",
                      (kind, version, model_version, int(lock_ok)))
    con.commit()
    return int(cur.lastrowid)


def add_design(con: sqlite3.Connection, run_id: int, architecture: str, params: dict, **flags: int) -> int:
    cur = con.execute(
        "INSERT INTO designs (run_id, architecture, params_json, holdout, on_bound, outside_validated_range) "
        "VALUES (?,?,?,?,?,?)",
        (run_id, architecture, json.dumps(params, sort_keys=True), flags.get("holdout", 0),
         flags.get("on_bound", 0), flags.get("outside_validated_range", 0)))
    con.commit()
    return int(cur.lastrowid)


def add_evaluation(con: sqlite3.Connection, design_id: int, evaluator: str, version: str, *,
                   power_w: float | None = None, thrust_n: float | None = None,
                   mass_kg: float | None = None, results: dict | None = None) -> int:
    cur = con.execute(
        "INSERT INTO evaluations (design_id, evaluator, evaluator_version, electrical_power_w, thrust_n, mass_kg, results_json) "
        "VALUES (?,?,?,?,?,?,?)",
        (design_id, evaluator, version, power_w, thrust_n, mass_kg, json.dumps(results or {}, sort_keys=True)))
    con.commit()
    return int(cur.lastrowid)
