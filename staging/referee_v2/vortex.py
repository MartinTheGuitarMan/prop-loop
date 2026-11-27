"""STAGED v2 (proposals/04): inboard filaments descend at twice the local disc induced velocity after the next blade passes.
Referee aerodynamics: lifting-line with a prescribed free helical wake (hover). Independent of the optimiser's BEMT:
no momentum/tip-loss factors; induced velocity comes from Biot-Savart over trailing vortex filaments.

Documented simplifications: wake geometry is prescribed (Kocurek-Tangler-style contraction, linear 1->2 convection
as in the K-T descent), truncated after `revs` revolutions, bound vortices of other blades ignored,
no compressibility. Pure Python.
"""
from __future__ import annotations

import math

from referee import polars

RHO = polars.RHO
MU = polars.MU


def _interp(xs, ys, x):
    if x <= xs[0]:
        return ys[0]
    if x >= xs[-1]:
        return ys[-1]
    for k in range(len(xs) - 1):
        if xs[k] <= x <= xs[k + 1]:
            t = (x - xs[k]) / (xs[k + 1] - xs[k])
            return ys[k] + t * (ys[k + 1] - ys[k])
    return ys[-1]


def _segment(P, A, B, core):
    """Velocity at P from a unit-strength straight segment A->B (Biot-Savart, Vatistas-type core)."""
    r1 = (P[0] - A[0], P[1] - A[1], P[2] - A[2])
    r2 = (P[0] - B[0], P[1] - B[1], P[2] - B[2])
    c = (r1[1] * r2[2] - r1[2] * r2[1], r1[2] * r2[0] - r1[0] * r2[2], r1[0] * r2[1] - r1[1] * r2[0])
    cc = c[0] ** 2 + c[1] ** 2 + c[2] ** 2
    ab = (B[0] - A[0], B[1] - A[1], B[2] - A[2])
    l2 = ab[0] ** 2 + ab[1] ** 2 + ab[2] ** 2
    n1 = math.sqrt(r1[0] ** 2 + r1[1] ** 2 + r1[2] ** 2)
    n2 = math.sqrt(r2[0] ** 2 + r2[1] ** 2 + r2[2] ** 2)
    if n1 < 1e-9 or n2 < 1e-9:
        return (0.0, 0.0, 0.0)
    den = cc + core * core * l2
    if den < 1e-18:
        return (0.0, 0.0, 0.0)
    dot = ab[0] * (r1[0] / n1 - r2[0] / n2) + ab[1] * (r1[1] / n1 - r2[1] / n2) + ab[2] * (r1[2] / n1 - r2[2] / n2)
    f = dot / (4 * math.pi * den)
    return (c[0] * f, c[1] * f, c[2] * f)


def _wake_z(age: float, R: float, ct: float, sigma: float, n_blades: int, omega: float, w_local: float | None) -> float:
    """Axial distance below the disc at wake age `age` (rad).
    Tip filament (w_local None): Kocurek-Tangler-style k1 then k2 = 1.41 sqrt(CT/2).
    Inboard filament: same slow near wake k1 until the next blade passes, then 2 x local disc induced velocity (Rankine-Froude doubling)."""
    k1 = 0.25 * ct / max(sigma, 1e-3)
    a1 = 2 * math.pi / n_blades
    if age <= a1:
        return R * k1 * age
    if w_local is None:
        k2 = 1.41 * math.sqrt(max(ct, 1e-6) / 2.0)
        return R * (k1 * a1 + k2 * (age - a1))
    return R * k1 * a1 + (2.0 * w_local / omega) * (age - a1)


def _contraction(age: float, ct: float) -> float:
    return 0.78 + 0.22 * math.exp(-(0.145 + 27 * ct) * age)


