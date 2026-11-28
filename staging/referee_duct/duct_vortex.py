"""STAGED (proposal 11, E1): ducted-rotor hover referee. Unlocked, not used by the loop, not in referee/.

Independent of the optimiser's duct momentum closure (src/proploop/model/duct.py, duct_bemt.py): nothing here assumes a thrust split or an
expansion ratio. The flow is axisymmetric potential flow built from vortex rings:
  - Rotor: B blades of blade elements, bound circulation G_i (Kutta-Joukowski lift, XFOIL polars from referee/polars.py). In the azimuthal
    average the trailed vorticity becomes ring tubes at the element boundaries; tube j sheds rings of circulation
    c_j = B*(G[j-1]-G[j])*Omega/(2 pi) per unit time, convected along a prescribed streamtube that follows the duct (area ratio, no
    free contraction). Swirl at the disc = half the far-wake value, G*B/(4 pi r), in the direction of rotation (relative tangential speed Omega r - G*B/(4 pi r)); no swirl-duct interaction.
  - Duct: a closed body of revolution (thick section, both surfaces) as constant-strength vortex-ring panels. The metal is at rest: the
    tangential velocity just inside every panel is zero, so each panel's strength equals the flow speed along it (this also fixes the
    circulation around the section, which a normal-velocity condition alone leaves free). One more equation, the trailing-edge Kutta
    condition (equal static pressure on both sides, with the rotor's total-head rise on the inner streamline: u_in^2 - u_out^2 =
    2 c_tip), is added and the K+1 equations are solved in the least-squares sense. The tip tube is the wall's own sheet inside the duct;
    beyond the trailing edge it continues as a free tube moving at the mean of the two surface speeds.
  - Duct force from surface pressure (Bernoulli, total head raised by rho*c_tip on the inner surface downstream of the rotor plane).
No constant in this file is fitted to data. Documented simplifications: no separation, no viscous duct drag, no tip-gap flow (flagged when
clearance/D >= 1%), no centerbody or stator vorticity (the centerbody radius only sets the flow area), swirl pressure ignored, wake
truncated after a fixed number of revolutions. Pure Python.
"""
from __future__ import annotations

import math

from referee import polars

RHO = polars.RHO
MU = polars.MU
PI = math.pi

_GL_X = (0.1834346424956498, 0.5255324099163290, 0.7966664774136267, 0.9602898564975363)
_GL_W = (0.3626837833783620, 0.3137066458778873, 0.2223810344533745, 0.1012285362903763)
_GL = [(-x, w) for x, w in zip(_GL_X, _GL_W)] + [(x, w) for x, w in zip(_GL_X, _GL_W)]


def _ellip(k2: float) -> tuple[float, float]:
    """Complete elliptic integrals K, E of parameter m = k2 (0 <= k2 < 1) by the arithmetic-geometric mean."""
    a = 1.0
    b = math.sqrt(max(1.0 - k2, 1e-300))
    s = 0.5 * k2
    p = 1.0
    for _ in range(40):
        an = 0.5 * (a + b)
        cn = 0.5 * (a - b)
        b = math.sqrt(a * b)
        a = an
        s += p * cn * cn
        p *= 2.0
        if abs(cn) < 1e-16:
            break
    K = PI / (2.0 * a)
    return K, K * (1.0 - s)


def ring_velocity(a: float, z0: float, r: float, z: float, core: float = 0.0) -> tuple[float, float]:
    """(u_r, u_z) at (r, z) from a vortex ring of unit circulation, radius a, at axial position z0.
    Vorticity along +theta: the ring induces +z inside it. A core radius `core` (m) bounds the near field."""
    if a < 1e-12:
        return 0.0, 0.0
    zeta = z - z0
    c2 = core * core
    s2 = (a + r) ** 2 + zeta * zeta + c2
    d2 = (a - r) ** 2 + zeta * zeta + c2
    k2 = 4.0 * a * r / s2
    K, E = _ellip(min(k2, 1.0 - 1e-15))
    pre = 1.0 / (2.0 * PI * math.sqrt(s2))
    uz = pre * (K + (a * a - r * r - zeta * zeta) / d2 * E)
    ur = pre * zeta / r * (-K + (a * a + r * r + zeta * zeta) / d2 * E) if r > 1e-12 else 0.0
    return ur, uz


