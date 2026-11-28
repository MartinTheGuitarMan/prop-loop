import math

from proploop.model import duct, momentum

# Pereira (2008) Table 2.2, momentum theory predictions: corrected sigma, Trotor/Ttotal, TSR/TOR, Pi,SR/Pi,OR
PEREIRA = [
    (1.033, 0.48, 1.27, 0.70),
    (1.150, 0.43, 1.32, 0.66),
    (1.224, 0.41, 1.35, 0.64),
    (1.311, 0.38, 1.38, 0.62),
    (1.628, 0.31, 1.48, 0.55),
]


def test_pereira_table_2_2_reproduced():
    for sigma, tr, tsr, pr in PEREIRA:
        assert abs(duct.thrust_fraction_rotor(sigma) - tr) <= 0.005 + 1e-9
        assert abs(duct.thrust_ratio_same_power(sigma) - tsr) <= 0.011
        assert abs(duct.power_ratio_same_thrust(sigma) - pr) <= 0.011


def test_duct_identity_sigma_one():
    p_open = momentum.ideal_power(1000.0, 3.0)
    assert abs(duct.ideal_duct_power_at(1000.0, 3.0, 1.0) - p_open / math.sqrt(2)) < 1e-6
    assert abs(duct.ideal_duct_power_at(1000.0, 3.0, 1.0) - momentum.ideal_duct_power(1000.0, 3.0)) < 1e-6


def test_expansion_ratio_hub_blockage_raises_sigma():
    assert duct.expansion_ratio(1.0, 1.0, 0.0) == 1.0
    assert duct.expansion_ratio(1.0, 1.0, 0.2) > 1.0


def test_losses_only_make_things_worse():
    assert duct.diffuser_loss_factor(3.0) == 1.0 and duct.diffuser_loss_factor(10.0) > 1.0
    assert duct.tip_gap_loss_factor(0.0) == 1.0 and duct.tip_gap_loss_factor(1.0) > 1.0
    assert duct.shaft_power_estimate(10000.0, 1.2, 5.0, 0.0) < 10000.0 < duct.shaft_power_estimate(10000.0, 1.0, 12.0, 3.0) * 2


def test_outer_diameter_counts_wall_and_lip():
    assert abs(duct.outer_diameter(1.8, 0.004, 0.08) - (1.8 + 2 * 0.084)) < 1e-12
