"""D2/D3 (proposal 09): duct-aware evaluator and the open-vs-ducted comparison, kept apart from the loop's own runner.
Everything here is fixed before the first run (docs/duct-validation-d1d.md and proposal 09):
- same optimiser model version 2, same trim to 1,000 N, same electrical chain, same seed and budget for both searches;
- ducted rotor: duct momentum closure (model/duct_bemt.py), sigma = exit area / rotor annulus area in [1.0, 1.5] is a design variable,
  rotor diameter clipped so that exit diameter plus 0.05 m wall and lip on each side stays inside 2.0 m (R2);
- measured cap: shaft power is never below ideal / 0.81 (figure of merit capped at 0.81, exit-area basis for the duct, rotor-disc basis for
  the open rotor), the best static figure of merit measured on NASA ducted fans at 1.2 and 2.1 m;
- no tip-gap or diffuser-loss factor (unverified), no duct mass, no crosswind: an UNJUDGED RANKING, not feasibility."""
from __future__ import annotations

import math

from proploop.model import bemt, duct, duct_bemt, momentum

from . import evaluate as ev, space

FM_CAP = 0.81
WALL_LIP = 0.05          # m on each side, counted against the 2.0 m envelope
SIGMA = (1.0, 1.5)
DIM = space.DIM + 1      # the 13 open-rotor variables plus sigma


def decode(x: list[float]) -> dict:
    v = space.decode(x[: space.DIM])
    v["sigma"] = SIGMA[0] + min(1.0, max(0.0, x[space.DIM])) * (SIGMA[1] - SIGMA[0])
    d_max = (2.0 - 2 * WALL_LIP) / math.sqrt(v["sigma"])
    v["rotor_diameter"] = min(v["rotor_diameter"], d_max)
    return v


def _trim(thrust_fn, lo, hi, target):
    r_lo, r_hi = thrust_fn(lo), thrust_fn(hi)
    if r_hi["thrust"] < target:
        return hi, r_hi
    if r_lo["thrust"] > target:
        return lo, r_lo
    a, b = lo, hi
    for _ in range(14):
        c = 0.5 * (a + b)
        if thrust_fn(c)["thrust"] < target:
            a = c
        else:
            b = c
    c = 0.5 * (a + b)
    return c, thrust_fn(c)


def evaluate(v: dict, ducted: bool, n_elem: int = 24) -> dict:
    rpm = ev.rpm_of(v)
    lo, hi = space.COLLECTIVE
    sigma = v.get("sigma", 1.0)
    if ducted:
        fn = lambda c: duct_bemt.hover_duct(ev._blade(space.to_blade_dict(v, c)), rpm, sigma, n=n_elem)
    else:
        fn = lambda c: bemt.hover(ev._blade(space.to_blade_dict(v, c)), rpm, n=n_elem)
    c, r = _trim(fn, lo, hi, ev.THRUST_TARGET)
    T, P = r["thrust"], r["power"]
    R = v["rotor_diameter"] / 2
    area = math.pi * R * R * (1 - v["hub_ratio"] ** 2) if ducted else math.pi * R * R
    p_ideal = duct.ideal_duct_power_at(T, area, sigma) if ducted else momentum.ideal_power(T, area)
    capped = P > 0 and p_ideal > 0 and P < p_ideal / FM_CAP
    if capped:
        P = p_ideal / FM_CAP
    tip_mach = v["tip_speed"] / space.A_SOUND
    p_elec = P / (ev.ETA_INV * ev.ETA_MOTOR) if P > 0 else float("inf")
    shortfall = abs(T - ev.THRUST_TARGET) / ev.THRUST_TARGET if abs(T - ev.THRUST_TARGET) > 0.005 * ev.THRUST_TARGET else 0.0
    mach_ex = max(0.0, tip_mach - ev.TIP_MACH_MAX) / ev.TIP_MACH_MAX
    f = p_elec + ev.PENALTY * 100 * (shortfall + mach_ex) if math.isfinite(p_elec) else 1e12
    d_out = duct.outer_diameter(v["rotor_diameter"] * math.sqrt(sigma), 0.0, WALL_LIP) if ducted else v["rotor_diameter"]
    return {"thrust": T, "p_shaft": P, "p_elec": p_elec, "fm_cap_binding": capped, "tip_mach": tip_mach, "f": f, "rpm": rpm, "collective": c,
            "sigma": sigma if ducted else None, "rotor_diameter": v["rotor_diameter"], "outer_diameter": d_out,
            "feasible_thrust_mach": shortfall == 0.0 and mach_ex == 0.0, "under_12kw": p_elec <= ev.P_ELEC_MAX}