def hover(design: dict, rpm: float, n: int = 14, revs: float = 4.0, dage_deg: float = 20.0, wake_scale: float = 1.0,
          outer: int = 5, ground_truth_core: float = 0.02) -> dict:
    R = design["radius"]
    B = design["n_blades"]
    fam = design.get("family", "naca4412")
    omega = rpm * 2 * math.pi / 60
    r0 = design.get("hub_over_R") or design["r_over_R"][0]
    xb = [r0 + (1 - r0) * 0.5 * (1 - math.cos(math.pi * j / n)) for j in range(n + 1)]
    xc = [0.5 * (xb[i] + xb[i + 1]) for i in range(n)]
    ctrl = [(x * R, 0.0, 0.0) for x in xc]
    chord = [_interp(design["r_over_R"], design["chord_over_R"], x) * R for x in xc]
    beta = [_interp(design["r_over_R"], design["twist_deg"], x) for x in xc]
    dr = [(xb[i + 1] - xb[i]) * R for i in range(n)]
    A = math.pi * R * R
    core = ground_truth_core * R
    sigma = B * (sum(chord) / n) / (math.pi * R)
    dage = math.radians(dage_deg)
    nseg = int(revs * 2 * math.pi / dage)
    gam = [0.0] * n
    T = P = 0.0
    ct_guess = 0.004
    vi = math.sqrt(max(ct_guess, 1e-6) / 2) * omega * R
    converged = False
    wloc = [vi] * (n + 1)
    for _ in range(outer):
        # influence of unit-strength filament j (all blades) on control point i
        infl = [[None] * (n + 1) for _ in range(n)]
        for j in range(n + 1):
            rj = xb[j] * R
            for i in range(n):
                infl[i][j] = [0.0, 0.0, 0.0]
            for k in range(B):
                psi_k = 2 * math.pi * k / B
                pts = []
                for s in range(nseg + 1):
                    age = s * dage
                    rr = rj * _contraction(age, ct_guess) if wake_scale else rj
                    ang = psi_k - age
                    pts.append((rr * math.cos(ang), rr * math.sin(ang), -wake_scale * _wake_z(age, R, ct_guess, sigma, B, omega, None if j == n else wloc[j])))
                for s in range(nseg):
                    for i in range(n):
                        u = _segment(ctrl[i], pts[s], pts[s + 1], core)
                        v = infl[i][j]
                        v[0] += u[0]; v[1] += u[1]; v[2] += u[2]
        # solve for bound circulation
        for it in range(400):
            s_j = [(gam[j - 1] if j > 0 else 0.0) - (gam[j] if j < n else 0.0) for j in range(n + 1)]
            maxd = 0.0
            new = []
            for i in range(n):
                ux = sum(s_j[j] * infl[i][j][0] for j in range(n + 1))
                uy = sum(s_j[j] * infl[i][j][1] for j in range(n + 1))
                uz = sum(s_j[j] * infl[i][j][2] for j in range(n + 1))
                wt = omega * ctrl[i][0] - uy
                wz = -uz
                w = math.hypot(wt, wz)
                phi = math.atan2(wz, wt)
                alpha = beta[i] - math.degrees(phi)
                cl, cd = polars.cl_cd(alpha, RHO * w * chord[i] / MU, fam)
                g = 0.5 * w * chord[i] * cl
                new.append(g)
                maxd = max(maxd, abs(g - gam[i]))
            gam = [0.7 * gam[i] + 0.3 * new[i] for i in range(n)]
            if maxd < 1e-5:
                converged = True
                break
        s_j = [(gam[j - 1] if j > 0 else 0.0) - (gam[j] if j < n else 0.0) for j in range(n + 1)]
        T = Q = 0.0
        for i in range(n):
            uy = sum(s_j[j] * infl[i][j][1] for j in range(n + 1))
            uz = sum(s_j[j] * infl[i][j][2] for j in range(n + 1))
            wt = omega * ctrl[i][0] - uy
            wz = -uz
            w = math.hypot(wt, wz)
            phi = math.atan2(wz, wt)
            alpha = beta[i] - math.degrees(phi)
            cl, cd = polars.cl_cd(alpha, RHO * w * chord[i] / MU, fam)
            q = 0.5 * RHO * w * w * chord[i] * dr[i] * B
            T += q * (cl * math.cos(phi) - cd * math.sin(phi))
            Q += q * (cl * math.sin(phi) + cd * math.cos(phi)) * ctrl[i][0]
        P = Q * omega
        wz_c = []
        for i in range(n):
            uz = sum(s_j[j] * infl[i][j][2] for j in range(n + 1))
            wz_c.append(max(-uz, 0.2 * vi))
        wloc = [wz_c[0]] + [0.5 * (wz_c[j - 1] + wz_c[j]) for j in range(1, n)] + [wz_c[-1]]
        ct_guess = max(T, 1e-3) / (RHO * A * (omega * R) ** 2)
        vi = math.sqrt(max(T, 1e-3) / (2 * RHO * A))
    ideal = max(T, 1e-9) ** 1.5 / math.sqrt(2 * RHO * A)
    return {"thrust": T, "power": P, "torque": P / omega if omega else 0.0, "fm": ideal / P if P > 0 and T > 0 else 0.0,
            "tip_mach": omega * R / 340.3, "converged": converged, "ct": T / (RHO * A * (omega * R) ** 2),
            "cp": P / (RHO * A * (omega * R) ** 3)}
