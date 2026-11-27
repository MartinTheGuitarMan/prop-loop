"""Adapter for QPROP (headless build, docs/build-notes.md): writes prop and motor files, runs at a fixed rpm and V, parses the table."""
from __future__ import annotations

import json
import math
import subprocess
import tempfile
from pathlib import Path

DEFAULT_BIN = Path(__file__).resolve().parents[2] / "data" / "build" / "01" / "Qprop" / "bin" / "qprop"
_POL = Path(__file__).resolve().parents[1] / "data" / "polars.json"

MOTOR = """dummy motor (unused: rpm is imposed)

 1

 0.000001
 0.0
 10.0
"""


def section_constants(family: str, re: float) -> dict:
    """Linear-lift/parabolic-drag constants from the XFOIL polar nearest in Re (log distance)."""
    polars = json.loads(_POL.read_text())["polars"]
    keys = [k for k in polars if k.startswith(family + "@")]
    k = min(keys, key=lambda k: abs(math.log(float(k.split("@")[1])) - math.log(re)))
    rows = polars[k]
    cl = {r["alpha"]: r["cl"] for r in rows}
    cd = {r["alpha"]: r["cd"] for r in rows}
    lin = [a for a in cl if -2 <= a <= 4]
    n = len(lin)
    ma, mc = sum(lin) / n, sum(cl[a] for a in lin) / n
    slope = sum((a - ma) * (cl[a] - mc) for a in lin) / sum((a - ma) ** 2 for a in lin) * 180 / math.pi
    cl0 = mc - slope * math.radians(ma)
    return {"CL0": cl0, "CLa": slope, "CLmin": min(cl.values()), "CLmax": max(cl.values()), "CD0": min(cd.values()),
            "CD2": 0.02, "CLCD0": cl0, "REref": float(k.split("@")[1])}


def prop_file(d: dict, re: float) -> str:
    c = section_constants(d.get("family", "naca4412"), re)
    lines = ["referee adapter prop", "", f" {d['n_blades']}", "", f" {c['CL0']:.4f} {c['CLa']:.4f}", f" {c['CLmin']:.3f} {c['CLmax']:.3f}", "",
             f" {c['CD0']:.5f} {c['CD2']:.4f} {c['CD2']:.4f} {c['CLCD0']:.4f}", f" {c['REref']:.0f} -0.5", "", " 1.0 1.0 1.0", " 0.0 0.0 0.0", "", "# r chord beta"]
    R = d["radius"]
    for x, ch, b in zip(d["r_over_R"], d["chord_over_R"], d["twist_deg"]):
        lines.append(f" {x * R:.5f} {ch * R:.5f} {b:.3f}")
    return "\n".join(lines) + "\n"


def run_static(d: dict, rpm: float, re: float = 1e6, binary: Path = DEFAULT_BIN, timeout: int = 60) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        (t / "prop").write_text(prop_file(d, re))
        (t / "motor").write_text(MOTOR)
        cmd = ["nice", "perl", "-e", f"alarm {timeout}; exec @ARGV", str(binary), "prop", "motor", "0", f"{rpm}"]
        out = subprocess.run(cmd, cwd=t, capture_output=True, text=True).stdout
    for line in out.splitlines():
        if line.startswith("#"):
            p = line[1:].split()
            try:
                v = [float(x) for x in p]
            except ValueError:
                continue
            if len(v) >= 6 and v[:3] != [1.0, 2.0, 3.0]:      # the overall result line: V rpm Dbeta T Q Pshaft ...
                return {"thrust": v[3], "torque": v[4], "power": v[5]}
    return {"thrust": float("nan"), "torque": float("nan"), "power": float("nan"), "raw": out[-300:]}
