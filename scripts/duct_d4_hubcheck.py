import importlib.util, sys, math
sys.path.insert(0, "src")
spec = importlib.util.spec_from_file_location("d3", "scripts/run_duct_d3.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
dc = m.dc
HUB_MIN_M = 0.30   # motor 0.268 m plus fairing: the centrebody must hold the EMRAX 268
od, dd = dc.decode, dc.space.decode
def fix(v):
    v["hub_ratio"] = min(0.35, max(v["hub_ratio"], HUB_MIN_M / v["rotor_diameter"])); return v
dc.decode = lambda x: fix(od(x))
orig_space_decode = dc.space.decode
dc.space.decode = lambda x: fix(orig_space_decode(x))
for seed in (1, 2, 3):
    m.SEED = seed
    o, d = m.search(False), m.search(True)
    print("seed", seed, "open %.0f W, ducted %.0f W, ratio %.3f, duct D %.2f sigma %.2f hub %.3f" % (o["best"]["p_elec"], d["best"]["p_elec"], d["best"]["p_elec"]/o["best"]["p_elec"], d["best"]["rotor_diameter"], d["best"]["sigma"], d["best_design"]["hub_ratio"]))
