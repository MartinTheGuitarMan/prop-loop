"""Daily report in the BRIEF section 10 format: reports/YYYY-MM-DD.md, copied to STATUS.md."""
from __future__ import annotations

import datetime as dt
import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

STATES = ("running", "paused", "waiting at gate", "stopped")
MAX_NEEDS = 5
MAX_LINES = 40  # "under one screen"


SCHEMA_VERSION = 1


@dataclass
class BestDesign:
    kind: str                      # "feasible" | "closest_infeasible"
    power_w_at_1000n: float | None
    binding_requirement: str | None  # e.g. "R3"; None if all met
    architecture: str | None = None
    design_id: int | None = None
    verification: str = "UNVERIFIED"
    scope: str = "full"             # "aero_only" while only aerodynamics is modelled (additive field)


@dataclass
class Report:
    state: str
    progress: str = "Nothing happened this run."
    blockers: list[str] = field(default_factory=list)
    needs_martin: list[str] = field(default_factory=list)  # each: "decision. Recommendation: ..."
    next_plan: str = "Same as last report."
    failed: str | None = None  # error text if the run failed
    date: dt.date = field(default_factory=dt.date.today)
    ran: bool = False                    # True only when a real compute run happened today
    best_design: BestDesign | None = None  # None = carry over the previous one

    def __post_init__(self) -> None:
        if self.state not in STATES:
            raise ValueError(f"state must be one of {STATES}, got {self.state!r}")


def _bullets(items: list[str], empty: str) -> list[str]:
    return [f"- {i}" for i in items] if items else [empty]


def render(r: Report) -> str:
    blockers = list(r.blockers)
    if r.failed:
        blockers.insert(0, f"RUN FAILED: {r.failed}")
    needs = r.needs_martin[:MAX_NEEDS]
    if len(r.needs_martin) > MAX_NEEDS:
        needs[-1] += f" (+{len(r.needs_martin) - MAX_NEEDS} more, see proposals/)"
    lines = [
        f"# Propulsor loop report {r.date.isoformat()}",
        "",
        f"**State:** {r.state}",
        "",
        "## Progress",
        r.progress,
        "",
        "## Blockers",
        *_bullets(blockers, "None."),
        "",
        "## Needs Martin",
        *_bullets(needs, "Nothing."),
        "",
        "## Next",
        r.next_plan,
        "",
    ]
    if len(lines) > MAX_LINES:
        lines = lines[: MAX_LINES - 1] + ["(truncated to one screen)"]
    return "\n".join(lines)


def _atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text)
    os.replace(tmp, path)


def status_dict(r: Report, previous: dict | None = None) -> dict:
    """Machine-readable status for the board. Field names are a stable contract: docs/board-facts.md."""
    previous = previous or {}
    best = asdict(r.best_design) if r.best_design else previous.get("best_design")
    blockers = list(r.blockers)
    if r.failed:
        blockers.insert(0, f"RUN FAILED: {r.failed}")
    return {
        "schema_version": SCHEMA_VERSION,
        "project": "prop-loop",
        "report_date": r.date.isoformat(),
        "generated_at": dt.datetime.now().astimezone().isoformat(timespec="seconds"),
        "state": r.state,
        "last_run_date": r.date.isoformat() if r.ran else previous.get("last_run_date"),
        "progress": r.progress,
        "best_design": best,
        "blockers": blockers,
        "needs_martin": r.needs_martin[:MAX_NEEDS],
        "next_plan": r.next_plan,
        "failed": r.failed,
    }


def write(r: Report, root: Path) -> Path:
    text = render(r)
    (root / "reports").mkdir(exist_ok=True)
    path = root / "reports" / f"{r.date.isoformat()}.md"
    path.write_text(text)
    (root / "STATUS.md").write_text(text)
    prev_path = root / "status.json"
    try:
        previous = json.loads(prev_path.read_text())
    except (OSError, ValueError):
        previous = None
    _atomic(prev_path, json.dumps(status_dict(r, previous), indent=1) + "\n")
    return path


def short_version(r: Report) -> str:
    """Two lines for the Hub chat handoff."""
    first_need = r.needs_martin[0] if r.needs_martin else "no decisions needed"
    return f"Propulsor {r.date.isoformat()}: {r.state}. {r.progress.splitlines()[0]} Needs Martin: {first_need}"
