import math

import pytest

from proploop.model import beam, bemt, momentum
from referee import beam_fe, polars, vortex


def test_ideal_power_values():
    assert momentum.ideal_power(1000, math.pi) == pytest.approx(11398.350868612362, rel=1e-9)
    assert momentum.ideal_duct_power(1000, math.pi) == pytest.approx(momentum.ideal_power(1000, math.pi) / math.sqrt(2))


def test_beam_analytic_vs_fe():
    L, EI, m = 1.0, 100.0, 2.0
    assert beam_fe.static_tip_deflection(L, lambda x: EI, "point", 10) == pytest.approx(beam.tip_deflection_point_load(10, L, EI), rel=1e-6)
    assert beam_fe.static_tip_deflection(L, lambda x: EI, "udl", 10) == pytest.approx(beam.tip_deflection_udl(10, L, EI), rel=1e-6)
    f = beam_fe.natural_frequencies_hz(L, lambda x: EI, lambda x: m)[0]
    assert f == pytest.approx(beam.first_frequency_hz(EI, m, L), rel=1e-5)


def test_southwell_rigid_root_hinge_limit():
    # a very soft beam behaves like a root-hinged rigid blade: omega ~ Omega (K = 1)
    f = beam_fe.natural_frequencies_hz(1.0, lambda x: 1e-3, lambda x: 1.0, omega=10.0)[0]
    assert 2 * math.pi * f / 10.0 == pytest.approx(1.0, rel=0.03)


def test_polars_basic():
    cl, cd = polars.cl_cd(4.0, 1e6, "naca4412")
    assert 0.8 < cl < 1.2 and 0.005 < cd < 0.03
    cl_hi, _ = polars.cl_cd(60.0, 1e6, "naca4412")
    assert abs(cl_hi) < 1.2           # post-stall branch stays bounded


def _prop():
    return {"radius": 0.127, "n_blades": 2, "r_over_R": [0.15, 0.5, 0.8, 1.0], "chord_over_R": [0.16, 0.155, 0.133, 0.02], "twist_deg": [32, 21, 14, 9], "family": "naca4412"}


def test_both_models_agree_roughly_and_obey_momentum():
    d = _prop()
    b = bemt.Blade(d["radius"], 2, d["r_over_R"], d["chord_over_R"], d["twist_deg"])
    a = bemt.hover(b, 5000)
    r = vortex.hover(d, 5000)
    assert a["thrust"] > 0 and r["thrust"] > 0 and r["converged"]
    assert a["fm"] <= 1.0 and r["fm"] <= 1.0
    assert abs(a["thrust"] - r["thrust"]) / a["thrust"] < 0.25     # different methods, loose agreement only


def test_thrust_grows_with_rpm():
    d = _prop()
    b = bemt.Blade(d["radius"], 2, d["r_over_R"], d["chord_over_R"], d["twist_deg"])
    assert bemt.hover(b, 6000)["thrust"] > bemt.hover(b, 4000)["thrust"]
    assert vortex.hover(d, 6000)["thrust"] > vortex.hover(d, 4000)["thrust"]
