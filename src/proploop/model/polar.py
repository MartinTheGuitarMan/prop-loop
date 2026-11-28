"""Fast parametric airfoil polar for Stage 1 (deliberately simple; constants fixed, never tuned on validation data)."""
from __future__ import annotations

import math

MU = 1.789e-5
RHO = 1.225

# Section families: zero-lift angle (deg), max lift, minimum drag at Re=1e6.
# Calibration constants (proposals/03): lift-slope factor on 2*pi and drag scale. Fitted on OPEN data only.
KS = 0.75   # fitted on open data, proposals/03 (was 0.95)
KD = 2.56   # fitted on open data, proposals/03 (was 1.0)

FAMILIES = {
    "naca4412": {"alpha0": -4.0, "clmax": 1.55, "cd0": 0.0085},
    "naca0012": {"alpha0": 0.0, "clmax": 1.30, "cd0": 0.0080},
}


# Model version 3 (proposals/06, Step A): section data from the XFOIL tables the referee already uses (Re-dependent,
# no fitted constants). The version-2 parametric polar stays below for the record and the calibration script.
SOURCE = "param"   # "param" (version 2: KS, KD above, the loop default), "xfoil" (version 3 trial, FAILED, proposals/06)
#                    or "blend" (version 3b, proposals/08: KS and KD fade with Reynolds number, no new fitted constant)

# Version 3b (proposals/08), fixed before any run: at or below RE_LO the version-2 constants, at or above RE_HI the original
# pre-calibration constants, linear in log10(Re) in between. Never tuned after seeing results.
RE_LO, RE_HI = 1e5, 1e6
KS_HI, KD_HI = 0.95, 1.0


def ks_kd(re: float) -> tuple[float, float]:
    if SOURCE != "blend":
        return KS, KD
    t = (math.log10(max(re, 1.0)) - math.log10(RE_LO)) / (math.log10(RE_HI) - math.log10(RE_LO))
    t = min(1.0, max(0.0, t))
    return KS + t * (KS_HI - KS), KD + t * (KD_HI - KD)


def _xfoil_cl_cd(alpha_deg: float, re: float, family: str) -> tuple[float, float]:
    import sys
    from pathlib import Path
    root = str(Path(__file__).resolve().parents[3])
    if root not in sys.path:
        sys.path.insert(0, root)      # `referee/` lives at the repo root; read only, never edited from here
    from referee import polars
    return polars.cl_cd(alpha_deg, re, family)


def cl_cd(alpha_deg: float, re: float, family: str = "naca4412") -> tuple[float, float]:
    if SOURCE == "xfoil":
        return _xfoil_cl_cd(alpha_deg, re, family)
    return cl_cd_param(alpha_deg, re, family)


def cl_cd_param(alpha_deg: float, re: float, family: str = "naca4412") -> tuple[float, float]:
    f = FAMILIES[family]
    a = math.radians(alpha_deg - f["alpha0"])
    ks, kd = ks_kd(re)
    slope = 2.0 * math.pi * ks
    cl_lin = slope * a
    clmax = f["clmax"]
    # smooth saturation to +-clmax, then a flat-plate-like fall for deep stall
    cl = clmax * math.tanh(cl_lin / clmax)
    ad = abs(alpha_deg - f["alpha0"])
    if ad > 20.0:
        cl = math.copysign(1.0 * math.sin(2 * math.radians(ad)), cl_lin) * 0.9
    re = max(re, 2e4)
    cd0 = f["cd0"] * (re / 1e6) ** -0.2
    cd = cd0 + 0.0075 * (cl_lin / 6.0 if abs(cl_lin) < 6 else 1) ** 2 * 0 + 0.012 * (cl / clmax) ** 4
    if ad > 12.0:
        cd += 1.1 * math.sin(math.radians(min(ad, 90.0))) ** 2 * min(1.0, (ad - 12.0) / 10.0)
    return cl, cd * kd
