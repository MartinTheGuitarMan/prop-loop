"""Entry points: `proploop preflight|lock|report|initdb`.

preflight order matters: pause flag first (no work, report 'paused'), then hash lock.
Exit codes: 0 go, 10 paused, 11 lock failure.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import locks, logdb, pause, report

ROOT = Path(__file__).resolve().parents[2]


def preflight(root: Path = ROOT, lockfile: Path | None = None, flag: Path | None = None,
              write_report: bool = True) -> int:
    if pause.is_paused(flag):
        if write_report:
            report.write(report.Report(state="paused", progress="Paused by ~/PAUSE_PROPLOOP. Nothing run.",
                                       next_plan="Resume when the flag is removed."), root)
        print("paused")
        return 10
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
    print("ok")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="proploop")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("preflight", help="pause flag, then hash lock; run before every run/session")
    lk = sub.add_parser("lock", help="HUMAN ONLY: (re)write the lock manifest")
    lk.add_argument("--to", type=Path, default=None, help="manifest path (default: PROPLOOP_LOCKFILE or system path)")
    rp = sub.add_parser("report", help="write today's report")
    rp.add_argument("--state", choices=report.STATES, required=True)
    rp.add_argument("--progress", default="Nothing happened this run.")
    rp.add_argument("--failed", default=None)
    db = sub.add_parser("initdb", help="create the SQLite design log")
    db.add_argument("path", type=Path, nargs="?", default=ROOT / "data" / "designs.sqlite")
    a = ap.parse_args(argv)
    if a.cmd == "preflight":
        return preflight()
    if a.cmd == "lock":
        target = a.to or locks.lockfile_path()
        files = locks.write_lockfile(ROOT, target)
        print(f"locked {len(files)} files -> {target}")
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
