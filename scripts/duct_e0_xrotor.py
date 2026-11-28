"""E0 (proposals/11): the NASA TN D-3122 4-foot fan in XROTOR's ducted formulation, against the measured static CT, CP and against the
optimiser's ducted blade-element result (docs/duct-validation-d1c.md). A cross-check of the BLADE side; XROTOR takes only the area ratio
for the duct, so it is not an independent judge of the duct. Fixed before the first run: geometry, tip speed, section constants (XFOIL-derived,
as the QPROP adapter does), the area ratio 1.334 (annulus basis, same as the optimiser run) with 1.186 (gross-disc basis) as a labelled
sensitivity, thrust taken as the total XROTOR reports. No tuning. Run on the Mini."""
import json
import math
import re
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root)); sys.path.insert(0, str(root / "src")); sys.path.insert(0, str(root / "scripts"))
from referee.external import qprop  # noqa: E402  (section_constants only)
import run_duct_d1c as d1c  # noqa: E402

XROTOR = root / "data" / "build" / "02" / "Xrotor" / "bin" / "xrotor"
RHO = 1.225
D = 2 * d1c.R_IN * d1c.IN
R = D / 2


def interp(xs, ys, x):
    for i in range(len(xs) - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / (xs[i + 1] - xs[i]); return ys[i] + t * (ys[i + 1] - ys[i])
    return ys[0] if x < xs[0] else ys[-1]


def prop_file(tip_angle: float, re_sec: float, rpm: float) -> str:
    c = qprop.section_constants("naca4412", re_sec)
    a0 = -math.degrees(c["CL0"] / c["CLa"]) if c["CLa"] else 0.0
    n = 30
    xs = [d1c.R_OVER[0] + (1 - d1c.R_OVER[0]) * i / (n - 1) for i in range(n)]
    L = ["XROTOR VERSION:  7.54", "NASA TN D-3122 4 ft fan, E0", "!         Rho          Vso          Rmu           Alt",
         f"   {RHO:.4f}       340.00      0.17890E-04  0.00000E+00", "!         Rad          Vel          Adv          Rake",
         f"  {R:.5f}      0.10000E-01  {0.01 / (rpm * 2 * math.pi / 60 * R):.5E}  0.00000E+00", "!         XI0          XIW", f"  {d1c.R_OVER[0]:.5f}      {d1c.R_OVER[0]:.5f}",
         "!  Naero", "     1", "!   Xisection", "  0.00000E+00", "!       A0deg        dCLdA        CLmax         CLmin",
         f"  {a0:.5f}   {c['CLa']:.5f}   {c['CLmax']:.5f}   {c['CLmin']:.5f}", "!  dCLdAstall     dCLstall      Cmconst         Mcrit",
         "  0.10000      0.10000     -0.10000      0.80000", "!       CDmin      CLCDmin     dCDdCL^2",
         f"  {c['CD0']:.5E}   {c['CLCD0']:.5f}   {c['CD2']:.5f}", "!        REref        REexp", f"  {c['REref']:.5E}  -0.40000",
         "!LVDuct  LDuct   LWind", "  T       T       F", "!   II Nblds", f"    {n}     8",
         "!         r/R          C/R     Beta0deg         Ubody"]
    for x in xs:
        ch = interp(d1c.R_OVER, [c_ / d1c.R_IN for c_ in d1c.CHORD_IN], x)
        be = interp(d1c.R_OVER, [b - d1c.BETA_FIG[-1] + tip_angle for b in d1c.BETA_FIG], x)
        L.append(f"  {x:.5f}      {ch:.5f}       {be:.3f}      0.00000E+00")
    return "\n".join(L) + "\n"


def run(tip_angle: float, vrat: float, rpm: float, re_sec: float) -> dict:
    with tempfile.TemporaryDirectory() as t:
        Path(t, "fan.prop").write_text(prop_file(tip_angle, re_sec, rpm))
        script = f"load fan.prop\nvrat {vrat}\noper\nrpm {rpm}\n\n\nquit\n"
        p = subprocess.run(["perl", "-e", "alarm 60; exec @ARGV", str(XROTOR)], input=script, text=True, capture_output=True, cwd=t, timeout=90)
    out = p.stdout
    ms = re.findall(r"thrust\(N\)\s*:\s*([-\d.Ee+]+)\s+power\(W\)\s*:\s*([-\d.Ee+]+)\s+torque\(N-m\):\s*([-\d.Ee+]+)", out)
    tns = re.findall(r"Tnacel\(N\)\s*:\s*([-\d.Ee+]+)", out)
    vds = re.findall(r"Vdisk/Vslip:\s*([-\d.Ee+]+)", out)
    m = ms[-1] if ms else None             # the LAST block: the one after `oper` with the requested duct ratio (the first is XROTOR's solution at load, ratio 1)
    tn = tns[-1] if tns else None
    if not m:
        return {"error": "no result parsed", "tail": out[-600:]}
    T, P = float(m[0]), float(m[1])
    n_rps = rpm / 60
    return {"thrust_n": T, "power_w": P, "tnacel_n": float(tn) if tn else None, "vdisk_over_vslip": float(vds[-1]) if vds else None,
            "ct": T / (RHO * n_rps ** 2 * D ** 4), "cp": P / (RHO * n_rps ** 3 * D ** 5)}


def main() -> int:
    rpm = d1c.TIP_SPEED / R * 60 / (2 * math.pi)
    prev = {r["tip_angle"]: r for r in json.loads((root / "data" / "validation" / "duct-d1c.json").read_text())["rows"]}
    rows = []
    for tip, (ct_m, cp_m) in d1c.MEAS.items():
        row = {"tip_angle": tip, "ct_meas": ct_m, "cp_meas": cp_m, "ct_optimiser": prev[tip]["ct_model"], "cp_optimiser": prev[tip]["cp_model"]}
        for label, vrat in (("annulus_1.334", 1 / d1c.SIGMA), ("gross_1.186", 1 / 1.186)):
            r = run(tip, round(vrat, 4), rpm, 5e5)
            if "error" in r:
                row[label] = r; continue
            row[label] = {"ct": round(r["ct"], 3), "cp": round(r["cp"], 3), "ct_err": round(r["ct"] / ct_m - 1, 3), "cp_err": round(r["cp"] / cp_m - 1, 3),
                          "tnacel_over_thrust": round(r["tnacel_n"] / r["thrust_n"], 3) if r["tnacel_n"] and r["thrust_n"] else None, "vdisk_over_vslip": r["vdisk_over_vslip"]}
        rows.append(row)
    out = {"rpm": round(rpm), "rows": rows}
    (root / "data" / "validation" / "duct-e0.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
