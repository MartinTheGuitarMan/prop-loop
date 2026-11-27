"""Evaluate one design with the calibrated optimiser model: trim collective for 1,000 N, shaft power, electrical power, flags."""
from __future__ import annotations

import math

from proploop.model import bemt

from . import space

THRUST_TARGET = 1000.0
ETA_INV = 0.97
ETA_MOTOR = 0.95          # PLACEHOLDER until the datasheet motor model exists (proposals/05)
TIP_MACH_MAX = 0.35
P_ELEC_MAX = 12000.0
PENALTY = 20000.0


def _blade(bd: dict) -> bemt.Blade:
    return bemt.Blade(bd["radius"], bd["n_blades"], bd["r_over_R"], bd["chord_over_R"], bd["twist_deg"], bd["family"], bd["hub_over_R"])


def rpm_of(v: dict) -> float:
    return v["tip_speed"] / (v["rotor_diameter"] / 2) * 60 / (2 * math.pi)


def evaluate(v: dict, n_elem: int = 24) -> dict:
    rpm = rpm_of(v)
    lo, hi = space.COLLECTIVE
    def thrust(c): return bemt.hover(_blade(space.to_blade_dict(v, c)), rpm, n=n_elem)
    r_lo, r_hi = thrust(lo), thrust(hi)
    if r_hi["thrust"] < THRUST_TARGET:
        c, r = hi, r_hi
    elif r_lo["thrust"] > THRUST_TARGET:
        c, r = lo, r_lo
    else:
        a, b = lo, hi
        r = r_hi
        for _ in range(14):
            c = 0.5 * (a + b)
            r = thrust(c)
            if r["thrust"] < THRUST_TARGET:
                a = c
            else:
                b = c
        c = 0.5 * (a + b)
        r = thrust(c)
    T, Psh = r["thrust"], r["power"]
    p_elec = Psh / (ETA_INV * ETA_MOTOR) if Psh > 0 else float("inf")
    shortfall = abs(T - THRUST_TARGET) / THRUST_TARGET if abs(T - THRUST_TARGET) > 0.005 * THRUST_TARGET else 0.0
    mach_ex = max(0.0, r["tip_mach"] - TIP_MACH_MAX) / TIP_MACH_MAX
    f = p_elec + PENALTY * 100 * shortfall + PENALTY * 100 * mach_ex if math.isfinite(p_elec) else 1e12
    R = v["rotor_diameter"] / 2
    mid_chord = (v["c1"] + v["c2"] + v["c3"] + v["c4"]) / 4 * R
    res = {"thrust": T, "p_shaft": Psh, "p_elec": p_elec, "fm": r["fm"], "tip_mach": r["tip_mach"], "ct": r["ct"], "rpm": rpm,
           "collective": c, "f": f, "re_75": space.RHO * 0.75 * v["tip_speed"] * mid_chord / space.MU, "solidity": space.solidity(v)}
    res["req"] = {"R1": T >= 0.995 * THRUST_TARGET, "R2": v["rotor_diameter"] <= 2.0, "R3": p_elec <= P_ELEC_MAX, "R9": r["tip_mach"] <= TIP_MACH_MAX}
    res["aero_feasible"] = all(res["req"].values())
    res["collective_on_bound"] = c <= space.COLLECTIVE[0] + 0.05 or c >= space.COLLECTIVE[1] - 0.05
    return res
