"""Section polars from XFOIL tables (referee/data/polars.json). Re-dependent; flat-plate model outside the table range."""
from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

MU = 1.789e-5
RHO = 1.225
_DATA = Path(__file__).parent / "data" / "polars.json"


@lru_cache(maxsize=1)
def _tables() -> dict[str, dict[float, list[tuple[float, float, float]]]]:
    raw = json.loads(_DATA.read_text())["polars"]
    out: dict[str, dict[float, list]] = {}
    for key, rows in raw.items():
        fam, re = key.split("@")
        out.setdefault(fam, {})[float(re)] = [(r["alpha"], r["cl"], r["cd"]) for r in rows]
    return out


def _at_re(rows, alpha: float):
    a_lo, a_hi = rows[0][0], rows[-1][0]
    if a_lo <= alpha <= a_hi:
        for k in range(len(rows) - 1):
            if rows[k][0] <= alpha <= rows[k + 1][0]:
                t = (alpha - rows[k][0]) / (rows[k + 1][0] - rows[k][0])
                return rows[k][1] + t * (rows[k + 1][1] - rows[k][1]), rows[k][2] + t * (rows[k + 1][2] - rows[k][2])
    edge = rows[-1] if alpha > a_hi else rows[0]
    a_edge, cl_e, cd_e = edge
    w = min(1.0, abs(alpha - a_edge) / 10.0)
    a = math.radians(alpha)
    cl_fp = math.sin(2 * a)
    cd_fp = 1.28 * math.sin(a) ** 2 + 0.02
    return (1 - w) * cl_e + w * cl_fp, (1 - w) * cd_e + w * cd_fp


def cl_cd(alpha_deg: float, re: float, family: str = "naca4412") -> tuple[float, float]:
    tabs = _tables()[family]
    res = sorted(tabs)
    re = min(max(re, res[0]), res[-1])
    for k in range(len(res) - 1):
        if res[k] <= re <= res[k + 1]:
            t = (math.log(re) - math.log(res[k])) / (math.log(res[k + 1]) - math.log(res[k]))
            c0, d0 = _at_re(tabs[res[k]], alpha_deg)
            c1, d1 = _at_re(tabs[res[k + 1]], alpha_deg)
            return c0 + t * (c1 - c0), d0 + t * (d1 - d0)
    return _at_re(tabs[res[-1]], alpha_deg)
