"""Blade element momentum theory in hover with Prandtl tip and hub loss (Stage 1 model)."""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import momentum
from .polar import MU, cl_cd

RHO = momentum.RHO


@dataclass
class Blade:
    radius: float                       # m
    n_blades: int
    r_over_R: list[float]               # station centres, ascending, includes root cutout .. 1
    chord_over_R: list[float]
    twist_deg: list[float]              # geometric pitch angle beta at each station (incl. collective)
    family: str = "naca4412"
    hub_over_R: float | None = None     # root cutout; default first station


def _interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    lo, hi = 0, len(xs) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if xs[mid] <= x:
            lo = mid
        else:
            hi = mid
    t = (x - xs[lo]) / (xs[hi] - xs[lo])
    return ys[lo] + t * (ys[hi] - ys[lo])


def _element(blade: Blade, r: float, omega: float, beta_deg: float, chord: float, tip_loss: bool = True):
    """Solve one station. Returns (dT/dr, dQ/dr)."""
    R = blade.radius
    B = blade.n_blades
    rh = (blade.hub_over_R if blade.hub_over_R is not None else blade.r_over_R[0]) * R
    ut = omega * r

    def residual(vi: float):
        phi = math.atan2(vi, ut)
        F = 1.0
        if tip_loss:
            sphi = max(math.sin(phi), 1e-6)
            ft = B / 2.0 * (R - r) / (r * sphi)
            fh = B / 2.0 * (r - rh) / (rh * sphi)
            F = (2 / math.pi) * math.acos(min(1.0, math.exp(-ft))) * (2 / math.pi) * math.acos(min(1.0, math.exp(-max(fh, 0.0))))
            F = max(F, 1e-3)
        w = math.hypot(vi, ut)
        alpha = beta_deg - math.degrees(phi)
        cl, cd = cl_cd(alpha, RHO * w * chord / MU, blade.family)
        dT_be = 0.5 * RHO * w * w * chord * B * (cl * math.cos(phi) - cd * math.sin(phi))
        dT_mom = 4.0 * math.pi * RHO * r * F * vi * vi
        return dT_be - dT_mom, w, phi, cl, cd

    lo, hi = 1e-6, 4.0 * max(ut, 1.0)
    flo = residual(lo)[0]
    fhi = residual(hi)[0]
    if flo * fhi > 0:  # no root: element produces no thrust
        return 0.0, 0.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        fm = residual(mid)[0]
        if fm * flo > 0:
            lo, flo = mid, fm
        else:
            hi = mid
    _, w, phi, cl, cd = residual(0.5 * (lo + hi))
    dT = 0.5 * RHO * w * w * chord * B * (cl * math.cos(phi) - cd * math.sin(phi))
    dQ = 0.5 * RHO * w * w * chord * B * (cl * math.sin(phi) + cd * math.cos(phi)) * r
    return dT, dQ


def hover(blade: Blade, rpm: float, n: int = 40, tip_loss: bool = True) -> dict:
    """Thrust (N), shaft power (W), torque, figure of merit, tip Mach at the given rpm. Static, no wind."""
    R = blade.radius
    omega = rpm * 2 * math.pi / 60
    r0 = (blade.hub_over_R if blade.hub_over_R is not None else blade.r_over_R[0])
    xs = [r0 + (1 - r0) * (i + 0.5) / n for i in range(n)]
    dr = (1 - r0) * R / n
    T = Q = 0.0
    for x in xs:
        chord = _interp(blade.r_over_R, blade.chord_over_R, x) * R
        beta = _interp(blade.r_over_R, blade.twist_deg, x)
        dT, dQ = _element(blade, x * R, omega, beta, chord, tip_loss)
        T += dT * dr
        Q += dQ * dr
    P = Q * omega
    A = math.pi * R * R
    fm = momentum.figure_of_merit(T, P, A) if T > 0 and P > 0 else 0.0
    return {"thrust": T, "power": P, "torque": Q, "fm": fm, "tip_mach": omega * R / 340.3, "ct": T / (RHO * A * (omega * R) ** 2),
            "cp": P / (RHO * A * (omega * R) ** 3)}
