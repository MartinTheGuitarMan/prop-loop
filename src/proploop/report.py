"""Daily report in the BRIEF section 10 format: reports/YYYY-MM-DD.md, copied to STATUS.md."""
from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from pathlib import Path

STATES = ("running", "paused", "waiting at gate", "stopped")
MAX_NEEDS = 5
MAX_LINES = 40  # "under one screen"


@dataclass
class Report:
    state: str
    progress: str = "Nothing happened this run."
    blockers: list[str] = field(default_factory=list)
    needs_martin: list[str] = field(default_factory=list)  # each: "decision. Recommendation: ..."
    next_plan: str = "Same as last report."
    failed: str | None = None  # error text if the run failed
    date: dt.date = field(default_factory=dt.date.today)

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


def write(r: Report, root: Path) -> Path:
    text = render(r)
    (root / "reports").mkdir(exist_ok=True)
    path = root / "reports" / f"{r.date.isoformat()}.md"
    path.write_text(text)
    (root / "STATUS.md").write_text(text)
    return path


def short_version(r: Report) -> str:
    """Two lines for the Hub chat handoff."""
    first_need = r.needs_martin[0] if r.needs_martin else "no decisions needed"
    return f"Propulsor {r.date.isoformat()}: {r.state}. {r.progress.splitlines()[0]} Needs Martin: {first_need}"
