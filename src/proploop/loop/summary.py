"""Answers to the four pre-registered questions (proposals/05) from the SQLite log, plus the daily report."""
from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

from proploop import report


def _binding(res: dict) -> str | None:
    viol = {}
    if res["thrust"] < 995:
        viol["R1"] = (995 - res["thrust"]) / 1000
    if math.isfinite(res["p_elec"]) and res["p_elec"] > 12000:
        viol["R3"] = (res["p_elec"] - 12000) / 12000
    if res["tip_mach"] > 0.35:
        viol["R9"] = (res["tip_mach"] - 0.35) / 0.35
    return max(viol, key=viol.get) if viol else None


def collect(con, run_ids: list[int] | None = None) -> list[dict]:
    rows = con.execute("SELECT d.id, d.params_json, d.on_bound, d.outside_validated_range, e.results_json FROM designs d "
                       "JOIN evaluations e ON e.design_id=d.id AND e.evaluator='optimiser'").fetchall()
    out = []
    for r in rows:
        res = json.loads(r["results_json"])
        out.append({"id": r["id"], "params": json.loads(r["params_json"]), "res": res, "on_bound": r["on_bound"], "outside": r["outside_validated_range"]})
    return out


def answers(con) -> dict:
    ds = [d for d in collect(con) if math.isfinite(d["res"]["f"])]
    ds.sort(key=lambda d: d["res"]["f"])
    n = len(ds)
    top = ds[: max(1, n // 20)]
    fails = {k: sum(1 for d in ds if not d["res"]["req"][k]) for k in ("R1", "R2", "R3", "R9")}
    binding_top = {}
    for d in top:
        b = _binding(d["res"])
        binding_top[b or "none"] = binding_top.get(b or "none", 0) + 1
    def rng(key, get): vals = [get(d) for d in top]; return (min(vals), max(vals))
    region = {"diameter_m": rng("d", lambda d: d["params"]["rotor_diameter"]), "tip_speed_ms": rng("t", lambda d: d["params"]["tip_speed"]),
              "n_blades": rng("n", lambda d: d["params"]["n_blades"]), "solidity": rng("s", lambda d: d["res"]["solidity"])}
    bounds = {}
    for d in top:
        for b in d["res"].get("bound_vars", []):
            bounds[b] = bounds.get(b, 0) + 1
    ext = con.execute("SELECT results_json FROM evaluations WHERE evaluator='external'").fetchall()
    gaps = [json.loads(e[0]) for e in ext]
    gp = [g["gap_power"] for g in gaps[-3:] if isinstance(g.get("gap_power"), float) and math.isfinite(g["gap_power"])]
    band = max(0.15, max(gp)) if gp else 0.15                     # proposals/10: ranking band = largest recent top-3 power gap, never under 15%
    best_p = ds[0]["res"]["p_elec"] if ds else float("inf")
    in_band = [d for d in ds if math.isfinite(d["res"]["p_elec"]) and d["res"]["p_elec"] <= best_p * (1 + band)]
    def brng(get): vals = [get(d) for d in in_band]; return (min(vals), max(vals)) if vals else (float("nan"), float("nan"))
    band_region = {"diameter_m": brng(lambda d: d["params"]["rotor_diameter"]), "tip_speed_ms": brng(lambda d: d["params"]["tip_speed"]),
                   "n_blades": brng(lambda d: d["params"]["n_blades"]), "solidity": brng(lambda d: d["res"]["solidity"])}
    return {"n": n, "fail_counts": fails, "top_n": len(top), "binding_top": binding_top, "region": region, "bounds": bounds, "gaps": gaps,
            "outside_fraction": sum(d["outside"] for d in ds) / n if n else 0.0, "on_bound_fraction": sum(d["on_bound"] for d in ds) / n if n else 0.0,
            "aero_feasible": sum(1 for d in ds if d["res"]["aero_feasible"]), "best": ds[0] if ds else None,
            "band": band, "n_in_band": len(in_band), "band_region": band_region}


def write_loop_report(con, root: Path, today, result) -> Path:
    a = answers(con)
    L = [f"# First loop report {today.isoformat()}", "",
         "**Every result is UNVERIFIED, aerodynamics only, ranking only.** Thrust is biased low about 15-25% on mid-size props and absolute power at 2 m is not validated. "
         "R4, R5, R6, R8, R10, R11, R12 are not evaluated, so nothing here is a feasible design.", "",
         f"Run status: **{result.status}**. {result.reason}. Designs evaluated in the log: {a['n']}; batches this run: {result.batches}.", "",
         "## 1. Which requirement binds", f"Designs failing each (of {a['n']}): " + ", ".join(f"{k} {v}" for k, v in a["fail_counts"].items()) + ".",
         f"Binding requirement among the best 5% ({a['top_n']} designs): " + ", ".join(f"{k}: {v}" for k, v in a["binding_top"].items()) + f". aero_feasible designs: {a['aero_feasible']}.", "",
         "## 2. Surviving design region (best 5% by objective)"]
    for k, (lo, hi) in a["region"].items():
        L.append(f"- {k}: {lo:.3g} to {hi:.3g}")
    L += ["", f"Ranking band (proposals/10): {100 * a['band']:.0f}% (largest recent top-3 power gap, never under 15%). **{a['n_in_band']} designs are within the band of the best and are indistinguishable; no ranking among them is claimed.** Their region:"]
    for k, (lo, hi) in a["band_region"].items():
        L.append(f"- {k}: {lo:.3g} to {hi:.3g}")
    L += ["", "## 3. Optimiser vs QPROP gap on the checked top designs", "| diameter m | power gap | thrust gap |", "|---|---|---|"]
    for g in a["gaps"][-12:]:
        L.append(f"| {g['diameter']:.2f} | {100 * g['gap_power']:.0f}% | {100 * g['gap_thrust']:.0f}% |")
    L += ["", "## 4. Variables on a bound (best 5%)", ", ".join(f"{k} x{v}" for k, v in sorted(a["bounds"].items(), key=lambda kv: -kv[1])) or "none",
          "", f"Flags over all designs: on a bound {100 * a['on_bound_fraction']:.0f}%, outside validated range {100 * a['outside_fraction']:.0f}%.", ""]
    path = root / "reports" / f"loop-{today.isoformat()}.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text("\n".join(L))
    return path


def write_daily(con, root: Path, today, result) -> None:
    a = answers(con)
    best = a["best"]
    bd = None
    if best:
        r = best["res"]
        bd = report.BestDesign("feasible" if False else "closest_infeasible", r["p_elec"] if math.isfinite(r["p_elec"]) else None, _binding(r),
                               "open", best["id"], "UNVERIFIED", "aero_only")
    state = "stopped" if result.status in ("stopped_gap", "stopped_plateau_days") else "waiting at gate"
    needs = []
    if result.status == "stopped_gap":
        needs.append("Optimiser vs QPROP gap above the 30% hard stop (proposals/10) halted the loop. Recommendation: look at the model before another loop.")
    rep = report.Report(state=state, ran=True, progress=f"First loop {result.status}: {result.reason}. {a['n']} designs; best aero-only power "
                        f"{(best['res']['p_elec'] / 1000 if best else float('nan')):.1f} kW at 1,000 N (UNVERIFIED, ranking only).",
                        blockers=[result.reason] if result.status.startswith("stopped") else [], needs_martin=needs,
                        next_plan="Per Martin's decision.", date=today, best_design=bd)
    report.write(rep, root)
