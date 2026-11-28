"""First-loop runner (proposals/05). Checkpointed after every batch, logs every design to SQLite, QPROP cross-check of the top designs,
stop rules from BRIEF section 11. The gates (pause, window, lock, idle) are checked by the caller (`proploop loop` -> cli.preflight)."""
from __future__ import annotations

import datetime as dt
import json
import math
import os
import statistics
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

from proploop import logdb

from . import cmaes, evaluate as ev, space

SEED = 20261127
BATCH = 48
LHS_N = 240
GAP_FLAG = 0.15      # proposals/10: above this the gap is flagged in the report, the loop continues
GAP_STOP = 0.30      # proposals/10 (amends proposals/05 stop rule 1, was 0.15): above this on the median power gap or any thrust gap, halt
INRUN_PLATEAU = (3, 0.005)       # 3 batches, 0.5%
DAY_PLATEAU = (5, 0.01)          # 5 run days, 1%


@dataclass
class RunResult:
    status: str                  # done | stopped_gap | stopped_plateau_run | stopped_plateau_days | killed | budget
    reason: str
    batches: int
    designs: int
    best: dict | None
    gaps: list[dict] = field(default_factory=list)


def external_qprop(v: dict, res: dict) -> dict:
    """QPROP at the same geometry and rpm as the optimiser result. Imported lazily so tests can inject a fake."""
    import sys
    root = str(Path(__file__).resolve().parents[3])
    if root not in sys.path:
        sys.path.insert(0, root)      # `referee/` lives at the repo root, outside the installed package
    from referee.external import qprop
    bd = space.to_blade_dict(v, res["collective"])
    out = qprop.run_static(bd, res["rpm"], re=max(res["re_75"], 3e4))
    return {"thrust": out["thrust"], "p_shaft": out["power"]}


