"""Fit KS (lift-slope factor) and KD (drag scale) of the optimiser polar on OPEN data only (proposals/03). Never reads held-out data."""
import json
import math
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from proploop import idle  # noqa: E402
from proploop.model import bemt, polar  # noqa: E402

if idle.check().busy:
    raise SystemExit("busy")
RHO = 1.225
props = {k: p for k, p in json.loads((root / "referee/data/uiuc_static.json").read_text())["props"].items() if p["scored"]}
spec = json.loads((root / "spec/validation-cases.json").read_text())["V4_caradonna_tung"]
assert all(not p["heldout"] for p in props.values())


def errs_uiuc():
    tot = 0.0
    for p in props.values():
        D = p["diameter_in"] * 0.0254
        b = bemt.Blade(D / 2, 2, p["r_over_R"], p["chord_over_R"], p["beta_deg"])
        s = 0.0
        for pt in p["static_points"]:
            r = bemt.hover(b, pt["rpm"], n=30)
            n = pt["rpm"] / 60
            ct = r["thrust"] / (RHO * n ** 2 * D ** 4)
            cp = r["power"] / (RHO * n ** 3 * D ** 5)
            if ct <= 0 or cp <= 0:
                s += 25.0
            else:
                s += 0.5 * (math.log(ct / pt["ct"]) ** 2 + math.log(cp / pt["cp"]) ** 2)
        tot += s / len(p["static_points"])
    return tot / len(props)


def errs_ct():
    g = spec["geometry"]
    R, cut = g["R_m"], g["root_cutout_over_R"]
    xs = [cut + (1 - cut) * i / 11 for i in range(12)]
    tot = 0.0
    for pt in spec["open"]:
        b = bemt.Blade(R, 2, xs, [1 / 6] * 12, [float(pt["collective_deg"])] * 12, "naca0012", cut)
        r = bemt.hover(b, pt["rpm"], n=30)
        om = pt["rpm"] * 2 * math.pi / 60
        ct = r["thrust"] / (RHO * math.pi * R * R * (om * R) ** 2)
        tot += (math.log(ct / pt["ct"]) ** 2) if ct > 0 else 25.0
    return tot / len(spec["open"])


def J(ks, kd):
    polar.KS, polar.KD = ks, kd
    return 0.5 * errs_uiuc() + 0.5 * errs_ct()


best = (1e9, None, None)
for i in range(10):                       # ks 0.60 .. 1.05
    ks = 0.60 + 0.05 * i
    for j in range(26):                   # kd 0.5 .. 3.0
        kd = 0.5 + 0.1 * j
        v = J(ks, kd)
        if v < best[0]:
            best = (v, ks, kd)
print("coarse", best, flush=True)
_, ks0, kd0 = best
for i in range(-5, 6):
    for j in range(-5, 6):
        ks, kd = ks0 + 0.01 * i, kd0 + 0.02 * j
        if 0.6 <= ks <= 1.05 and 0.5 <= kd <= 3.0:
            v = J(ks, kd)
            if v < best[0]:
                best = (v, ks, kd)
v, ks, kd = best
polar.KS, polar.KD = ks, kd
out = {"ks": round(ks, 3), "kd": round(kd, 3), "J": v, "J_uiuc": errs_uiuc(), "J_ct": errs_ct(), "n_numbers": 83 * 6 + 2, "n_params": 2,
       "J_before": (lambda: (polar.__setattr__("KS", 0.95), polar.__setattr__("KD", 1.0), J(0.95, 1.0))[-1])()}
print(json.dumps(out))
(root / "data" / "validation").mkdir(parents=True, exist_ok=True)
(root / "data" / "validation" / "calibration-optimiser.json").write_text(json.dumps(out, indent=1))