def _solve(A: list[list[float]], B: list[list[float]]) -> list[list[float]]:
    """X = A^-1 B by Gauss-Jordan with partial pivoting (small dense systems)."""
    n = len(A)
    m = len(B[0])
    M = [A[i][:] + B[i][:] for i in range(n)]
    for c in range(n):
        p = max(range(c, n), key=lambda i: abs(M[i][c]))
        if abs(M[p][c]) < 1e-14:
            raise ValueError("singular system")
        M[c], M[p] = M[p], M[c]
        piv = M[c][c]
        M[c] = [v / piv for v in M[c]]
        for i in range(n):
            if i != c and M[i][c] != 0.0:
                f = M[i][c]
                M[i] = [vi - f * vc for vi, vc in zip(M[i], M[c])]
    return [row[n:] for row in M]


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


class Body:
    """Body of revolution as constant-strength vortex-ring panels (strength = ring circulation per unit contour length, +theta sense).
    nodes: (z, r) polygon. wrap=True closes it (duct); wrap=False is an open contour whose ends are on the axis (sphere test).
    The control point of panel k is its midpoint; the normal velocity there is zero."""

    def __init__(self, nodes: list[tuple[float, float]], wrap: bool = True):
        self.nodes = nodes
        self.wrap = wrap
        K = len(nodes) if wrap else len(nodes) - 1
        self.K = K
        P = nodes + ([nodes[0]] if wrap else [])
        self.p0 = [P[k] for k in range(K)]
        self.p1 = [P[k + 1] for k in range(K)]
        self.len = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(self.p0, self.p1)]
        self.t = [((b[0] - a[0]) / ln, (b[1] - a[1]) / ln) for a, b, ln in zip(self.p0, self.p1, self.len)]
        self.mid = [(0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1])) for a, b in zip(self.p0, self.p1)]
        area = 0.0
        pts = nodes + [nodes[0]]
        for (z0, r0), (z1, r1) in zip(pts[:-1], pts[1:]):
            area += z0 * r1 - z1 * r0
        self.s = 1.0 if area > 0 else -1.0  # +1: counter-clockwise in (z, r)
        self.n = [(self.s * t[1], -self.s * t[0]) for t in self.t]  # outward normal (n_z, n_r)
        self.Bn = None

    def panel_velocity(self, k: int, r: float, z: float, core: float = 1e-6) -> tuple[float, float]:
        """(u_r, u_z) at (r, z) from panel k with unit strength."""
        a, b, ln = self.p0[k], self.p1[k], self.len[k]
        near = min(math.hypot(z - a[0], r - a[1]), math.hypot(z - b[0], r - b[1]), math.hypot(z - self.mid[k][0], r - self.mid[k][1]))
        nsub = 4 if near < 2.0 * ln else 1
        ur = uz = 0.0
        for q in range(nsub):
            s0, s1 = q / nsub, (q + 1) / nsub
            for x, w in _GL:
                s = s0 + (s1 - s0) * 0.5 * (x + 1.0)
                pz = a[0] + (b[0] - a[0]) * s
                pr = a[1] + (b[1] - a[1]) * s
                u1, u2 = ring_velocity(pr, pz, r, z, core)
                f = w * 0.5 * (s1 - s0) * ln
                ur += u1 * f
                uz += u2 * f
        return ur, uz

    def build(self) -> None:
        K = self.K
        self.Bn = [[0.0] * K for _ in range(K)]
        self.Bt = [[0.0] * K for _ in range(K)]
        for k in range(K):
            cz, cr = self.mid[k]
            for j in range(K):
                ur, uz = self.panel_velocity(j, cr, cz)
                self.Bn[k][j] = ur * self.n[k][1] + uz * self.n[k][0]
                self.Bt[k][j] = ur * self.t[k][1] + uz * self.t[k][0]
            # external tangential velocity = principal value + half the jump (jump along t = s * strength)
            self.Bt[k][k] += 0.5 * self.s


