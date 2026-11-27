"""Adapter for XFOIL (headless build, docs/build-notes.md). Writes a stdin script, runs in a temp folder, parses the polar file."""
from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

DEFAULT_BIN = Path(__file__).resolve().parents[2] / "data" / "build" / "03" / "Xfoil" / "bin" / "xfoil"


def script(naca: str, re: float, a_up: tuple[float, float, float], a_dn: tuple[float, float, float]) -> str:
    return "\n".join([
        "PLOP", "G F", "", f"NACA {naca}", "PANE", "OPER", f"VISC {re:.0f}", "ITER 250",
        "PACC", "polar.txt", "",
        f"ASEQ {a_up[0]} {a_up[1]} {a_up[2]}",
        "INIT", f"ASEQ {a_dn[0]} {a_dn[1]} {a_dn[2]}",
        "PACC", "", "QUIT", ""])


def parse_polar(text: str) -> list[dict]:
    rows, started = [], False
    for line in text.splitlines():
        if line.strip().startswith("------"):
            started = True
            continue
        if started and line.strip():
            p = line.split()
            if len(p) >= 5:
                rows.append({"alpha": float(p[0]), "cl": float(p[1]), "cd": float(p[2]), "cm": float(p[4])})
    return rows


def run_polar(naca: str, re: float, a_up=(0, 16, 1), a_dn=(-1, -8, -1), binary: Path = DEFAULT_BIN, timeout: int = 120) -> list[dict]:
    with tempfile.TemporaryDirectory() as d:
        cmd = ["nice", "perl", "-e", f"alarm {timeout}; exec @ARGV", str(binary)]
        subprocess.run(cmd, input=script(naca, re, a_up, a_dn), text=True, cwd=d, capture_output=True, env={"PATH": os.environ.get("PATH", "")})
        f = Path(d) / "polar.txt"
        rows = parse_polar(f.read_text()) if f.exists() else []
    return sorted(rows, key=lambda r: r["alpha"])
