"""Design space (spec/design-variables.md, duct off) and flags. x in [0,1]^13 maps to a design."""
from __future__ import annotations

import math

# name, low, high
VARS = [
    ("rotor_diameter", 0.8, 2.0), ("hub_ratio", 0.10, 0.35), ("n_blades", 2.0, 8.0), ("tip_speed", 40.0, 130.0),
    ("c1", 0.03, 0.25), ("c2", 0.03, 0.25), ("c3", 0.03, 0.25), ("c4", 0.03, 0.25),
    ("t1", -5.0, 50.0), ("t2", -5.0, 50.0), ("t3", -5.0, 50.0), ("t4", -5.0, 50.0),
    ("airfoil", 0.0, 1.0),
]
DIM = len(VARS)
COLLECTIVE = (-5.0, 10.0)
A_SOUND = 340.3
RHO = 1.225
MU = 1.789e-5
BOUND_TOL = 0.02


def decode(x: list[float]) -> dict:
    v = {}
    for xi, (name, lo, hi) in zip(x, VARS):
        xi = min(1.0, max(0.0, xi))
        v[name] = lo + xi * (hi - lo)
    v["n_blades"] = int(round(v["n_blades"]))
    v["family"] = "naca4412" if v["airfoil"] < 0.5 else "naca0012"
    return v


def bound_vars(x: list[float]) -> list[str]:
    out = []
    for xi, (name, lo, hi) in zip(x, VARS):
        if xi <= BOUND_TOL:
            out.append(f"{name}:low")
        elif xi >= 1 - BOUND_TOL:
            out.append(f"{name}:high")
    return out


def to_blade_dict(v: dict, collective: float) -> dict:
    """Blade geometry as a plain dict (also the QPROP adapter input)."""
    R = v["rotor_diameter"] / 2
    h = v["hub_ratio"]
    xs = [h + (1 - h) * k / 3 for k in range(4)]
    return {"radius": R, "n_blades": v["n_blades"], "r_over_R": xs, "chord_over_R": [v["c1"], v["c2"], v["c3"], v["c4"]],
            "twist_deg": [v[f"t{k}"] + collective for k in range(1, 5)], "family": v["family"], "hub_over_R": h}


def solidity(v: dict) -> float:
    mean_c = (v["c1"] + v["c2"] + v["c3"] + v["c4"]) / 4
    return v["n_blades"] * mean_c / math.pi


def outside_validated(v: dict, res: dict) -> list[str]:
    why = []
    if v["n_blades"] != 2:
        why.append("blade count != 2")
    if not (0.10 <= res["tip_mach"] <= 0.65):
        why.append("tip Mach outside 0.10-0.65")
    if v["rotor_diameter"] > 0.49 and not (0.002 <= res["ct"] <= 0.010):
        why.append("large rotor with disc CT outside 0.002-0.010")
    if not (0.04 <= solidity(v) <= 0.20):
        why.append("solidity outside 0.04-0.20")
    if res["re_75"] < 3e4:
        why.append("section Re below 3e4")
    return why