def _atomic(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(json.dumps(obj))
    os.replace(tmp, path)


def _log_design(con, run_id: int, x: list[float], v: dict, res: dict, why_outside: list[str]) -> int:
    bounds = space.bound_vars(x)
    d = logdb.add_design(con, run_id, "open", {"x": x, **{k: v[k] for k in v}}, on_bound=int(bool(bounds) or res["collective_on_bound"]),
                         outside_validated_range=int(bool(why_outside)))
    eid = logdb.add_evaluation(con, d, "optimiser", "bemt-v2-ks0.75-kd2.56", power_w=res["p_elec"] if math.isfinite(res["p_elec"]) else None,
                               thrust_n=res["thrust"], results={**res, "bound_vars": bounds, "outside_validated": why_outside, "x": x})
    lims = {"R1": (res["thrust"], 1000.0), "R3": (res["p_elec"], 12000.0), "R9": (res["tip_mach"], 0.35)}
    for rid, (val, lim) in lims.items():
        passed = res["req"][rid]
        val = val if math.isfinite(val) else None
        con.execute("INSERT OR REPLACE INTO requirement_results VALUES (?,?,?,?,?,?,?)",
                    (eid, rid, val, lim, None if val is None else (val - lim) / lim, None, int(passed)))
    con.commit()
    return d


def run(root: Path, db_path: Path, ckpt_path: Path, *, evaluator: Callable = ev.evaluate, external: Callable = external_qprop,
        max_batches: int = 12, max_minutes: float = 60.0, today: dt.date | None = None, batch: int = BATCH, lhs_n: int = LHS_N,
        seed: int = SEED, now: Callable[[], float] = time.monotonic) -> RunResult:
    today = today or dt.date.today()
    con = logdb.connect(db_path)
    # run-day plateau rule (brief section 11): < 1% over 5 run days
    row = con.execute("SELECT value FROM meta WHERE key='daily_best'").fetchone()
    daily = json.loads(row[0]) if row else []
    if len(daily) >= DAY_PLATEAU[0]:
        old, new = daily[-DAY_PLATEAU[0]][1], daily[-1][1]
        if old > 0 and (old - new) / old < DAY_PLATEAU[1]:
            return RunResult("stopped_plateau_days", f"best changed {100 * (old - new) / old:.2f}% over the last {DAY_PLATEAU[0]} run days", 0, 0, None)
    if ckpt_path.exists():
        st = json.loads(ckpt_path.read_text())
        if st.get("date") != today.isoformat():       # a new run day: fresh run record, keep the search state
            st["run_id"] = logdb.start_run(con, "search", logdb.code_version(root), True, "bemt-v2")
            st["batches_today"] = 0
            st["date"] = today.isoformat()
    else:
        st = {"date": today.isoformat(), "run_id": logdb.start_run(con, "search", logdb.code_version(root), True, "bemt-v2"),
              "n_done": 0, "lhs_done": 0, "cma": None, "best": None, "best_hist": [], "checked": {}, "gaps": [], "batches_today": 0, "batches_total": 0}
    lhs = cmaes.latin_hypercube(lhs_n, space.DIM, seed)
    t0 = now()
    status, reason = "budget", f"reached {max_batches} batches"
    while True:
        if st["batches_today"] >= max_batches:
            break
        if (now() - t0) / 60 > max_minutes:
            status, reason = "budget", f"time limit {max_minutes} min"
            break
        # ---- one batch
        if st["lhs_done"] < lhs_n:
            xs = lhs[st["lhs_done"]: st["lhs_done"] + batch]
            kind = "lhs"
        else:
            if st["cma"] is None:
                b = st["best"]
                st["cma"] = cmaes.SepCMAES(b["x"], 0.2, batch // 2, seed).state()
            c = cmaes.SepCMAES.from_state(st["cma"])
            xs = c.ask()           # two generations per batch: ask, evaluate, tell, ask again
            kind = "cma"
        results = []
        if kind == "lhs":
            for x in xs:
                v = space.decode(x)
                r = evaluator(v)
                results.append((x, v, r))
        else:
            for gen in range(2):
                if gen == 1:
                    xs = c.ask()
                rs = []
                for x in xs:
                    v = space.decode(x)
                    rs.append((x, v, evaluator(v)))
                c.tell([a[0] for a in rs], [a[2]["f"] for a in rs])
                results += rs
            st["cma"] = c.state()
        for x, v, r in results:
            why = space.outside_validated(v, r)
            did = _log_design(con, st["run_id"], x, v, r, why)
            st["n_done"] += 1
            r["design_id"] = did
            if st["best"] is None or r["f"] < st["best"]["f"]:
                st["best"] = {"x": x, "f": r["f"], "design_id": did, "p_elec": r["p_elec"], "thrust": r["thrust"], "aero_feasible": r["aero_feasible"],
                              "req": r["req"], "tip_mach": r["tip_mach"], "diameter": v["rotor_diameter"], "res": {k: r[k] for k in ("rpm", "collective", "fm", "re_75", "solidity")}}
        if kind == "lhs":
            st["lhs_done"] += len(xs)
        st["batches_today"] += 1
        st["batches_total"] = st.get("batches_total", 0) + 1
        st["best_hist"].append(st["best"]["f"])
        # ---- external check on the top 3 so far (by f, not yet checked) including this batch's
        top = sorted(results, key=lambda a: a[2]["f"])[:3]
        gaps = []
        for x, v, r in top:
            ext = external(v, r)
            gp = abs(r["p_shaft"] - ext["p_shaft"]) / ext["p_shaft"] if ext["p_shaft"] and ext["p_shaft"] > 0 else float("nan")
            gt = abs(r["thrust"] - ext["thrust"]) / ext["thrust"] if ext["thrust"] and ext["thrust"] > 0 else float("nan")
            logdb.add_evaluation(con, r["design_id"], "external", "qprop-1.22", power_w=ext["p_shaft"] if math.isfinite(ext["p_shaft"]) else None,
                                 thrust_n=ext["thrust"] if math.isfinite(ext["thrust"]) else None,
                                 results={"gap_power": gp, "gap_thrust": gt, "optimiser_p_shaft": r["p_shaft"], "diameter": v["rotor_diameter"]})
            gaps.append({"design_id": r["design_id"], "diameter": v["rotor_diameter"], "gap_power": gp, "gap_thrust": gt, "signed_power": (r["p_shaft"] - ext["p_shaft"]) / ext["p_shaft"] if ext["p_shaft"] else None})
        pg = [g["gap_power"] for g in gaps if math.isfinite(g["gap_power"])]
        tg = [g["gap_thrust"] for g in gaps if math.isfinite(g["gap_thrust"])]
        flagged = bool(pg) and (statistics.median(pg) > GAP_FLAG or (bool(tg) and max(tg) > GAP_FLAG))
        band = max(GAP_FLAG, max(pg)) if pg else GAP_FLAG       # ranking band: largest top-3 power gap, never under 15%
        st["gaps"].append({"batch": st["batches_total"], "top": gaps, "flag": flagged, "band": band})
        _atomic(ckpt_path, st)
        # ---- stop rules
        if pg and (statistics.median(pg) > GAP_STOP or (tg and max(tg) > GAP_STOP)):
            status = "stopped_gap"
            reason = (f"optimiser vs QPROP gap on the top 3: median power {100 * statistics.median(pg):.0f}%, max thrust {100 * max(tg) if tg else float('nan'):.0f}% "
                      f"(hard stop {100 * GAP_STOP:.0f}%; flag above {100 * GAP_FLAG:.0f}%). Expected given the known thrust bias and different section constants")
            break
        n_p, tol = INRUN_PLATEAU
        h = st["best_hist"]
        if len(h) > n_p and h[-n_p - 1] > 0 and (h[-n_p - 1] - h[-1]) / h[-n_p - 1] < tol:
            status, reason = "stopped_plateau_run", f"best improved < {100 * tol:.1f}% over {n_p} batches"
            break
    # end of run: record the day's best and finish
    if st["best"] is not None:
        daily = [d for d in daily if d[0] != today.isoformat()] + [[today.isoformat(), st["best"]["f"]]]
        con.execute("INSERT OR REPLACE INTO meta VALUES ('daily_best', ?)", (json.dumps(daily),))
    con.execute("UPDATE runs SET ended_at=strftime('%Y-%m-%dT%H:%M:%SZ','now'), status='done' WHERE id=?", (st["run_id"],))
    con.commit()
    _atomic(ckpt_path, st)
    return RunResult(status, reason, st["batches_today"], st["n_done"], st["best"], st["gaps"][-1]["top"] if st["gaps"] else [])
