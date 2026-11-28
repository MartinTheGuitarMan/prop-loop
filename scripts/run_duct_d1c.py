"""D1c (proposals/09): the ducted-fan model against NASA TN D-3122 (Mort 1965), 4 ft fan, static (J = 0) CT and CP read from its Fig. 4.
Everything below was fixed BEFORE the first run (see docs/duct-validation-d1c.md): geometry from Fig. 3 and Table I, section family
naca4412 (the report gives no fan section), sigma from Table I, model version 2 unchanged, 15% criterion, no tuning."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from proploop.model import polar  # noqa: E402
from proploop.model.bemt import Blade  # noqa: E402
from proploop.model.duct_bemt import hover_duct  # noqa: E402

IN = 0.0254
R_IN = 24.0
R_OVER = [0.333, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
CHORD_IN = [3.76, 3.74, 3.67, 3.46, 3.19, 2.82, 2.49, 2.21]          # Fig. 3, curve b
BETA_FIG = [43.0, 37.6, 31.0, 25.0, 20.0, 15.9, 12.8, 10.0]           # Fig. 3, curve beta (10 deg at the tip)
SIGMA = 14.9 / (3.14159265 * 4.0 ** 2 / 4 * (1 - 0.333 ** 2))         # net exit area / rotor annulus area = 1.33
TIP_SPEED = 152.0                                                    # m/s, assumed (the report's rpm is in the figures not read)
# static CT, CP read from Fig. 4a, 4b at J = 0 (curve values; reading error about +-0.015 on CT, +-0.015 on CP)
MEAS = {11: (0.35, 0.14), 15: (0.43, 0.19), 23: (0.62, 0.31), 27: (0.73, 0.43)}


def blade(tip_angle: float) -> Blade:
    return Blade(radius=R_IN * IN, n_blades=8, r_over_R=R_OVER, chord_over_R=[c / R_IN for c in CHORD_IN],
                 twist_deg=[b - BETA_FIG[-1] + tip_angle for b in BETA_FIG], family="naca4412", hub_over_R=0.333)


def main() -> int:
    rpm = TIP_SPEED / (R_IN * IN) * 60 / (2 * 3.14159265)
    rows = []
    for tip, (ct_m, cp_m) in MEAS.items():
        r = hover_duct(blade(tip), rpm, SIGMA)
        e_ct, e_cp = r["ct"] / ct_m - 1, r["cp"] / cp_m - 1
        rows.append({"tip_angle": tip, "ct_meas": ct_m, "ct_model": round(r["ct"], 3), "ct_err": round(e_ct, 3),
                     "cp_meas": cp_m, "cp_model": round(r["cp"], 3), "cp_err": round(e_cp, 3),
                     "pass": abs(e_ct) <= 0.15 and abs(e_cp) <= 0.15})
    out = {"polar_source": polar.SOURCE, "sigma": round(SIGMA, 3), "rpm": round(rpm), "rows": rows, "pass": all(x["pass"] for x in rows)}
    p = root / "data" / "validation" / "duct-d1c.json"
    p.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
