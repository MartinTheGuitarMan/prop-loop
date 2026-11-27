# Design variables and bounds: APPROVED 2026-11-27 ("design variables ok. We adjust after learning.")

Status: approved by Martin; the file name keeps `.draft` until `design-variables.json` replaces it at the lock. Bounds may change later only by the rule in `spec/README.md`.

2026-11-27. Plan point 5. When approved, this becomes `spec/design-variables.json` and Martin re-runs the lock install. A design on a bound is flagged in the log, never silently accepted.

| Variable | Type | Bounds | Rationale |
|---|---|---|---|
| `rotor_diameter` | m | 0.8 .. 2.0 (with duct: also `<= 2.0 - 2*(duct wall + lip)`) | R2. Lower end lets the search see that smaller is worse. |
| `hub_ratio` | r_hub/R | 0.10 .. 0.35 | Below 0.10 the root and bearing cannot be built; above 0.35 the swept area loss is large. |
| `n_blades` | int | 2 .. 8 | Fewer blades give low solidity, more give strong root-to-root interference and mass. |
| `tip_speed` | m/s | 40 .. 130 | R9 limit is 0.35 x speed of sound, about 119 m/s. Bound is above it so the search sees R9 as a constraint, not a wall. rpm is derived. |
| `chord_c1..c4` | c/R | 0.03 .. 0.25 each | Four spline control points root to tip; solidity stays within what BEMT validity allows. |
| `twist_t1..t4` | deg | -5 .. 50 each | Static thrust wants high root twist (high inflow angle at the root). |
| `collective_offset` | deg | -5 .. 10 | Trims thrust to exactly 1,000 N. |
| `airfoil_id` | choice | list of 4-6 profiles with polars (to be named after XFOIL runs) | Polars are tabulated per profile; no free-form airfoil shapes in the first loops. |
| `thickness_ratio` | t/c | 0.06 .. 0.18 | Thin is efficient, thick is stiff; stiffness drives R5 and R6. |
| `blade_material` | choice | CFRP unidirectional, GFRP, aluminium 7075 | Plausible manufacturing (R7). Knock-downs proposed at their own gate. |
| `drive` | choice | direct, or gear ratio 1.5 .. 6 | Direct drive default. Gearbox mass and efficiency come from catalogue data (gap in `docs/sources.md`). |
| `motor_id` | choice | catalogue list (EMRAX 208/228/268/348 first) | R7 evidence per item; mass from datasheets. |
| `duct_on` | 0/1 | **fixed 0 in the first loops** | Martin 2026-11-27: duct off at first; turned on only through the duct trigger (plan section 9) with his yes. |
| `duct_*` (length, diffuser angle, lip radius, wall thickness) | - | **not variables in the first loops** | Kept for later: L/D 0.10-0.50, diffuser half-angle 0-10 deg, lip r/L 0.05-0.30, wall 1.5-6 mm. Become variables only after the duct trigger and Martin's yes. |
| `tip_gap` | % of R | 0.3 .. 1.0 (3-10 mm at 1 m radius) | Only meaningful with a duct: unused in the first loops (no duct), kept for later. |
| `n_struts` | int | 2 .. 6 | Strut passing is an R5 excitation. |
| `strut_chord`, `strut_thickness` | m | 0.02 .. 0.12, 0.005 .. 0.03 | Mass and wake blockage. |
| `contra_rotating` | 0/1 | **off in the first loops** | Added after the baseline passes validation (plan section 2). |
| `n_rotors` | int | **1 in the first loops** | Same. |

Derived, never free: rpm, total axial length (R12), total outer diameter (R2), mass (R4).
Open question for Martin: are chord/twist at four control points enough for the first loops? Recommendation: yes; refine in Stage 2.
