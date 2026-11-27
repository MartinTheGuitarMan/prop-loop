"""Fast parametric airfoil polar for Stage 1 (deliberately simple; constants fixed, never tuned on validation data)."""
from __future__ import annotations

import math

MU = 1.789e-5
RHO = 1.225

# Section families: zero-lift angle (deg), max lift, minimum drag at Re=1e6.
FAMILIES = {
    "naca4412": {"alpha0": -4.0, "clmax": 1.55, "cd0": 0.0085},
    "naca0012": {"alpha0": 0.0, "clmax": 1.30, "cd0": 0.0080},
}


def cl_cd(alpha_deg: float, re: float, family: str = "naca4412") -> tuple[float, float]:
    f = FAMILIES[family]
    a = math.radians(alpha_deg - f["alpha0"])
    slope = 2.0 * math.pi * 0.95  # a bit below thin-airfoil 2*pi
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
    return cl, cd
