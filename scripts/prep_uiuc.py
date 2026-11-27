"""Build referee/data/uiuc_static.json from the UIUC database (vol 1-4): props with a geometry file and a static data file.
Per prop: diameter (m), pitch label, blades (2 assumed unless name says otherwise: UIUC props are 2-blade), geometry, three static points
(lowest, median, highest rpm of the first static file). Selection rule fixed in spec/validation-cases.json before any result was computed."""
import json
import re
import statistics
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
base = root / "data" / "raw" / "04" / "u" / "UIUC-propDB"
props = {}
for vol in (1, 2, 3, 4):
    d = base / f"volume-{vol}" / "data"
    if not d.exists():
        continue
    for g in sorted(d.glob("*_geom.txt")):
        stem = g.name[:-9]
        statics = sorted(d.glob(f"{stem}_static_*.txt"))
        m = re.search(r"(\d+(?:\.\d+)?)x(\d+(?:\.\d+)?)", stem)
        if not statics or not m:
            continue
        rows = []
        for line in g.read_text().splitlines()[1:]:
            p = line.split()
            if len(p) >= 3:
                try:
                    rows.append(tuple(map(float, p[:3])))
                except ValueError:
                    pass
        pts = []
        for line in statics[0].read_text().splitlines()[1:]:
            p = line.split()
            if len(p) >= 3:
                try:
                    pts.append(tuple(map(float, p[:3])))
                except ValueError:
                    pass
        if len(rows) < 5 or len(pts) < 3:
            continue
        pts.sort()
        pick = [pts[0], pts[len(pts) // 2], pts[-1]]
        dia, pit = float(m.group(1)), float(m.group(2))
        if dia > 30:                       # metric names (mm) in the database, e.g. pl_57x20
            dia, pit = dia / 25.4, pit / 25.4
        props[stem] = {"volume": vol, "diameter_in": round(dia, 3), "pitch_in": round(pit, 3),
                       "r_over_R": [r[0] for r in rows], "chord_over_R": [r[1] for r in rows], "beta_deg": [r[2] for r in rows],
                       "static_points": [{"rpm": p[0], "ct": p[1], "cp": p[2]} for p in pick], "static_file": statics[0].name}
cut = 14.0   # pre-registered: held-out = diameter >= 14 in (largest props); scored open set = 9 <= D < 14 in; smaller props reported, not scored
for p in props.values():
    p["heldout"] = p["diameter_in"] >= cut
    p["scored"] = (not p["heldout"]) and p["diameter_in"] >= 9.0
print(len(props), "props; held-out", sum(p["heldout"] for p in props.values()), "scored open", sum(p["scored"] for p in props.values()), file=sys.stderr)
(root / "referee" / "data").mkdir(exist_ok=True)
json.dump({"source": "UIUC Propeller Database vols 1-4 (Selig et al.), file 04 in docs/sources-manifest.md", "diameter_cut_in": cut, "props": props},
          open(root / "referee" / "data" / "uiuc_static.json", "w"))