def sphere_check(radius: float = 1.0, panels: int = 40, U: float = 1.0) -> dict:
    """Validation of Body on a sphere in a uniform stream along +z (exact surface speed 1.5 U sin(theta))."""
    nodes = [(-radius * math.cos(PI * k / panels), radius * math.sin(PI * k / panels)) for k in range(panels + 1)]
    b = Body(nodes, wrap=False)
    b.build()
    K = b.K
    A = [row[:] for row in b.Bn]
    rhs = [[-U * b.n[k][0]] for k in range(K)]
    gam = [v[0] for v in _solve(A, rhs)]
    out = []
    for k in range(K):
        ut = sum(b.Bt[k][j] * gam[j] for j in range(K)) + U * b.t[k][0]
        th = math.atan2(b.mid[k][1], -b.mid[k][0])  # polar angle from the front pole
        out.append((th, abs(ut), 1.5 * U * math.sin(th)))
    return {"max_rel_err": max(abs(u - e) / max(e, 1e-9) for th, u, e in out if 0.3 < th < PI - 0.3), "points": out}


def body_in_stream(nodes: list[tuple[float, float]], U: float = 10.0, kutta_weight: float = 10.0) -> dict:
    """A closed duct section alone in a uniform axial stream (no rotor): same equations as DuctRotor (interior at rest, trailing-edge Kutta
    with equal speeds, least squares). D'Alembert: the axial pressure force must be ~0. Returns force / (q * pi * R_inner^2)."""
    b = Body(nodes, wrap=True)
    b.build()
    K = b.K
    rows = [[b.Bt[k][j] - (b.s if j == k else 0.0) for j in range(K)] for k in range(K)]
    rows.append([kutta_weight * (b.Bt[K - 1][j] + b.Bt[0][j]) for j in range(K)])
    rhs = [-U * b.t[k][0] for k in range(K)] + [-kutta_weight * U * (b.t[K - 1][0] + b.t[0][0])]
    N = [[sum(rows[r][a] * rows[r][c] for r in range(K + 1)) for c in range(K)] for a in range(K)]
    y = [[sum(rows[r][a] * rhs[r] for r in range(K + 1))] for a in range(K)]
    g = [v[0] for v in _solve(N, y)]
    Ut = [sum(b.Bt[k][j] * g[j] for j in range(K)) + U * b.t[k][0] for k in range(K)]
    F = sum(-0.5 * RHO * Ut[k] ** 2 * b.n[k][0] * 2 * PI * b.mid[k][1] * b.len[k] for k in range(K))
    r_ref = min(p[1] for p in nodes)
    return {"axial_force_over_qA": F / (0.5 * RHO * U * U * PI * r_ref ** 2), "max_speed_over_U": max(abs(u) for u in Ut) / U}


