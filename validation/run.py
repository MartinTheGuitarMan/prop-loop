"""Run validation. Usage: python -m validation.run [--heldout]. Writes data/validation/*.json and docs/validation-report-1.md pieces.
Only runs if `proploop.idle` says the machine is idle and the pause flag is absent. Held-out data is read ONCE per model version."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from proploop import idle, locks, pause

from . import cases

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "validation"


def fingerprint() -> str:
    """Hash of the locked set plus the optimiser model sources."""
    h = hashlib.sha256()
    files = locks.compute(ROOT)
    for k in sorted(files):
        h.update(f"{k}:{files[k]}\n".encode())
    for f in sorted((ROOT / "src" / "proploop" / "model").glob("*.py")):
        h.update(f"{f.name}:{hashlib.sha256(f.read_bytes()).hexdigest()}\n".encode())
    return h.hexdigest()[:16]


def main(argv: list[str]) -> int:
    if pause.is_paused():
        print("paused"); return 10
    if idle.check().busy:
        print("busy: SkyLink priority"); return 12
    OUT.mkdir(parents=True, exist_ok=True)
    fp = fingerprint()
    m = cases.Models()
    if "--heldout" in argv:
        target = OUT / f"heldout-{fp}.json"
        if target.exists():
            print(f"REFUSED: held-out data already read for model version {fp}"); return 20
        res = {"fingerprint": fp, "V3": cases.v3(m, "heldout"), "V4": cases.v4(m, "heldout")}
        target.write_text(json.dumps(res, indent=1))
        print("held-out written", target)
        return 0
    res = {"fingerprint": fp, "V1": cases.v1(m), "V2": cases.v2(m), "V3_open": cases.v3(m, "scored"), "V3_micro": cases.v3(m, "micro"),
           "V4_open": cases.v4(m, "open"), "V4_cutout_sensitivity_0.2": cases.v4(m, "open", root_cutout=0.2)}
    (OUT / f"open-{fp}.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: (v.get("pass") if isinstance(v, dict) else v) for k, v in res.items() if k != "fingerprint"}, indent=1), "\nfingerprint", fp)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
