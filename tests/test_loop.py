import datetime as dt
import json
import math

import pytest

from proploop import cli, logdb
from proploop.loop import cmaes, evaluate, runner, space, summary


def _fake_ext(gap):
    def f(v, r):
        return {"thrust": r["thrust"], "p_shaft": r["p_shaft"] / (1 + gap)}
    return f


def test_lhs_is_stratified():
    pts = cmaes.latin_hypercube(40, 5, 1)
    for d in range(5):
        cells = sorted(int(p[d] * 40) for p in pts)
        assert cells == list(range(40))
    assert cmaes.latin_hypercube(40, 5, 1) == pts


def test_sep_cmaes_converges_on_sphere():
    c = cmaes.SepCMAES([0.9] * 8, 0.3, 16, seed=3)
    for _ in range(60):
        xs = c.ask()
        c.tell(xs, [sum((x - 0.3) ** 2 for x in p) for p in xs])
    assert max(abs(m - 0.3) for m in c.mean) < 0.05
    assert cmaes.SepCMAES.from_state(c.state()).mean == c.mean


def test_decode_and_bounds():
    v = space.decode([0.0] * space.DIM)
    assert v["rotor_diameter"] == 0.8 and v["n_blades"] == 2 and v["family"] == "naca4412"
    assert "rotor_diameter:low" in space.bound_vars([0.0] + [0.5] * (space.DIM - 1))
    assert space.bound_vars([0.5] * space.DIM) == []


def _mid_design():
    return space.decode([0.9, 0.2, 0.1, 0.5, 0.6, 0.6, 0.5, 0.3, 0.8, 0.7, 0.6, 0.5, 0.0])


def test_evaluate_trims_thrust_or_reports_shortfall():
    r = evaluate.evaluate(_mid_design())
    assert r["fm"] <= 1.0
    if abs(r["thrust"] - 1000) < 5:
        assert r["req"]["R1"]
    else:
        assert not r["req"]["R1"] and r["f"] > r["p_elec"]


def test_runner_logs_checkpoints_and_resumes(tmp_path):
    db, ck = tmp_path / "d.sqlite", tmp_path / "ck.json"
    kw = dict(external=_fake_ext(0.02), batch=8, lhs_n=16, today=dt.date(2026, 12, 1))
    r1 = runner.run(tmp_path, db, ck, max_batches=2, **kw)
    assert r1.status == "budget" and r1.designs == 16 and ck.exists()
    con = logdb.connect(db)
    assert con.execute("SELECT COUNT(*) FROM designs").fetchone()[0] == 16
    assert con.execute("SELECT COUNT(*) FROM evaluations WHERE evaluator='external'").fetchone()[0] == 6
    kw2 = {**kw, "today": dt.date(2026, 12, 2)}
    r2 = runner.run(tmp_path, db, ck, max_batches=2, **kw2)     # next run day resumes: LHS done, CMA batches now
    assert r2.designs == 32
    st = json.loads(ck.read_text())
    assert st["cma"] is not None and st["lhs_done"] == 16
    row = con.execute("SELECT code_version, spec_lock_ok FROM runs").fetchone()
    assert row["code_version"] and row["spec_lock_ok"] == 1


def test_gap_stop_expected_case(tmp_path):
    r = runner.run(tmp_path, tmp_path / "d.sqlite", tmp_path / "ck.json", external=_fake_ext(0.6), batch=8, lhs_n=16, max_batches=5,
                   today=dt.date(2026, 12, 1))
    assert r.status == "stopped_gap" and r.batches == 1 and "Expected" in r.reason


def test_gap_between_flag_and_hard_stop_continues_and_is_flagged(tmp_path):
    r = runner.run(tmp_path, tmp_path / "d.sqlite", tmp_path / "ck.json", external=_fake_ext(0.2), batch=8, lhs_n=16, max_batches=2,
                   today=dt.date(2026, 12, 1))
    assert r.status == "budget" and r.batches == 2
    st = json.loads((tmp_path / "ck.json").read_text())
    assert all(g["flag"] for g in st["gaps"]) and all(abs(g["band"] - 0.2) < 1e-6 or g["band"] >= 0.15 for g in st["gaps"])


def test_gap_just_under_flag_is_not_flagged(tmp_path):
    runner.run(tmp_path, tmp_path / "d.sqlite", tmp_path / "ck.json", external=_fake_ext(0.05), batch=8, lhs_n=16, max_batches=1,
               today=dt.date(2026, 12, 1))
    st = json.loads((tmp_path / "ck.json").read_text())
    assert not st["gaps"][0]["flag"] and st["gaps"][0]["band"] == 0.15


def test_day_plateau_rule_stops_without_running(tmp_path):
    db = tmp_path / "d.sqlite"
    con = logdb.connect(db)
    days = [[f"2026-12-0{i}", 10000.0] for i in range(1, 6)]
    con.execute("INSERT INTO meta VALUES ('daily_best', ?)", (json.dumps(days),))
    con.commit()
    r = runner.run(tmp_path, db, tmp_path / "ck.json", external=_fake_ext(0.0), batch=8, lhs_n=16, today=dt.date(2026, 12, 6))
    assert r.status == "stopped_plateau_days" and r.designs == 0


def test_day_plateau_not_triggered_when_improving(tmp_path):
    db = tmp_path / "d.sqlite"
    con = logdb.connect(db)
    days = [[f"2026-12-0{i}", 10000.0 - 500 * i] for i in range(1, 6)]
    con.execute("INSERT INTO meta VALUES ('daily_best', ?)", (json.dumps(days),))
    con.commit()
    r = runner.run(tmp_path, db, tmp_path / "ck.json", external=_fake_ext(0.0), batch=8, lhs_n=16, max_batches=1, today=dt.date(2026, 12, 6))
    assert r.status == "budget" and r.designs == 8


def test_loop_command_refuses_when_gates_fail(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "preflight", lambda *a, **k: 12)
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    assert cli.main(["loop"]) == 12
    assert not (tmp_path / "data").exists()


def test_summary_answers_four_questions(tmp_path):
    db = tmp_path / "d.sqlite"
    res = runner.run(tmp_path, db, tmp_path / "ck.json", external=_fake_ext(0.05), batch=8, lhs_n=16, max_batches=2, today=dt.date(2026, 12, 1))
    con = logdb.connect(db)
    a = summary.answers(con)
    assert a["n"] == 16 and set(a["fail_counts"]) == {"R1", "R2", "R3", "R9"} and a["gaps"]
    p = summary.write_loop_report(con, tmp_path, dt.date(2026, 12, 1), res)
    text = p.read_text()
    assert "UNVERIFIED" in text and "## 1. Which requirement binds" in text and "## 4." in text
    summary.write_daily(con, tmp_path, dt.date(2026, 12, 1), res)
    j = json.loads((tmp_path / "status.json").read_text())
    assert j["best_design"]["verification"] == "UNVERIFIED" and j["best_design"]["scope"] == "aero_only"


def test_loop_report_states_the_ranking_band(tmp_path):
    from proploop.loop import summary
    db = tmp_path / "d.sqlite"
    r = runner.run(tmp_path, db, tmp_path / "ck.json", external=_fake_ext(0.2), batch=8, lhs_n=16, max_batches=2, today=dt.date(2026, 12, 1))
    path = summary.write_loop_report(logdb.connect(db), tmp_path, dt.date(2026, 12, 1), r)
    text = path.read_text()
    assert "Ranking band" in text and "indistinguishable" in text
