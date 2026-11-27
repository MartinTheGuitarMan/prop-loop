"""Hash lock for spec/ and referee/ (BRIEF section 7).

The manifest (path -> sha256) is NOT stored in the repo. Default location is
a root-owned file outside the user's home, so a process running as the normal user
cannot rewrite it. See docs/hash-lock.md for the setup and the limits.
"""
from __future__ import annotations

import hashlib
import json
import os
import stat
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_LOCKFILE = "/usr/local/etc/proploop/locks.json"
# Everything the optimiser must not be able to change. The lock code itself is included,
# otherwise the agent could weaken the checker instead of the data.
LOCKED = ("spec", "referee", "validation", "src/proploop/locks.py", "src/proploop/pause.py", "BRIEF.md")
SKIP_NAMES = {".DS_Store"}
SKIP_DIRS = {"__pycache__", ".pytest_cache"}


def lockfile_path() -> Path:
    return Path(os.environ.get("PROPLOOP_LOCKFILE", DEFAULT_LOCKFILE))


def _sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def compute(root: Path, locked: tuple[str, ...] = LOCKED) -> dict[str, str]:
    """Hash every file under the locked paths, keyed by repo-relative posix path."""
    out: dict[str, str] = {}
    for item in locked:
        p = root / item
        if p.is_file():
            out[item] = _sha(p)
        elif p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.is_file() and f.name not in SKIP_NAMES and not (SKIP_DIRS & set(f.parts)):
                    out[f.relative_to(root).as_posix()] = _sha(f)
    return out


def write_lockfile(root: Path, lockfile: Path, locked: tuple[str, ...] = LOCKED) -> dict[str, str]:
    """Human-run step. Writes the manifest; sets it read-only."""
    files = compute(root, locked)
    lockfile.parent.mkdir(parents=True, exist_ok=True)
    if lockfile.exists():
        lockfile.chmod(0o644)
    lockfile.write_text(json.dumps({"version": 1, "locked": list(locked), "files": files}, indent=1, sort_keys=True))
    lockfile.chmod(0o444)
    return files


@dataclass
class LockResult:
    ok: bool
    problems: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


def lock_strength_warnings(lockfile: Path) -> list[str]:
    """Say honestly when the lock would not stop a same-user process."""
    w: list[str] = []
    st = lockfile.stat()
    if st.st_uid == os.getuid() and os.getuid() != 0:
        w.append("lockfile is owned by the current user: a process running as this user can rewrite it (weak lock)")
    elif st.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
        w.append("lockfile is group/world writable (weak lock)")
    return w


def verify(root: Path, lockfile: Path | None = None) -> LockResult:
    lockfile = lockfile or lockfile_path()
    if not lockfile.is_file():
        return LockResult(False, [f"lockfile missing: {lockfile}"])
    try:
        data = json.loads(lockfile.read_text())
        expected: dict[str, str] = data["files"]
        locked = tuple(data.get("locked", LOCKED))
    except (ValueError, KeyError, TypeError) as e:
        return LockResult(False, [f"lockfile unreadable: {e}"])
    actual = compute(root, locked)
    problems = []
    for rel, h in sorted(expected.items()):
        if rel not in actual:
            problems.append(f"missing: {rel}")
        elif actual[rel] != h:
            problems.append(f"modified: {rel}")
    for rel in sorted(set(actual) - set(expected)):
        problems.append(f"new file: {rel}")
    return LockResult(not problems, problems, lock_strength_warnings(lockfile))
