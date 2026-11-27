"""Entry points: `proploop preflight|lock|report|initdb`.

preflight order matters: pause flag first (no work, report 'paused'), then hash lock.
Order: pause flag, time window, hash lock, SkyLink idle check.
Exit codes: 0 go, 10 paused, 11 lock failure, 12 SkyLink busy, 13 outside the 08:00-16:00 window.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import idle as idlemod
from . import locks, logdb, pause, report

ROOT = Path(__file__).resolve().parents[2]


def preflight(root: Path = ROOT, lockfile: Path | None = None, flag: Path | None = None,
              write_report: bool = True, probe: idlemod.Probe | None = None,
              check_idle: bool = True, check_window: bool = True) -> int:
    probe = probe or idlemod.Probe()
    if pause.is_paused(flag):
        if write_report:
            report.write(report.Report(state="paused", progress="Paused by ~/PAUSE_PROPLOOP. Nothing run.",
                                       next_plan="Resume when the flag is removed."), root)
        print("paused")
        return 10
    if check_window and not idlemod.in_window(probe.now()):
        print("outside window 08:00-16:00")
        return 13
    res = locks.verify(root, lockfile)
    for w in res.warnings:
        print(f"warning: {w}", file=sys.stderr)
    if not res.ok:
        if write_report:
            report.write(report.Report(state="stopped", progress="Stopped before running: hash lock check failed.",
                                       blockers=res.problems[:10], failed="hash lock mismatch",
                                       needs_martin=["Inspect spec/ and referee/ changes. Recommendation: restore from git, "
                                                     "or re-lock yourself if the change is intended."]), root)
        print("LOCK FAILED:\n" + "\n".join(res.problems), file=sys.stderr)
        return 11
    if check_idle:
        idle = idlemod.check(probe)
        if idle.busy:
            if write_report:
                report.write(report.Report(state="paused", progress="Waiting: SkyLink has priority and the machine is busy. Nothing run.",
                                           blockers=idle.reasons[:5], next_plan="Retry at the next scheduled start."), root)
            print("BUSY (SkyLink priority):\n" + "\n".join(idle.reasons), file=sys.stderr)
            return 12
    print("ok")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="proploop")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pf = sub.add_parser("preflight", help="pause flag, window, hash lock, SkyLink idle; run before every run/session")
    pf.add_argument("--skip-idle", action="store_true", help="dev only: skip the SkyLink idle check")
    pf.add_argument("--ignore-window", action="store_true", help="dev only: ignore the 08:00-16:00 window")
    lk = sub.add_parser("lock", help="HUMAN ONLY: (re)write the lock manifest")
    lk.add_argument("--to", type=Path, default=None, help="manifest path (default: PROPLOOP_LOCKFILE or system path)")
    rp = sub.add_parser("report", help="write today's report")
    rp.add_argument("--state", choices=report.STATES, required=True)
    rp.add_argument("--progress", default="Nothing happened this run.")
    rp.add_argument("--failed", default=None)
    lp = sub.add_parser("loop", help="first loop (proposals/05): runs ONLY if pause flag, window, lock and idle gates all hold")
    lp.add_argument("--max-batches", type=int, default=12)
    lp.add_argument("--max-minutes", type=float, default=60.0)
    db = sub.add_parser("initdb", help="create the SQLite design log")
    db.add_argument("path", type=Path, nargs="?", default=ROOT / "data" / "designs.sqlite")
    a = ap.parse_args(argv)
    if a.cmd == "preflight":
        return preflight(check_idle=not a.skip_idle, check_window=not a.ignore_window)
    if a.cmd == "lock":
        target = a.to or locks.lockfile_path()
        files = locks.write_lockfile(ROOT, target)
        print(f"locked {len(files)} files -> {target}")
        return 0
    if a.cmd == "loop":
        rc = preflight()
        if rc != 0:
            print(f"gates not met (preflight exit {rc}); loop not started")
            return rc
        import datetime as dt
        from .loop import runner, summary
        db_path = ROOT / "data" / "designs.sqlite"
        db_path.parent.mkdir(exist_ok=True)
        res = runner.run(ROOT, db_path, ROOT / "data" / "loop" / "checkpoint.json", max_batches=a.max_batches, max_minutes=a.max_minutes)
        con = logdb.connect(db_path)
        today = dt.date.today()
        print(summary.write_loop_report(con, ROOT, today, res))
        summary.write_daily(con, ROOT, today, res)
        print(res.status, res.reason)
        return 0
    if a.cmd == "report":
        print(report.write(report.Report(state=a.state, progress=a.progress, failed=a.failed), ROOT))
        return 0
    if a.cmd == "initdb":
        a.path.parent.mkdir(parents=True, exist_ok=True)
        logdb.connect(a.path).close()
        print(a.path)
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
