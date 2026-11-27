"""Validation of model version 2 WITHOUT editing locked files: optimiser calibration (unlocked) + staged referee v2.
Fingerprint = locked-set hashes with referee/vortex.py replaced by the staged file + optimiser sources, so it equals what the
real fingerprint will be once the staged file is moved into referee/ and the lock is re-installed.
Usage: python scripts/run_validation_v2.py [--heldout]   (held-out is read once per fingerprint)"""
import hashlib
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "src"))
from proploop import idle, locks, pause  # noqa: E402
from staging.referee_v2 import vortex as vortex2  # noqa: E402
from validation import cases  # noqa: E402

OUT = root / "data" / "validation"


def fingerprint() -> str:
    files = locks.compute(root)
    files["referee/vortex.py"] = hashlib.sha256((root / "staging/referee_v2/vortex.py").read_bytes()).hexdigest()
    h = hashlib.sha256()
    for k in sorted(files):
        h.update(f"{k}:{files[k]}\n".encode())
    for f in sorted((root / "src/proploop/model").glob("*.py")):
        h.update(f"{f.name}:{hashlib.sha256(f.read_bytes()).hexdigest()}\n".encode())
    return h.hexdigest()[:16]


def main(argv):
    if pause.is_paused() or idle.check().busy:
        print("paused or busy"); return 12
    OUT.mkdir(parents=True, exist_ok=True)
    fp = fingerprint()
    m = cases.Models()
    m._vortex = vortex2
    if "--heldout" in argv:
        t = OUT / f"heldout-{fp}.json"
        if t.exists():
            print("REFUSED: held-out already read for", fp); return 20
        res = {"fingerprint": fp, "V3": cases.v3(m, "heldout"), "V4": cases.v4(m, "heldout")}
        t.write_text(json.dumps(res, indent=1)); print("held-out written", t); return 0
    res = {"fingerprint": fp, "V1": cases.v1(m), "V2": cases.v2(m), "V3_open": cases.v3(m, "scored"), "V3_micro": cases.v3(m, "micro"),
           "V4_open": cases.v4(m, "open")}
    (OUT / f"open-{fp}.json").write_text(json.dumps(res, indent=1))
    print("fingerprint", fp, {k: (v.get("pass") if isinstance(v, dict) else v) for k, v in res.items() if k != "fingerprint"})
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
