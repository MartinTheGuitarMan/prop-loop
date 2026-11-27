"""Pause flag (BRIEF section 0). If the flag file exists, do nothing except report 'paused'."""
from __future__ import annotations

import os
from pathlib import Path


def flag_path() -> Path:
    return Path(os.environ.get("PROPLOOP_PAUSE", "~/PAUSE_PROPLOOP")).expanduser()


def is_paused(flag: Path | None = None) -> bool:
    return (flag or flag_path()).exists()
