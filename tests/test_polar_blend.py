from proploop.model import polar


def test_blend_ends_and_default(monkeypatch):
    assert polar.ks_kd(5e4) == (polar.KS, polar.KD)          # default: version 2, any Re
    monkeypatch.setattr(polar, "SOURCE", "blend")
    assert polar.ks_kd(5e4) == (polar.KS, polar.KD)          # low end: version 2 constants
    assert polar.ks_kd(1e5) == (polar.KS, polar.KD)
    assert polar.ks_kd(1e6) == (polar.KS_HI, polar.KD_HI)    # high end: original constants
    assert polar.ks_kd(5e6) == (polar.KS_HI, polar.KD_HI)
    ks, kd = polar.ks_kd(10 ** 5.5)                           # midpoint in log Re
    assert abs(ks - (polar.KS + polar.KS_HI) / 2) < 1e-12 and abs(kd - (polar.KD + polar.KD_HI) / 2) < 1e-12


def test_default_polar_unchanged():
    assert polar.SOURCE == "param"
    cl, cd = polar.cl_cd(5.0, 2e5)
    assert cl > 0 and cd > 0
