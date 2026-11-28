"""Unit tests for the staged duct referee (proposal 11, E1). Coarse settings so they run in seconds.

What passes: the building blocks (ring induction, thick-body vortex-ring panel method against the exact sphere, D'Alembert residual that
shrinks with refinement, geometry and flag). What does not pass: the cylindrical-duct momentum identity (xfail, see docs/duct-e1-result.md).
"""
import math
import sys
from pathlib import Path

import pytest

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
sys.path.insert(0, str(root / "src"))
from staging.referee_duct import duct_vortex as dv  # noqa: E402
from staging.referee_duct import geometry as geo  # noqa: E402


def test_ring_on_axis_matches_closed_form():
    a, zeta = 0.5, 0.3
    ur, uz = dv.ring_velocity(a, 0.0, 1e-4, zeta, 0.0)
    assert uz == pytest.approx(a * a / (2 * (a * a + zeta * zeta) ** 1.5), rel=1e-4)
    assert abs(ur) < 1e-3


def test_ring_flow_direction():
    # inside the ring the flow is +z, outside it is -z, and just downstream of the ring radius it spreads outward
    assert dv.ring_velocity(0.5, 0.0, 0.2, 0.0)[1] > 0
    assert dv.ring_velocity(0.5, 0.0, 0.8, 0.0)[1] < 0
    assert dv.ring_velocity(0.5, 0.0, 0.5, 0.2)[0] > 0


def test_ellip_known_values():
    K, E = dv._ellip(0.5)
    assert K == pytest.approx(1.854074677, rel=1e-8)
    assert E == pytest.approx(1.350643881, rel=1e-8)


def test_panel_method_reproduces_the_sphere():
    """Surface speed of a sphere in a uniform stream is 1.5 U sin(theta); the vortex-ring panels must reproduce it (error halves per doubling)."""
    e20 = dv.sphere_check(panels=20)["max_rel_err"]
    e40 = dv.sphere_check(panels=40)["max_rel_err"]
    assert e40 < 0.01
    assert e40 < 0.7 * e20


def test_dalembert_residual_shrinks_with_refinement():
    """A closed duct section alone in an axial stream has ~zero axial force; the panel solution's residual must be small and fall with refinement."""
    R = 0.6
    res = []
    for npan in (32, 64, 128):
        d = geo.annular_wing(R, 4 * R, rotor_frac=0.3, thickness=0.08, hub=0.0, npan=npan)
        res.append(abs(dv.body_in_stream(d["nodes"])["axial_force_over_qA"]))
    assert res[2] < res[1] < res[0]
    assert res[2] < 0.06


def test_swirl_sign_gives_pressure_jump_c_minus_half_vtheta_squared():
    """Glauert: static pressure jump across the disc = rho (c - v_theta^2 / 2); blade thrust per area must follow it (relative tangential
    speed is Omega r minus the induced swirl)."""
    b = geo.nasa_4ft_blade(10.0)
    R = b["radius"]
    duct = geo.annular_wing(R * 1.0005, 3.0 * 2 * R, rotor_frac=0.25, thickness=0.1, hub=0.15 * R, npan=32)
    b["hub_over_R"] = 0.15
    b["r_over_R"] = [0.15] + b["r_over_R"][1:]
    rd = dv.DuctRotor(b, duct, rpm=152 / R * 60 / (2 * math.pi), n=8, rings_per_rev=16, growth=1.25)
    res = rd.solve(outer=16)
    assert res["converged"]
    k_c = rd.B * rd.omega / (2 * math.pi)
    expect = 0.0
    for i in range(rd.n):
        g = res["gamma"][i]
        v = rd.B * g / (2 * math.pi * rd.rc[i])
        expect += dv.RHO * (k_c * g - 0.5 * v * v) * 2 * math.pi * rd.rc[i] * rd.dr[i]
    assert res["rotor_thrust"] == pytest.approx(expect, rel=0.08)  # cd and the cosine of the inflow angle separate them slightly


def test_clearance_flag():
    b = geo.nasa_4ft_blade(10.0)
    R = b["radius"]
    assert dv.clearance_ok(b, geo.nasa_4ft())
    assert not dv.clearance_ok(b, {**geo.annular_wing(R, 1.0), "clearance": 0.03 * 2 * R})


def test_nasa_4ft_geometry_matches_the_report():
    d = geo.nasa_4ft()
    assert d["z_te"] == pytest.approx(33.0 * 0.0254)
    assert d["inner"][0][1] == pytest.approx(0.815 * 33.0 * 0.0254)  # nose at 81.5% chord
    r_fan = dv._interp([p[0] for p in d["inner"]], [p[1] for p in d["inner"]], d["z_rotor"])
    assert r_fan == pytest.approx(24.0 * 0.0254, rel=0.003)  # 24 in fan radius, 72.7% of chord
    # net exit area from Table II shroud and centerbody radii vs the report's 14.9 ft2
    hub_exit = dv._interp(d["hub_z"], d["hub_r"], d["z_te"])
    a_exit = math.pi * (d["r_te"] ** 2 - hub_exit ** 2)
    assert a_exit == pytest.approx(14.9 * 0.3048 ** 2, rel=0.03)


@pytest.mark.xfail(reason="E1 not passed: the model gives T_total/T_rotor about 1.4 to 1.5 and thrust 5 to 10% under the jet momentum, not 2.0 and 1.0 "
                          "(docs/duct-e1-result.md)", strict=False)
def test_cylindrical_duct_momentum_identity():
    """Pre-registered E1 test: long cylindrical duct, lightly loaded, no hub: T_total = 2 T_rotor and T_total = momentum flux, each within 5%."""
    b = geo.nasa_4ft_blade(8.0)
    b["hub_over_R"] = 0.15
    b["r_over_R"] = [0.15] + b["r_over_R"][1:]
    R = b["radius"]
    duct = geo.annular_wing(R * 1.0005, 3.0 * 2 * R, rotor_frac=0.25, thickness=0.1, hub=0.15 * R, npan=96)
    rd = dv.DuctRotor(b, duct, rpm=152 / R * 60 / (2 * math.pi), n=12, rings_per_rev=48, growth=1.08)
    res = rd.solve(outer=16)
    assert res["converged"]
    assert res["thrust"] / res["rotor_thrust"] == pytest.approx(2.0, rel=0.05)
    assert res["thrust"] == pytest.approx(res["momentum_check"], rel=0.05)
