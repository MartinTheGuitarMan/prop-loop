"""Validation cases (spec/validation-cases.json). Locked with the referee. Each case function takes model 'adapters'
so planted-error tests can swap in broken models."""
from __future__ import annotations

import json
import math
import random
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = json.loads((ROOT / "spec" / "validation-cases.json").read_text())
RHO = 1.225


def _rel(a, b):
    return abs(a - b) / abs(b)


# ---- adapters -------------------------------------------------------------------------------------------------------
class Models:
    """Bundle of model entry points. Default = the real ones."""

    def __init__(self):
        from proploop.model import beam as obeam, bemt, momentum
        from referee import beam_fe, vortex
        self.momentum, self.beam, self.beam_fe = momentum, obeam, beam_fe
        self._bemt, self._vortex = bemt, vortex
        self.bemt_kwargs: dict = {}
        self.vortex_kwargs: dict = {}

    def optimiser_hover(self, d: dict, rpm: float) -> dict:
        b = self._bemt.Blade(d["radius"], d["n_blades"], d["r_over_R"], d["chord_over_R"], d["twist_deg"], d.get("family", "naca4412"), d.get("hub_over_R"))
        return self._bemt.hover(b, rpm, **self.bemt_kwargs)

    def referee_hover(self, d: dict, rpm: float) -> dict:
        return self._vortex.hover(d, rpm, **self.vortex_kwargs)


# ---- V1 -------------------------------------------------------------------------------------------------------------
def v1(m: Models) -> dict:
    s = SPEC["V1_momentum"]
    tol = s["tolerance"]
    p = m.momentum.ideal_power(1000.0, math.pi)
    a = _rel(p, s["ideal_power_T1000_D2_W"]) <= tol
    ratio = m.momentum.ideal_duct_power(1000.0, math.pi) / p
    b = abs(ratio - 1 / math.sqrt(2)) <= tol
    rng = random.Random(s["seed"])
    worst = {"optimiser": 0.0, "referee": 0.0}
    for _ in range(s["random_designs"]):
        D = rng.uniform(0.5, 2.0)
        n = rng.choice([2, 3, 4])
        cr = [rng.uniform(0.05, 0.2) for _ in range(4)]
        tw = [rng.uniform(5, 40) for _ in range(4)]
        xs = [0.15, 0.45, 0.75, 1.0]
        d = {"radius": D / 2, "n_blades": n, "r_over_R": xs, "chord_over_R": cr, "twist_deg": tw, "family": "naca4412"}
        rpm = rng.uniform(0.3, 1.0) * 119.0 / (D / 2) * 60 / (2 * math.pi)
        for who, f in (("optimiser", m.optimiser_hover), ("referee", m.referee_hover)):
            r = f(d, rpm)
            if r["thrust"] > 0 and r["power"] > 0:
                worst[who] = max(worst[who], r["fm"])
    c = all(v <= s["fm_max"] for v in worst.values())
    return {"id": "V1", "pass": a and b and c, "ideal_power_ok": a, "duct_ratio_ok": b, "fm_max_seen": worst, "fm_ok": c}


# ---- V2 -------------------------------------------------------------------------------------------------------------
def v2(m: Models) -> dict:
    tol = SPEC["V2_cantilever"]["tolerance_rel"]
    L, EI, rhoA = 1.0, 100.0, 2.0
    out = {"id": "V2"}
    # referee FE vs analytic
    exact = {
        "point": m.beam.tip_deflection_point_load(10.0, L, EI),
        "udl": m.beam.tip_deflection_udl(10.0, L, EI),
        "f1": m.beam.first_frequency_hz(EI, rhoA, L),
    }
    fe = {
        "point": m.beam_fe.static_tip_deflection(L, lambda x: EI, "point", 10.0),
        "udl": m.beam_fe.static_tip_deflection(L, lambda x: EI, "udl", 10.0),
        "f1": m.beam_fe.natural_frequencies_hz(L, lambda x: EI, lambda x: rhoA)[0],
    }
    errs = {k: _rel(fe[k], exact[k]) for k in exact}
    # Southwell K, referee FE at Omega = 0.1 w0 vs reference; optimiser Rayleigh K vs reference
    w0 = 2 * math.pi * fe["f1"]
    om = SPEC["V2_cantilever"]["southwell_omega_ratio"] * w0
    f_rot = m.beam_fe.natural_frequencies_hz(L, lambda x: EI, lambda x: rhoA, omega=om)[0]
    k_fe = ((2 * math.pi * f_rot) ** 2 - w0 ** 2) / om ** 2
    k_opt = m.beam.rayleigh_southwell_k()
    kref = SPEC["V2_cantilever"]["southwell_K_ref"]
    errs["southwell_referee_fe"] = _rel(k_fe, kref)
    errs["southwell_optimiser"] = _rel(k_opt, kref)
    # optimiser analytic vs exact reference numbers (closed forms): f1 coefficient and deflection formulas are exact by construction
    f_opt_rot = m.beam.rotating_frequency_hz(EI, rhoA, L, om)
    errs["rotating_f1_optimiser_vs_fe"] = _rel(f_opt_rot, f_rot)
    return {**out, "pass": all(v <= tol for v in errs.values()), "errors": errs, "K_fe": k_fe, "K_opt": k_opt}


