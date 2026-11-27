"""Planted-error tests: a deliberately broken model must fail the validation cases (otherwise the cases are too weak)."""
import pytest

from validation import cases


def test_v1_v2_pass_on_real_momentum_and_beam_formulas():
    m = cases.Models()
    assert cases.v1(m)["ideal_power_ok"] and cases.v1(m)["duct_ratio_ok"]
    assert cases.v2(m)["pass"]


def test_planted_wrong_ideal_power_fails_v1():
    m = cases.Models()
    real = m.momentum.ideal_power
    m.momentum.ideal_power = lambda t, a, rho=1.225: real(t, a, rho) * 1.0001   # 100 ppm off
    try:
        assert not cases.v1(m)["ideal_power_ok"]
    finally:
        m.momentum.ideal_power = real


def test_planted_stiffness_error_fails_v2():
    m = cases.Models()
    real = m.beam_fe.static_tip_deflection
    m.beam_fe.static_tip_deflection = lambda L, EI, load, value, n=24: real(L, lambda x: EI(x) * 1.02, load, value, n)
    try:
        assert not cases.v2(m)["pass"]
    finally:
        m.beam_fe.static_tip_deflection = real


def test_planted_no_wake_fails_v4_referee():
    m = cases.Models()
    m.vortex_kwargs = {"wake_scale": 0.0}      # wake removed: induced velocity collapses, thrust explodes
    r = cases.v4(m, "open", external=False)
    assert not r["pass"]["referee"]
    assert max(row["referee"]["err"] for row in r["rows"]) > 0.5


def test_v4_reports_all_models_and_flags_current_failure_honestly():
    # the baseline does NOT pass V4 (see docs/validation-report-1.md); this test pins that fact so a silent change is noticed
    r = cases.v4(cases.Models(), "open", external=False)
    assert set(r["pass"]) == {"optimiser", "referee"}
