"""Validation of model version 3b (proposals/08): the Reynolds-blend polar. Same cases as run_validation_v2.py; the polar SOURCE is
part of the fingerprint, so held-out is read once for 3b separately from version 2.
Usage: python scripts/run_validation_v3b.py [--heldout]"""
import hashlib
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "src")); sys.path.insert(0, str(root / "scripts"))
import run_validation_v2 as v2  # noqa: E402
from proploop.model import polar  # noqa: E402

polar.SOURCE = "blend"
_fp = v2.fingerprint
v2.fingerprint = lambda: hashlib.sha256((_fp() + "|polar=blend").encode()).hexdigest()[:16]

if __name__ == "__main__":
    raise SystemExit(v2.main(sys.argv[1:]))
