"""Duct and blade geometry for the validation cases (proposal 11, E1/E2). Fixed before any validation run; see docs/duct-referee-geometry.md."""
from __future__ import annotations

import math

IN = 0.0254

# NASA TN D-3122 Table II: shroud radii, percent of shroud chord (33.00 in), at chordwise percent
_X4 = [0, .5, .75, 1.25, 2.5, 5, 7.5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65, 70, 75, 80, 85, 90, 95, 100]
_RO4 = [81.5, 83.4, 83.8, 84.4, 85.4, 86.4, 87.1, 87.6, 88.2, 88.6, 88.6, 88.6, 88.6, 88.6, 88.6, 88.6, 88.6, 88.6, 88.0, 87.4, 86.8, 85.9, 85.2, 84.3, 83.3, 82.2]
_RI4 = [81.5, 79.6, 79.0, 78.4, 77.2, 75.8, 74.9, 74.2, 73.3, 72.9, 72.7, 72.7, 72.7, 72.7, 72.7, 72.7, 73.2, 74.1, 75.1, 76.1, 77.1, 78.1, 79.1, 80.1, 81.1, 82.0]
# centerbody, percent of its length (71.5 in): radius percent of that length; shroud LE at 25.875 %, TE at 72.05 %
_CB_X = [25, 25.875, 30, 40, 50, 60, 70, 72.05]
_CB_R = [11.01, 11.06, 11.19, 11.19, 11.19, 11.19, 10.49, 10.14]


def _closed(x_out, r_out, x_in, r_in, chord, r_te):
    """Closed contour: trailing edge, outer surface to the nose, inner surface back (counter-clockwise in (z, r))."""
    nodes = [(chord, r_te)]
    nodes += [(x * chord, r) for x, r in zip(reversed(x_out[1:-1]), reversed(r_out[1:-1]))]
    nodes += [(x_in[0] * chord, r_in[0])]
    nodes += [(x * chord, r) for x, r in zip(x_in[1:-1], r_in[1:-1])]
    inner = [(x * chord, r) for x, r in zip(x_in, r_in)] + [(chord, r_te)]
    return nodes, inner


def nasa_4ft() -> dict:
    """NASA TN D-3122 4-ft duct, thick section from Table II (outside and inside radii), fan at 29.3% chord, tip clearance 0.030 in. Metres."""
    c = 33.0 * IN
    xs = [x / 100 for x in _X4]
    r_out = [r / 100 * c for r in _RO4]
    r_in = [r / 100 * c for r in _RI4]
    r_te = 0.5 * (r_out[-1] + r_in[-1])
    nodes, inner = _closed(xs, r_out, xs, r_in, c, r_te)
    cb_len = 71.5 * IN
    z_le = 0.25875 * cb_len
    return {"nodes": nodes, "inner": inner, "z_te": c, "r_te": r_te, "z_rotor": 0.293 * c,
            "hub_z": [(x / 100 * cb_len - z_le) for x in _CB_X], "hub_r": [r / 100 * cb_len for r in _CB_R],
            "clearance": 0.030 * IN, "chord": c, "exit_area_net": 14.9 * 0.3048 ** 2}


def nasa_7ft_scaled() -> dict:
    """APPROXIMATION (held-out check): the 4-ft shroud shape rescaled to the 7-ft duct of TN D-4142 Table I: chord 49 in, inside radius at the
    propeller 42.375 in, exit inside radius 46.65 in, propeller at 28.6% of chord, tip clearance 0.4 in, hub radius 7.8 in held constant.
    Radii are mapped linearly in (r - r_prop4) so that the inside radius matches at the propeller and at the exit; thickness is kept in chords."""
    base = nasa_4ft()
    c4, c7 = base["chord"], 49.0 * IN
    xs = [x / 100 for x in _X4]
    r_prop4 = _RI4[10] / 100 * c4
    k = (46.65 * IN - 42.375 * IN) / (_RI4[-1] / 100 * c4 - r_prop4)

    def conv(r_pct):
        return 42.375 * IN + k * (r_pct / 100 * c4 - r_prop4) * (c7 / c4) / (c7 / c4)

    r_out = [conv(r) for r in _RO4]
    r_in = [conv(r) for r in _RI4]
    r_te = 0.5 * (r_out[-1] + r_in[-1])
    nodes, inner = _closed(xs, r_out, xs, r_in, c7, r_te)
    return {"nodes": nodes, "inner": inner, "z_te": c7, "r_te": r_te, "z_rotor": 0.286 * c7, "hub_z": [0.0, c7],
            "hub_r": [7.8 * IN, 7.8 * IN], "clearance": 0.4 * IN, "chord": c7, "exit_area_net": 44.08 * 0.3048 ** 2}


def _naca_thickness(x: float, t: float) -> float:
    """Half thickness (fraction of chord) of a NACA 4-digit symmetric section with closed trailing edge."""
    return 5 * t * (0.2969 * x ** 0.5 - 0.1260 * x - 0.3516 * x ** 2 + 0.2843 * x ** 3 - 0.1036 * x ** 4)


def annular_wing(inner_radius, length, rotor_frac=0.3, thickness=0.10, sigma=1.0, hub=0.0, npan=24, clearance=0.0) -> dict:
    """Test duct: NACA-thickness annular section whose inside surface is a cylinder (sigma = 1) or a straight diffuser from the rotor
    station to the exit with exit/rotor area ratio sigma. The section grows outward from the inside surface (inside contour is the flow wall)."""
    zr = rotor_frac * length
    r_exit = inner_radius * sigma ** 0.5
    xs = [0.5 * (1 - math.cos(math.pi * k / npan)) for k in range(npan + 1)]

    def r_wall(x):
        z = x * length
        return inner_radius if z <= zr else inner_radius + (r_exit - inner_radius) * (z - zr) / (length - zr)

    r_in = [r_wall(x) for x in xs]
    r_out = [r_wall(x) + 2 * _naca_thickness(x, thickness) * length for x in xs]
    r_te = 0.5 * (r_in[-1] + r_out[-1])
    nodes, inner = _closed(xs, r_out, xs, r_in, length, r_te)
    hr = max(hub, 1e-3)
    return {"nodes": nodes, "inner": inner, "z_te": length, "r_te": r_te, "z_rotor": zr, "hub_z": [0.0, length], "hub_r": [hr, hr],
            "clearance": clearance, "chord": length}


R_OVER = [0.333, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
CHORD_IN = [3.76, 3.74, 3.67, 3.46, 3.19, 2.82, 2.49, 2.21]
BETA_FIG = [43.0, 37.6, 31.0, 25.0, 20.0, 15.9, 12.8, 10.0]


def nasa_4ft_blade(tip_angle: float) -> dict:
    """Same blade as scripts/run_duct_d1c.py: 8 blades, 24 in radius, chord and twist from Fig. 3, tip angle set to `tip_angle`."""
    R_in = 24.0
    return {"radius": R_in * IN, "n_blades": 8, "r_over_R": R_OVER, "chord_over_R": [c / R_in for c in CHORD_IN],
            "twist_deg": [b - BETA_FIG[-1] + tip_angle for b in BETA_FIG], "family": "naca4412", "hub_over_R": 0.333}
