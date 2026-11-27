"""Momentum theory (hover, open rotor). Exact formulas, used by validation case V1."""
from __future__ import annotations

import math

RHO = 1.225


def ideal_power(thrust: float, area: float, rho: float = RHO) -> float:
    """Ideal induced power of an actuator disc in hover: T^1.5 / sqrt(2 rho A)."""
    return thrust ** 1.5 / math.sqrt(2.0 * rho * area)


def ideal_duct_power(thrust: float, exit_area: float, rho: float = RHO) -> float:
    """Ideal duct with exit area = disc area: open ideal / sqrt(2). Analytic identity only; duct is off in the first loops."""
    return ideal_power(thrust, exit_area, rho) / math.sqrt(2.0)


def figure_of_merit(thrust: float, power: float, area: float, rho: float = RHO) -> float:
    return ideal_power(thrust, area, rho) / power
