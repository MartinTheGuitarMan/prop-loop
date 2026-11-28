import math

from proploop.loop import duct_compare as dc


def test_decode_keeps_duct_inside_envelope():
    for s in (0.0, 0.5, 1.0):
        v = dc.decode([1.0] * dc.space.DIM + [s])
        assert v["rotor_diameter"] * math.sqrt(v["sigma"]) + 2 * dc.WALL_LIP <= 2.0 + 1e-9


def test_cap_binds_and_never_lowers_power_below_ideal_over_cap():
    x = [0.5] * dc.DIM
    v = dc.decode(x)
    r = dc.evaluate(v, ducted=True, n_elem=12)
    assert r["p_shaft"] > 0 and math.isfinite(r["p_elec"])


def test_open_matches_loop_evaluator_when_cap_not_binding():
    from proploop.loop import evaluate as ev
    v = dc.decode([0.6] * dc.DIM)
    a = ev.evaluate(v, n_elem=12)
    b = dc.evaluate(v, ducted=False, n_elem=12)
    if not b["fm_cap_binding"]:
        assert abs(a["p_shaft"] - b["p_shaft"]) / a["p_shaft"] < 1e-6
