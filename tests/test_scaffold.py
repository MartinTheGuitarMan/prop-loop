import datetime as dt
import json
import os
import sqlite3
import stat

import pytest

from proploop import cli, locks, logdb, pause, report


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "spec").mkdir()
    (tmp_path / "referee").mkdir()
    (tmp_path / "spec" / "r.json").write_text("{}")
    (tmp_path / "referee" / "ref.py").write_text("x = 1\n")
    (tmp_path / "src/proploop").mkdir(parents=True)
    return tmp_path


@pytest.fixture
def lockfile(repo, tmp_path_factory):
    lf = tmp_path_factory.mktemp("lockdir") / "locks.json"
    locks.write_lockfile(repo, lf, ("spec", "referee"))
    return lf


def test_lock_ok(repo, lockfile):
    assert locks.verify(repo, lockfile).ok


def test_lock_detects_modify_delete_add(repo, lockfile):
    (repo / "spec" / "r.json").write_text('{"x":1}')
    (repo / "referee" / "new.py").write_text("")
    (repo / "referee" / "ref.py").unlink()
    res = locks.verify(repo, lockfile)
    assert not res.ok
    assert "modified: spec/r.json" in res.problems
    assert "missing: referee/ref.py" in res.problems
    assert "new file: referee/new.py" in res.problems


def test_missing_or_corrupt_lockfile_fails_closed(repo, tmp_path):
    assert not locks.verify(repo, tmp_path / "nope.json").ok
    bad = tmp_path / "bad.json"
    bad.write_text("not json")
    assert not locks.verify(repo, bad).ok


def test_pycache_ignored(repo, lockfile):
    (repo / "referee" / "__pycache__").mkdir()
    (repo / "referee" / "__pycache__" / "a.pyc").write_bytes(b"1")
    assert locks.verify(repo, lockfile).ok


def test_user_owned_lockfile_warns_weak(repo, lockfile):
    res = locks.verify(repo, lockfile)
    if os.getuid() != 0:
        assert any("weak lock" in w for w in res.warnings)
    assert stat.S_IMODE(lockfile.stat().st_mode) == 0o444


def test_pause_flag(tmp_path):
    flag = tmp_path / "PAUSE"
    assert not pause.is_paused(flag)
    flag.touch()
    assert pause.is_paused(flag)


def test_preflight_paused_wins_and_reports(repo, lockfile, tmp_path):
    flag = tmp_path / "PAUSE"
    flag.touch()
    assert cli.preflight(repo, lockfile, flag, check_idle=False, check_window=False) == 10
    assert "**State:** paused" in (repo / "STATUS.md").read_text()


def test_preflight_lock_failure_writes_report(repo, lockfile, tmp_path):
    (repo / "spec" / "r.json").write_text("tampered")
    assert cli.preflight(repo, lockfile, tmp_path / "none", check_idle=False, check_window=False) == 11
    s = (repo / "STATUS.md").read_text()
    assert "**State:** stopped" in s and "modified: spec/r.json" in s


def test_preflight_ok(repo, lockfile, tmp_path):
    assert cli.preflight(repo, lockfile, tmp_path / "none", check_idle=False, check_window=False) == 0


def test_report_format_and_copy(tmp_path):
    r = report.Report(state="waiting at gate", needs_martin=[f"d{i}" for i in range(8)],
                      date=dt.date(2026, 11, 28))
    p = report.write(r, tmp_path)
    assert p.name == "2026-11-28.md"
    text = p.read_text()
    assert text == (tmp_path / "STATUS.md").read_text()
    for h in ("**State:**", "## Progress", "## Blockers", "## Needs Martin", "## Next"):
        assert h in text
    assert text.count("\n- d") == 5 and "+3 more" in text
    assert len(text.splitlines()) <= report.MAX_LINES


def test_report_empty_says_nothing_happened(tmp_path):
    text = report.render(report.Report(state="running"))
    assert "Nothing happened" in text and "None." in text


def test_failed_run_still_reports(tmp_path):
    text = report.render(report.Report(state="stopped", failed="boom"))
    assert "RUN FAILED: boom" in text


def test_bad_state_rejected():
    with pytest.raises(ValueError):
        report.Report(state="flying")


def test_logdb_roundtrip_and_gap_view(tmp_path):
    con = logdb.connect(tmp_path / "d.sqlite")
    run = logdb.start_run(con, "baseline", "abc123", True)
    d = logdb.add_design(con, run, "duct", {"D": 1.9}, on_bound=1)
    logdb.add_evaluation(con, d, "optimiser", "m1", power_w=10000, thrust_n=1000)
    logdb.add_evaluation(con, d, "referee", "r1", power_w=11000, thrust_n=990)
    row = con.execute("SELECT rel_gap FROM model_gap").fetchone()
    assert row["rel_gap"] == pytest.approx(1000 / 11000)
    assert json.loads(con.execute("SELECT params_json FROM designs").fetchone()[0]) == {"D": 1.9}
    assert con.execute("SELECT verification FROM designs").fetchone()[0] == "UNVERIFIED"


def test_logdb_rejects_bad_evaluator_and_orphans(tmp_path):
    con = logdb.connect(tmp_path / "d.sqlite")
    with pytest.raises(sqlite3.IntegrityError):
        con.execute("INSERT INTO evaluations (design_id, evaluator, evaluator_version) VALUES (1,'optimiser','x')")
    run = logdb.start_run(con, "search", "v", False)
    d = logdb.add_design(con, run, "open", {})
    with pytest.raises(sqlite3.IntegrityError):
        logdb.add_evaluation(con, d, "guess", "x")


def test_real_repo_requirements_present():
    from pathlib import Path
    req = json.loads((Path(cli.ROOT) / "spec" / "requirements.json").read_text())["requirements"]
    assert set(req) == {f"R{i}" for i in range(1, 13)}


def test_status_json_fields_and_carry_over(tmp_path):
    keys = {"schema_version", "project", "report_date", "generated_at", "state", "last_run_date", "progress",
            "best_design", "blockers", "needs_martin", "next_plan", "failed"}
    best = report.BestDesign("closest_infeasible", 14200.0, "R3", architecture="open")
    report.write(report.Report(state="running", ran=True, best_design=best, date=dt.date(2026, 12, 1),
                               blockers=["b"], needs_martin=["n"]), tmp_path)
    j = json.loads((tmp_path / "status.json").read_text())
    assert set(j) == keys and j["last_run_date"] == "2026-12-01"
    assert j["best_design"]["binding_requirement"] == "R3" and j["best_design"]["verification"] == "UNVERIFIED"
    # a later paused report keeps the last run and best design
    report.write(report.Report(state="paused", date=dt.date(2026, 12, 2)), tmp_path)
    j = json.loads((tmp_path / "status.json").read_text())
    assert j["state"] == "paused" and j["last_run_date"] == "2026-12-01" and j["best_design"]["power_w_at_1000n"] == 14200.0


def test_status_json_failed_and_empty(tmp_path):
    report.write(report.Report(state="stopped", failed="boom"), tmp_path)
    j = json.loads((tmp_path / "status.json").read_text())
    assert j["blockers"][0] == "RUN FAILED: boom" and j["best_design"] is None and j["last_run_date"] is None


def test_logdb_accepts_external_evaluator(tmp_path):
    con = logdb.connect(tmp_path / "d.sqlite")
    run = logdb.start_run(con, "validation", "v", True)
    d = logdb.add_design(con, run, "open", {})
    logdb.add_evaluation(con, d, "external", "qprop-1.22", power_w=1.0)
