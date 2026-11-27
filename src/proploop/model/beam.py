"""Analytic rotating-beam formulas (Stage 1 structure model). Uniform flapping cantilever."""
from __future__ import annotations

import math

BETA1L = 1.875104068711961           # first root of 1 + cos(bl)cosh(bl) = 0


def tip_deflection_point_load(P: float, L: float, EI: float) -> float:
    return P * L ** 3 / (3.0 * EI)


def tip_deflection_udl(q: float, L: float, EI: float) -> float:
    return q * L ** 4 / (8.0 * EI)


def first_frequency_hz(EI: float, rhoA: float, L: float) -> float:
    return BETA1L ** 2 * math.sqrt(EI / (rhoA * L ** 4)) / (2 * math.pi)


def rotating_frequency_hz(EI: float, rhoA: float, L: float, omega: float, k: float | None = None) -> float:
    """Southwell: w^2 = w0^2 + K Omega^2. K from a Rayleigh estimate with the static tip-load shape unless given. Flap-only, no hinge offset: K=1 for a rigid root-hinged blade."""
    w0 = 2 * math.pi * first_frequency_hz(EI, rhoA, L)
    if k is None:
        k = rayleigh_southwell_k()
    return math.sqrt(w0 ** 2 + k * omega ** 2) / (2 * math.pi)


def rayleigh_southwell_k(n: int = 2000) -> float:
    """K = integral(N(x) phi'^2 dx) / integral(m phi^2 dx), tension N = m Omega^2 (L^2-x^2)/2, phi = first free-vibration mode shape. Uniform beam, L=1."""
    b = BETA1L
    sig = (math.cosh(b) + math.cos(b)) / (math.sinh(b) + math.sin(b))
    def phi(x): return math.cosh(b * x) - math.cos(b * x) - sig * (math.sinh(b * x) - math.sin(b * x))
    def dphi(x): return b * (math.sinh(b * x) + math.sin(b * x) - sig * (math.cosh(b * x) - math.cos(b * x)))
    num = den = 0.0
    for i in range(n):
        x = (i + 0.5) / n
        num += 0.5 * (1 - x * x) * dphi(x) ** 2
        den += phi(x) ** 2
    return num / den
