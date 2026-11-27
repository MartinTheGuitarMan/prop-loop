"""Generate referee/data/polars.json from XFOIL (headless build). Run once; the output is then locked."""
import datetime
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from proploop import idle  # noqa: E402
from referee.external import xfoil  # noqa: E402

if idle.check().busy:
    raise SystemExit("machine busy, not running")
res = {}
for naca in ("4412", "0012"):
    for re in (3e4, 6e4, 1e5, 2e5, 5e5, 1e6, 2e6, 5e6):
        rows = xfoil.run_polar(naca, re)
        res[f"naca{naca}@{re:.0f}"] = rows
        print(naca, re, len(rows), flush=True)
out = {"source": "XFOIL 6.99 viscous, Ncrit 9, free transition", "generated": datetime.date.today().isoformat(),
       "note": "Rows missing where XFOIL did not converge; referee interpolates and applies a flat-plate post-stall model outside.",
       "polars": res}
(root / "referee" / "data" / "polars.json").write_text(json.dumps(out, indent=0))
