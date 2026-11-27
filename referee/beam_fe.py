"""Euler-Bernoulli flapwise beam finite elements with centrifugal stiffening (referee structure model).

Cantilever clamped at x = 0 (hub offset `hub` from the rotation axis adds to the tension). Pure Python, small dense matrices.
"""
from __future__ import annotations

import math
from typing import Callable


def _assemble(L: float, n: int, EI: Callable[[float], float], m: Callable[[float], float], omega: float, hub: float):
    N = 2 * (n + 1)
    K = [[0.0] * N for _ in range(N)]
    M = [[0.0] * N for _ in range(N)]
    le = L / n
    for e in range(n):
        xm = (e + 0.5) * le
        ei, mm = EI(xm), m(xm)
        # tension at element mid: integral from xm to L of m * omega^2 * (hub + x) dx
        steps = 40
        tens = 0.0
        for s in range(steps):
            xs = xm + (L - xm) * (s + 0.5) / steps
            tens += m(xs) * omega ** 2 * (hub + xs) * (L - xm) / steps
        a = ei / le ** 3
        ke = [[12, 6 * le, -12, 6 * le], [6 * le, 4 * le ** 2, -6 * le, 2 * le ** 2],
              [-12, -6 * le, 12, -6 * le], [6 * le, 2 * le ** 2, -6 * le, 4 * le ** 2]]
        g = tens / (30 * le)
        kg = [[36, 3 * le, -36, 3 * le], [3 * le, 4 * le ** 2, -3 * le, -le ** 2],
              [-36, -3 * le, 36, -3 * le], [3 * le, -le ** 2, -3 * le, 4 * le ** 2]]
        b = mm * le / 420
        me = [[156, 22 * le, 54, -13 * le], [22 * le, 4 * le ** 2, 13 * le, -3 * le ** 2],
              [54, 13 * le, 156, -22 * le], [-13 * le, -3 * le ** 2, -22 * le, 4 * le ** 2]]
        idx = [2 * e, 2 * e + 1, 2 * e + 2, 2 * e + 3]
        for r in range(4):
            for c in range(4):
                K[idx[r]][idx[c]] += a * ke[r][c] + g * kg[r][c]
                M[idx[r]][idx[c]] += b * me[r][c]
    # clamp: remove dofs 0 and 1
    return [row[2:] for row in K[2:]], [row[2:] for row in M[2:]]


def _cholesky(A):
    n = len(A)
    L = [[0.0] * n for _ in range(n)]
    for i in range(n):
        for j in range(i + 1):
            s = A[i][j] - sum(L[i][k] * L[j][k] for k in range(j))
            L[i][j] = math.sqrt(s) if i == j else s / L[j][j]
    return L


def _jacobi_eigenvalues(A, sweeps: int = 100, tol: float = 1e-26):
    n = len(A)
    A = [row[:] for row in A]
    for _ in range(sweeps):
        off = sum(A[i][j] ** 2 for i in range(n) for j in range(i + 1, n))
        if off < tol * sum(A[i][i] ** 2 for i in range(n)):
            break
        for p in range(n - 1):
            for q in range(p + 1, n):
                if abs(A[p][q]) < 1e-300:
                    continue
                th = (A[q][q] - A[p][p]) / (2 * A[p][q])
                t = math.copysign(1.0, th) / (abs(th) + math.sqrt(th * th + 1))
                c = 1 / math.sqrt(t * t + 1)
                s = t * c
                for k in range(n):
                    akp, akq = A[k][p], A[k][q]
                    A[k][p], A[k][q] = c * akp - s * akq, s * akp + c * akq
                for k in range(n):
                    apk, aqk = A[p][k], A[q][k]
                    A[p][k], A[q][k] = c * apk - s * aqk, s * apk + c * aqk
    return sorted(A[i][i] for i in range(n))


def natural_frequencies_hz(L: float, EI, m, omega: float = 0.0, hub: float = 0.0, n: int = 24, count: int = 3) -> list[float]:
    K, M = _assemble(L, n, EI, m, omega, hub)
    Lc = _cholesky(M)
    N = len(K)
    # C = Lc^-1 K Lc^-T
    Y = [[0.0] * N for _ in range(N)]
    for col in range(N):                       # solve Lc Y = K column-wise
        for i in range(N):
            s = K[i][col] - sum(Lc[i][k] * Y[k][col] for k in range(i))
            Y[i][col] = s / Lc[i][i]
    C = [[0.0] * N for _ in range(N)]
    for row in range(N):                       # solve C Lc^T = Y  -> C = Y Lc^-T
        for i in range(N):
            s = Y[row][i] - sum(C[row][k] * Lc[i][k] for k in range(i))
            C[row][i] = s / Lc[i][i]
    ev = _jacobi_eigenvalues(C)
    return [math.sqrt(max(v, 0.0)) / (2 * math.pi) for v in ev[:count]]


def _solve(A, b):
    n = len(A)
    A = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        piv = max(range(i, n), key=lambda r: abs(A[r][i]))
        A[i], A[piv] = A[piv], A[i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            for c in range(i, n + 1):
                A[r][c] -= f * A[i][c]
    x = [0.0] * n
    for i in range(n - 1, -1, -1):
        x[i] = (A[i][n] - sum(A[i][c] * x[c] for c in range(i + 1, n))) / A[i][i]
    return x


def static_tip_deflection(L: float, EI, load: str, value: float, n: int = 24) -> float:
    """Tip deflection under a tip point load (N) or a uniform load (N/m)."""
    K, _ = _assemble(L, n, EI, lambda x: 1.0, 0.0, 0.0)
    le = L / n
    full = [0.0] * (2 * (n + 1))
    if load == "point":
        full[2 * n] = value
    else:
        for e in range(n):
            full[2 * e] += value * le / 2
            full[2 * e + 1] += value * le ** 2 / 12
            full[2 * e + 2] += value * le / 2
            full[2 * e + 3] += -value * le ** 2 / 12
    u = _solve(K, full[2:])
    return u[len(K) - 2]
