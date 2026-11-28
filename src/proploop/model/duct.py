"""Duct momentum model, hover (proposals/07 step D1). NOT used by the loop yet; duct stays off until Martin approves D2.

Ideal (exact) part, one-dimensional momentum theory for a rotor in a duct with a diffuser:
  sigma = A_exit / A_rotor            (diffuser expansion ratio, hub blockage already removed from A_rotor)
  T_rotor / T_total = 1 / (2 sigma)   (the duct carries the rest)
  P_ideal(duct) / P_ideal(open, same disc area, same total thrust) = 1 / sqrt(2 sigma)
  T(duct) / T(open) at the same ideal induced power = (2 sigma)^(1/3)
These match the published momentum table in Pereira (2008) Table 2.2.

Non-ideal part (UNVERIFIED, deliberately simple, no fitted constants): the factors below only say which way and roughly how
strongly the published trends move; they are NOT validated at 2 m and must not be used for any claim of feasibility.
"""
from __future__ import annotations

import math

from .momentum import ideal_power


def expansion_ratio(d_rotor: float, d_exit: float, hub_ratio: float = 0.0) -> float:
    """sigma_d: exit area over rotor annulus area (hub blockage removed), as in Pereira's corrected expansion ratio."""
    a_rotor = math.pi / 4 * d_rotor ** 2 * (1.0 - hub_ratio ** 2)
    a_exit = math.pi / 4 * d_exit ** 2
    return a_exit / a_rotor


def thrust_fraction_rotor(sigma: float) -> float:
    return 1.0 / (2.0 * sigma)


def power_ratio_same_thrust(sigma: float) -> float:
    return 1.0 / math.sqrt(2.0 * sigma)


def thrust_ratio_same_power(sigma: float) -> float:
    return (2.0 * sigma) ** (1.0 / 3.0)


def ideal_duct_power_at(thrust: float, rotor_area: float, sigma: float, rho: float = 1.225) -> float:
    """Ideal induced power of a ducted rotor with total thrust `thrust` and rotor annulus area `rotor_area`."""
    return ideal_power(thrust, rotor_area, rho) * power_ratio_same_thrust(sigma)


def outer_diameter(d_exit: float, wall: float = 0.0, lip: float = 0.0) -> float:
    """Outside diameter counted against R2: exit (or inlet lip) outer edge, whichever is larger, plus wall thickness."""
    return d_exit + 2.0 * (wall + lip)


# ---- non-ideal trends, UNVERIFIED ----
def diffuser_loss_factor(half_angle_deg: float) -> float:
    """Power multiplier (>=1) for a diffuser that is steeper than the best angle found in Pereira (about 10 deg included
    angle, i.e. 5 deg half angle). Zero extra loss up to 5 deg half angle, then a smooth rise. Trend only: separation
    onset depends on the lip, Reynolds number and tip gap, none of which this captures."""
    over = max(0.0, half_angle_deg - 5.0)
    return 1.0 + 0.02 * over ** 2


def tip_gap_loss_factor(gap_over_diameter_percent: float) -> float:
    """Power multiplier (>=1) for blade tip clearance. Pereira Table 3.2: shroud benefit falls with every extra 1% of
    diameter in clearance (about -0.25 to -0.9 in thrust ratio at the same power). Here: +8% power per 1% of diameter."""
    return 1.0 + 0.08 * max(0.0, gap_over_diameter_percent)


def shaft_power_estimate(p_open_same_thrust: float, sigma: float, half_angle_deg: float, gap_percent: float) -> float:
    """Ducted shaft power at the same total thrust, from the open rotor's shaft power at that thrust and disc.
    Assumes the rotor's non-ideal losses carry over unchanged (they do NOT fully; see Pereira abstract: shrouds also
    reduce non-ideal rotor loss at low Re). Trend model for D1 only."""
    return p_open_same_thrust * power_ratio_same_thrust(sigma) * diffuser_loss_factor(half_angle_deg) * tip_gap_loss_factor(gap_percent)