class DuctRotor:
    """A blade set in a closed duct body. Build once, then call solve() for each blade-angle offset.
    duct: nodes (closed contour from the outer trailing edge around the nose to the inner trailing edge, counter-clockwise in (z, r)),
    inner (z, r) points of the inner surface from nose to trailing edge (sets the flow area), z_te, r_te, z_rotor, hub_z/hub_r, clearance."""

    def __init__(self, design: dict, duct: dict, rpm: float, n: int = 14, rings_per_rev: int = 48, growth: float = 1.08,
                 wake_revs: float = 60.0, core_frac: float = 0.02, drag_free: bool = False, swirl: bool = True):
        self.design = design
        self.duct = duct
        self.R = design["radius"]
        self.B = design["n_blades"]
        self.fam = design.get("family", "naca4412")
        self.omega = rpm * 2 * PI / 60
        self.n = n
        self.drag_free = drag_free
        self.swirl = 1.0 if swirl else 0.0
        self.core = core_frac * self.R
        R = self.R
        r0 = design.get("hub_over_R") or design["r_over_R"][0]
        self.xb = [r0 + (1 - r0) * j / n for j in range(n + 1)]
        self.xc = [0.5 * (self.xb[i] + self.xb[i + 1]) for i in range(n)]
        self.rb = [x * R for x in self.xb]
        self.rc = [x * R for x in self.xc]
        self.dr = [(self.xb[i + 1] - self.xb[i]) * R for i in range(n)]
        self.chord = [_interp(design["r_over_R"], design["chord_over_R"], x) * R for x in self.xc]
        self.beta0 = [_interp(design["r_over_R"], design["twist_deg"], x) for x in self.xc]
        self.in_z = [p[0] for p in duct["inner"]]
        self.in_r = [p[1] for p in duct["inner"]]
        self.L = duct["z_te"]
        self.r_te = duct["r_te"]
        self.zr = duct["z_rotor"]
        self.hub_z = duct.get("hub_z") or [0.0, self.L]
        self.hub_r = duct.get("hub_r") or [self.rb[0], self.rb[0]]
        self.rh0 = self._rh(self.zr)
        self.A0 = PI * (self._rd(self.zr) ** 2 - self.rh0 ** 2)
        self.tight = clearance_ok(design, duct)  # validity flag: tip clearance under 1% of D
        T_rev = 2 * PI / self.omega
        dt = T_rev / rings_per_rev
        self.dts = []
        t = 0.0
        while t < wake_revs * T_rev:
            self.dts.append(dt)
            t += dt
            dt *= growth
        self.body = Body(duct["nodes"], wrap=True)
        self.body.build()
        K = self.body.K
        self.K = K
        self.Dd = [[self.body.panel_velocity(k, self.rc[i], self.zr)[1] for k in range(K)] for i in range(n)]
        # Interior-at-rest rows (tangential velocity just inside = principal value - half the jump = 0) plus the Kutta row between panel 0
        # (outer surface, leaves the trailing edge) and panel K-1 (inner surface, arrives at it); least squares.
        self.w_kutta = 10.0
        Bt = self.body.Bt
        rows = [[Bt[k][j] - (self.body.s if j == k else 0.0) for j in range(K)] for k in range(K)]
        rows.append([self.w_kutta * (Bt[K - 1][j] + Bt[0][j]) for j in range(K)])
        N = [[sum(rows[r][a_] * rows[r][b_] for r in range(K + 1)) for b_ in range(K)] for a_ in range(K)]
        eye = [[1.0 if i == j else 0.0 for j in range(K)] for i in range(K)]
        Ninv = _solve(N, eye)
        self.Pinv = [[sum(Ninv[a_][b_] * rows[r][b_] for b_ in range(K)) for r in range(K + 1)] for a_ in range(K)]
        nose = min(range(K), key=lambda k: self.body.mid[k][0])
        self.is_inner = [k > nose for k in range(K)]
        self.area = [2 * PI * self.body.mid[k][1] * self.body.len[k] for k in range(K)]

    def _rd(self, z: float) -> float:
        return _interp(self.in_z, self.in_r, min(z, self.L))

    def _rh(self, z: float) -> float:
        return _interp(self.hub_z, self.hub_r, min(z, self.L))

    def _area(self, z: float) -> float:
        return PI * (self._rd(z) ** 2 - self._rh(z) ** 2)

    def _wake(self, w0: list[float], w_bar: float) -> list[list[tuple[float, float, float]]]:
        """Rings (radius, z, dt) per tube. Tubes 0..n-1 follow the streamtube mapped from the disc by the flow-area ratio at the local
        fluid speed. The tip tube (index n) exists only beyond the trailing edge (inside the duct it is the wall's own sheet) and moves at w_bar."""
        out = []
        for j in range(self.n + 1):
            rings = []
            if j == self.n:
                z = self.L
                for dt in self.dts:
                    z += 0.5 * dt * w_bar
                    rings.append((self.r_te, z, dt))
                    z += 0.5 * dt * w_bar
            else:
                s_j = max(self.rb[j] ** 2 - self.rh0 ** 2, 0.0)
                z = self.zr
                for dt in self.dts:
                    z += 0.5 * dt * w0[j] * self.A0 / self._area(z)
                    a = math.sqrt(self._rh(z) ** 2 + s_j * self._area(z) / self.A0)
                    rings.append((a, z, dt))
                    z += 0.5 * dt * w0[j] * self.A0 / self._area(z)
            out.append(rings)
        return out

    def solve(self, offset_deg: float = 0.0, outer: int = 10, ctol: float = 1e-5, w_init: float = 8.0, verbose: bool = False) -> dict:
        n, K, B, om = self.n, self.K, self.B, self.omega
        bd = self.body
        beta = [b + offset_deg for b in self.beta0]
        k_c = B * om / (2 * PI)
        w0 = [w_init] * (n + 1)
        w_bar = 0.5 * w_init
        gam = [0.0] * n
        converged = False
        for it in range(outer):
            rings = self._wake(w0, w_bar)
            Wd = [[0.0] * (n + 1) for _ in range(n)]
            Wt = [[0.0] * (n + 1) for _ in range(K)]
            for j in range(n + 1):
                for (a, z, dt) in rings[j]:
                    for i in range(n):
                        Wd[i][j] += ring_velocity(a, z, self.rc[i], self.zr, self.core)[1] * dt
                    for k in range(K):
                        cz, cr = bd.mid[k]
                        ur, uz = ring_velocity(a, z, cr, cz, self.core)
                        Wt[k][j] += (ur * bd.t[k][1] + uz * bd.t[k][0]) * dt
            rhs = [[-v for v in row] for row in Wt]
            kut = [-self.w_kutta * (Wt[K - 1][j] + Wt[0][j]) for j in range(n + 1)]
            kut[n] += self.w_kutta / w_bar  # Kutta: U_in - U_out = c_tip / w_bar (w_bar = mean of the two surface speeds)
            rhs.append(kut)
            Sd = [[sum(self.Pinv[a][r] * rhs[r][j] for r in range(K + 1)) for j in range(n + 1)] for a in range(K)]  # strengths per unit c_j
            L = [[Wd[i][j] + sum(self.Dd[i][k] * Sd[k][j] for k in range(K)) for j in range(n + 1)] for i in range(n)]

            def cvec(g):
                return [k_c * ((g[j - 1] if j > 0 else 0.0) - (g[j] if j < n else 0.0)) for j in range(n + 1)]

            def resid(g):
                cc = cvec(g)
                out = []
                for i in range(n):
                    uz = sum(L[i][j] * cc[j] for j in range(n + 1))
                    wt = om * self.rc[i] - self.swirl * B * g[i] / (4 * PI * self.rc[i])
                    w = math.hypot(wt, uz)
                    phi = math.atan2(uz, wt)
                    cl, cd = polars.cl_cd(beta[i] - math.degrees(phi), RHO * w * self.chord[i] / MU, self.fam)
                    out.append(0.5 * w * self.chord[i] * cl - g[i])
                return out

            F = resid(gam)
            for _ in range(60):
                nF = max(abs(v) for v in F)
                if nF < ctol:
                    break
                J = [[0.0] * n for _ in range(n)]
                for jj in range(n):
                    h = 1e-4 * (1.0 + abs(gam[jj]))
                    g2 = gam[:]
                    g2[jj] += h
                    F2 = resid(g2)
                    for ii in range(n):
                        J[ii][jj] = (F2[ii] - F[ii]) / h
                try:
                    dg = [v[0] for v in _solve(J, [[-v] for v in F])]
                except ValueError:
                    break
                step = 1.0
                for _ls in range(12):
                    gt = [gam[i] + step * dg[i] for i in range(n)]
                    Ft = resid(gt)
                    if max(abs(v) for v in Ft) < nF:
                        break
                    step *= 0.5
                gam, F = gt, Ft
            c = cvec(gam)
            uz_d = [sum(L[i][j] * c[j] for j in range(n + 1)) for i in range(n)]
            G = [sum(Sd[k][j] * c[j] for j in range(n + 1)) for k in range(K)]
            Ut = [sum(bd.Bt[k][j] * G[j] for j in range(K)) + sum(Wt[k][j] * c[j] for j in range(n + 1)) for k in range(K)]
            u_in, u_out = Ut[K - 1], -Ut[0]
            wb_new = max(0.5 * (u_in + u_out), 0.5)
            w_new = [max(uz_d[0], 0.5)] + [max(0.5 * (uz_d[j - 1] + uz_d[j]), 0.5) for j in range(1, n)] + [max(uz_d[-1], 0.5)]
            dw = max(max(abs(a - b) for a, b in zip(w_new, w0)), abs(wb_new - w_bar))
            w0 = [0.5 * a + 0.5 * b for a, b in zip(w0, w_new)]
            w_bar = 0.5 * w_bar + 0.5 * wb_new
            if verbose:
                print(f"  outer {it}: dw {dw:.3f} m/s, mean disc uz {sum(uz_d) / n:.2f}, u_in {u_in:.2f} u_out {u_out:.2f}, c_tip {c[n]:.1f}")
            if dw < 0.01 * max(w0):
                converged = True
                break
        # rotor thrust and power
        T = Q = 0.0
        for i in range(n):
            uz = uz_d[i]
            wt = om * self.rc[i] - self.swirl * B * gam[i] / (4 * PI * self.rc[i])
            w = math.hypot(wt, uz)
            phi = math.atan2(uz, wt)
            cl, cd = polars.cl_cd(beta[i] - math.degrees(phi), RHO * w * self.chord[i] / MU, self.fam)
            if self.drag_free:
                cd = 0.0
            q = 0.5 * RHO * w * w * self.chord[i] * self.dr[i] * B
            T += q * (cl * math.cos(phi) - cd * math.sin(phi))
            Q += q * (cl * math.sin(phi) + cd * math.cos(phi)) * self.rc[i]
        P = Q * om
        # duct thrust from surface pressure: p = H - 0.5 rho U^2, H = rho*c_tip on the inner surface downstream of the rotor plane
        head = RHO * c[n]
        T_duct = 0.0
        for k in range(K):
            H = head if (self.is_inner[k] and bd.mid[k][0] > self.zr) else 0.0
            p = H - 0.5 * RHO * Ut[k] ** 2
            T_duct += p * bd.n[k][0] * self.area[k]
        T_mom = RHO * sum(uz_d[i] ** 2 * 2 * PI * self.rc[i] * self.dr[i] for i in range(n))
        return {"rotor_thrust": T, "duct_thrust": T_duct, "thrust": T + T_duct, "power": P, "torque": Q, "converged": converged,
                "uz_disc": uz_d, "gamma": gam, "momentum_check": T_mom, "u_in_te": u_in, "u_out_te": u_out, "c_tip": c[n], "surface_speed": Ut}

    def coefficients(self, res: dict, exit_area: float) -> dict:
        d = 2 * self.R
        nrev = self.omega / (2 * PI)
        T, P = res["thrust"], res["power"]
        ct = T / (RHO * nrev ** 2 * d ** 4)
        cp = P / (RHO * nrev ** 3 * d ** 5)
        fm = (T ** 1.5 / (2 * math.sqrt(RHO * exit_area))) / P if T > 0 and P > 0 else 0.0
        return {"ct": ct, "cp": cp, "fm_exit": fm, "rotor_fraction": res["rotor_thrust"] / T if T > 0 else float("nan")}


def clearance_ok(design: dict, duct: dict) -> bool:
    """Validity flag fixed in advance: tip clearance under 1% of the rotor diameter (the tip-gap flow is not modelled)."""
    return duct.get("clearance", 0.0) / (2 * design["radius"]) < 0.01
