"""Ducted rotor in hover: blade-element model with the duct momentum closure (proposal 09, step D1c; trial code, not used by the loop).

Per annulus, ideal duct momentum with expansion ratio sigma (exit area / rotor annulus area): total thrust dT_tot = rho * dA * vi^2 / sigma,
of which the rotor carries the fraction 1/(2 sigma) (duct.thrust_fraction_rotor). So the blade-element thrust must equal
dT_rotor = pi * rho * r * vi^2 / sigma^2 per unit radius. No tip loss (the duct removes the tip vortex; tip clearance is 0.06% D in the
test case, so no clearance loss either). The section polar is the loop's version-2 model, unchanged."""
from __future__ import annotations

import math

from . import momentum
from .bemt import Blade, _interp
from .polar import MU, cl_cd

RHO = momentum.RHO


def _element(blade: Blade, r: float, omega: float, beta_deg: float, chord: float, sigma: float):
    B = blade.n_blades
    ut = omega * r

    def residual(vi: float):
        phi = math.atan2(vi, ut)
        w = math.hypot(vi, ut)
        cl, cd = cl_cd(beta_deg - math.degrees(phi), RHO * w * chord / MU, blade.family)
        dT_be = 0.5 * RHO * w * w * chord * B * (cl * math.cos(phi) - cd * math.sin(phi))
        dT_mom = math.pi * RHO * r * vi * vi / (sigma * sigma)
        return dT_be - dT_mom, w, phi, cl, cd

    lo, hi = 1e-6, 4.0 * max(ut, 1.0)
    flo, fhi = residual(lo)[0], residual(hi)[0]
    if flo * fhi > 0:
        return 0.0, 0.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        fm = residual(mid)[0]
        if fm * flo > 0:
            lo, flo = mid, fm
        else:
            hi = mid
    _, w, phi, cl, cd = residual(0.5 * (lo + hi))
    q = 0.5 * RHO * w * w * chord * B
    return q * (cl * math.cos(phi) - cd * math.sin(phi)), q * (cl * math.sin(phi) + cd * math.cos(phi)) * r


def hover_duct(blade: Blade, rpm: float, sigma: float, n: int = 40) -> dict:
    """Rotor thrust (N), shaft power (W) of the blades in the duct; total thrust = rotor thrust * 2 sigma (ideal split)."""
    R = blade.radius
    omega = rpm * 2 * math.pi / 60
    r0 = blade.hub_over_R if blade.hub_over_R is not None else blade.r_over_R[0]
    dr = (1 - r0) * R / n
    T = Q = 0.0
    for i in range(n):
        x = r0 + (1 - r0) * (i + 0.5) / n
        dT, dQ = _element(blade, x * R, omega, _interp(blade.r_over_R, blade.twist_deg, x), _interp(blade.r_over_R, blade.chord_over_R, x) * R, sigma)
        T += dT * dr
        Q += dQ * dr
    P = Q * omega
    T_tot = T * 2.0 * sigma
    d = 2 * R
    return {"rotor_thrust": T, "thrust": T_tot, "power": P,
            "ct": T_tot / (RHO * (omega / (2 * math.pi)) ** 2 * d ** 4), "cp": P / (RHO * (omega / (2 * math.pi)) ** 3 * d ** 5)}