# ---- V3 -------------------------------------------------------------------------------------------------------------
def _uiuc_point(m: Models, p: dict, pt: dict) -> dict:
    D = p["diameter_in"] * 0.0254
    d = {"radius": D / 2, "n_blades": 2, "r_over_R": p["r_over_R"], "chord_over_R": p["chord_over_R"], "twist_deg": p["beta_deg"], "family": "naca4412"}
    n = pt["rpm"] / 60.0
    res = {}
    for who, f in (("optimiser", m.optimiser_hover), ("referee", m.referee_hover)):
        r = f(d, pt["rpm"])
        ct = r["thrust"] / (RHO * n ** 2 * D ** 4)
        cp = r["power"] / (RHO * n ** 3 * D ** 5)
        res[who] = {"ct": ct, "cp": cp, "ct_err": _rel(ct, pt["ct"]), "cp_err": _rel(cp, pt["cp"]), "ct_s": (ct - pt["ct"]) / pt["ct"], "cp_s": (cp - pt["cp"]) / pt["cp"]}
    return res


def v3(m: Models, group: str) -> dict:
    """group: 'scored' (open) or 'heldout'. Held-out must be called through run.py's read-once guard."""
    data = json.loads((ROOT / "referee" / "data" / "uiuc_static.json").read_text())["props"]
    sel = {k: p for k, p in data.items() if p.get(group)} if group in ("scored", "heldout") else {k: p for k, p in data.items() if not p["scored"] and not p["heldout"]}
    per = {}
    for k, p in sel.items():
        pts = [_uiuc_point(m, p, pt) for pt in p["static_points"]]
        per[k] = {w: {"ct_err": statistics.fmean(x[w]["ct_err"] for x in pts), "cp_err": statistics.fmean(x[w]["cp_err"] for x in pts),
                         "ct_s": statistics.fmean(x[w]["ct_s"] for x in pts), "cp_s": statistics.fmean(x[w]["cp_s"] for x in pts)} for w in ("optimiser", "referee")}
    tol = SPEC["V3_uiuc_static"]["tolerance_rel"]
    summary = {}
    for w in ("optimiser", "referee"):
        ce = sorted(v[w]["ct_err"] for v in per.values())
        pe = sorted(v[w]["cp_err"] for v in per.values())
        def p90(a): return a[min(len(a) - 1, int(0.9 * len(a)))]
        summary[w] = {"n_props": len(ce), "ct_median": statistics.median(ce), "cp_median": statistics.median(pe), "ct_p90": p90(ce), "cp_p90": p90(pe),
                      "ct_bias_signed_median": statistics.median(v[w]["ct_s"] for v in per.values()), "cp_bias_signed_median": statistics.median(v[w]["cp_s"] for v in per.values()),
                      "pass": statistics.median(ce) <= tol and statistics.median(pe) <= tol}
    return {"id": f"V3-{group}", "summary": summary, "pass": {w: summary[w]["pass"] for w in summary}, "per_prop": per}


# ---- V4 -------------------------------------------------------------------------------------------------------------
def v4(m: Models, group: str, root_cutout: float | None = None, external: bool = True) -> dict:
    s = SPEC["V4_caradonna_tung"]
    g = s["geometry"]
    R = g["R_m"]
    cut = g["root_cutout_over_R"] if root_cutout is None else root_cutout
    xs = [cut + (1 - cut) * i / 11 for i in range(12)]
    rows = []
    for pt in s[group]:
        d = {"radius": R, "n_blades": 2, "r_over_R": xs, "chord_over_R": [1 / 6] * 12, "twist_deg": [float(pt["collective_deg"])] * 12,
             "family": "naca0012", "hub_over_R": cut}
        A = math.pi * R * R
        out = {"collective": pt["collective_deg"], "rpm": pt["rpm"], "ct_meas": pt["ct"]}
        for who, f in (("optimiser", m.optimiser_hover), ("referee", m.referee_hover)):
            r = f(d, pt["rpm"])
            om = pt["rpm"] * 2 * math.pi / 60
            ct = r["thrust"] / (RHO * A * (om * R) ** 2)
            out[who] = {"ct": ct, "err": _rel(ct, pt["ct"])}
        if external:
            from referee.external import qprop
            q = qprop.run_static(d, pt["rpm"], re=1.5e6)
            om = pt["rpm"] * 2 * math.pi / 60
            ctq = q["thrust"] / (RHO * A * (om * R) ** 2)
            out["qprop_external"] = {"ct": ctq, "err": _rel(ctq, pt["ct"]), "err_vs_referee": _rel(ctq, out["referee"]["ct"]), "err_vs_optimiser": _rel(ctq, out["optimiser"]["ct"])}
        rows.append(out)
    tol = s["tolerance_rel"]
    return {"id": f"V4-{group}", "rows": rows, "pass": {w: all(r[w]["err"] <= tol for r in rows) for w in ("optimiser", "referee")}}
