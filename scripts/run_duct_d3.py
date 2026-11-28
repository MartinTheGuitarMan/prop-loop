"""D3 (proposal 09): the same short search twice, open rotor and ducted, model version 2 with the 0.81 figure-of-merit cap.
Budget fixed beforehand: 48 Latin-hypercube points then 6 CMA-ES generations of 24 (192 evaluations each), seed 1 for both.
Rule fixed beforehand: duct 'worth continuing' only if its best electrical power at 1,000 N is at most 85% of the open rotor's best.
UNJUDGED RANKING: no referee or QPROP check exists for ducted designs; not a feasibility claim."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / "src"))
from proploop.loop import cmaes, duct_compare as dc  # noqa: E402

SEED, LHS_N, GENS, POP = 1, 48, 6, 24


def search(ducted: bool) -> dict:
    dim = dc.DIM if ducted else dc.space.DIM
    dec = dc.decode if ducted else (lambda x: dc.space.decode(x))
    allr = []

    def ev(x):
        v = dec(x)
        r = dc.evaluate(v, ducted)
        allr.append((r["f"], x, v, r))
        return r["f"]

    pts = cmaes.latin_hypercube(LHS_N, dim, SEED)
    fs = [ev(x) for x in pts]
    best = pts[min(range(len(fs)), key=fs.__getitem__)]
    c = cmaes.SepCMAES(best, 0.2, POP, SEED)
    for _ in range(GENS):
        xs = c.ask()
        c.tell(xs, [ev(x) for x in xs])
    allr.sort(key=lambda t: t[0])
    f, x, v, r = allr[0]
    ok = [t for t in allr if t[3]["feasible_thrust_mach"]]
    return {"evaluations": len(allr), "best_f": f, "best": {k: (round(val, 4) if isinstance(val, float) else val) for k, val in r.items()},
            "best_design": {k: (round(val, 4) if isinstance(val, float) else val) for k, val in v.items()},
            "n_thrust_mach_ok": len(ok), "n_cap_binding_in_top10": sum(t[3]["fm_cap_binding"] for t in allr[:10])}


def main() -> int:
    out = {"open": search(False), "ducted": search(True)}
    po, pd = out["open"]["best"]["p_elec"], out["ducted"]["best"]["p_elec"]
    out["ratio_duct_over_open"] = round(pd / po, 3)
    out["rule_85pct_met"] = pd <= 0.85 * po
    (root / "data" / "validation" / "duct-d3.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
