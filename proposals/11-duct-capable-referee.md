# 11 A duct-capable referee: staged, validated on NASA data before it is allowed to judge

TLDR: the duct looks worth testing but nothing independent can judge a ducted design, because the referee has no duct and XROTOR's ducted mode needs the duct's flow as an input, so this proposes building a duct model for the referee in a staging folder (axisymmetric vortex rings for the duct, the existing vortex wake for the rotor), proving it on the NASA 4-foot and 7-foot data with criteria set first, and only then asking Martin to move it into the locked referee; nothing is built until he says yes.

Status: **PROPOSED, waiting for Martin's yes.** Written 2026-11-28 at Martin's request ("Propose the referee"). Follows `docs/duct-d3-result.md` and `docs/duct-d4-result.md`.

## Why a referee, and why now
- The duct ranking (D3) is an **unjudged** ranking: 11.5 to 11.7 kW ducted against 16.3 to 17.5 kW open in the optimiser model, with a margin under 12 kW of only 0.3 to 0.5 kW. That margin is smaller than the optimiser's known error (14 to 21% against QPROP on open rotors; 20% on thrust on the NASA 4-foot fan). Without an independent judge the duct cannot be taken seriously as a route to R3.
- Open rotors have a judge: the vortex-wake referee, with QPROP as the outside check. Ducts have neither.

## What exists, and what does not
- `referee/vortex.py` (locked, v2): prescribed-wake vortex model of an open rotor. No duct.
- XROTOR 7.55 (built): has a ducted formulation, but the duct enters as a given axial velocity ratio per blade station (`Ubody`, `LDuct` in `runs/ducted/duct.prop`). It judges the blades **given** the duct's flow; it does not compute the duct's flow from geometry. So it is a useful partial cross-check, not an independent judge of the duct.
- Data to validate against, already on disk and read: NASA TN D-3122 (4 ft fan: blade shape from Fig. 3, static CT and CP at four blade angles) and TN D-4142 (7 ft: FM plateau about 0.8, thin blade geometry); Pereira (2008) momentum table.

## The staged plan
**E0 (cheap, unlocked, optional): XROTOR cross-check of the blades.** Run the NASA 4-foot blades in XROTOR with the duct velocity ratio taken from the momentum model, compare with the blade-element model and the data. Tells whether the optimiser's 11 to 22% overshoot comes from the blades or from the duct closure. No lock change. About a day of agent work.

**E1: build the duct referee in staging.** New code in `staging/referee_duct/` (unlocked, like referee v2 before it was moved): the duct as axisymmetric thin-shell vortex rings with the no-penetration condition solved as a small linear system; the rotor from the existing vortex model with the duct's induced velocity added at the disc; wake kept inside the diffuser (no free contraction); tip clearance represented by a simple leakage term fixed in advance. **No fitted constants.** Unit tests: the momentum identity in the limit of a cylindrical duct, planted-error cases (wrong duct geometry, a diffuser steeper than the stall limit) that the referee must flag.

**E2: validation with criteria fixed now (before any run).**
1. NASA 4-foot, static CT and CP at tip angles 11, 15, 23, 27 degrees, geometry as read in `docs/duct-validation-d1c.md`: **within 10% on thrust and power at every angle**, no tuning. (The optimiser model got 1 to 22% on thrust and 2 to 18% on power.)
2. Figure of merit on the exit-area basis within 10% of the measured 0.75 to 0.79 at the same angles.
3. Pereira (2008) Table 2.2 momentum ratios reproduced to the table's rounding in the ideal limit.
4. **Held-out, read once:** the NASA 7-foot (TN D-4142) figure-of-merit plateau (0.78 to 0.81 over 19 to 34 degrees, blade shape approximated from activity factor 504 and design lift coefficient 0.43, stated as an approximation) within 10%.
A fail at 1 or 2 is logged with its reason and the build stops; no constant is added to rescue a fit.

**E3: Martin's gate.** If E2 passes, I copy the file(s) into `referee/` (a locked-file change) and Martin re-runs `scripts/install-lock.sh` on the Air and `install-lock` on the Mini. The existing referee, spec, tolerances and stop rules do not change.

**E4: use it.** Add a ducted mode to the loop runner (separate approval): ducted designs go through the new referee with the same gap flag (15%) and hard stop (30%), then the D3 comparison is repeated with the referee as judge on the top designs. The 85% rule and the 0.81 cap from proposal 09 stay.

## What it must not do
Tune any constant on the NASA data; read the held-out 7-foot data more than once; change a tolerance after seeing results; call a ducted design feasible; touch locked files before E3; run on the Air (all compute on the Mini over ssh, niced, after the idle check).

## Honest risks
- A vortex-ring duct model is a simplification: no separation, no real tip-gap flow, no viscous duct drag. It may miss by more than 10% and then fails E2; that is a result.
- The 7-foot blade shape is only approximated, so the held-out check is weak.
- Crosswind (R10, R11), duct mass beyond the rough estimate and noise stay unmodelled.
- Effort: roughly two to three agent-days of staged work, no downloads, no installs, no sudo until E3.

## Decision for Martin
Approve E0 and E1 to E2 (build in staging, validate, report), with E3 and E4 as separate gates. Or approve E0 only, as the cheap first look. Recommended: E0 first, then E1 to E2.


## Result of E0 (2026-11-28)
See `docs/duct-e0-result.md`. XROTOR over-predicts power at the measured thrust by 12 to 23% while the optimiser under-predicts it by 4 to 17%: the tools bracket the measurement (figure of merit 0.65 to 0.69 and 0.80 to 0.91 against measured 0.75 to 0.82). Matching thrust at a fixed blade angle is not a fair test for this fan (tip angle ambiguous by 5 degrees, airfoil unknown). **Proposed amendment to E2, waiting for Martin:** pass criteria become power at the measured thrust and exit-area figure of merit, each within 10%; thrust and power at fixed angle are reported only.

## AMENDED E2 (2026-11-29, approved by Martin: "Yes, amend and build"; fixed BEFORE any referee code or run)
TLDR: the duct referee is judged on power at the measured thrust and on figure of merit rather than on thrust at a fixed blade angle, because the E0 check showed the 4-foot fan's blade angle (5 degrees ambiguous) and airfoil are not known well enough for a fixed-angle test; nothing else in proposal 11 changes.

Replaces criteria 1 and 2 above. Criteria 3 and 4 stand as written; 3 and 4 failing is reported, only 1 or 2 failing stops the build.
1. **NASA 4-foot, power at the measured thrust.** For each measured point (tip angles 11, 15, 23, 27 degrees: CT 0.35, 0.43, 0.62, 0.73; CP 0.14, 0.19, 0.31, 0.43), the referee's blade angle is shifted (one common offset on the twist read from Fig. 3, found by bisection) until the model's total CT equals the measured CT; the model's CP there must be **within 10% of the measured CP at all four points**, no tuning, geometry as in `docs/duct-validation-d1c.md` plus the duct contour from NASA TN D-3122 Table I (stated in `docs/duct-referee-geometry.md` before the run).
2. **Exit-area figure of merit** FM = CT^1.5 d / (2 sqrt(Ae) CP) (net exit area 14.9 ft2) from the same four model points **within 10% of the measured 0.77, 0.77, 0.82, 0.75**. (At a fixed CT this is the same information as criterion 1, since FM goes as 1/CP; it is kept as the number the duct comparison uses.)
3. (unchanged) Pereira Table 2.2 rotor thrust fractions 0.48, 0.43, 0.41, 0.38, 0.31 at corrected sigma 1.033 to 1.628, drag-free blades, within the table's rounding (0.005).
4. (unchanged) Held-out, read once: NASA 7-foot FM plateau 0.78 to 0.81 over 19 to 34 degrees within 10% (blade shape approximated from activity factor 504 and design lift coefficient 0.43; 3 blades; stated as an approximation; geometry from TN D-4142 Table I).
Reported only, not criteria: thrust and power at the fixed blade angle; sensitivity of the result to the offset found.
Also in advance: the momentum identity for a cylindrical duct (T_total / T_rotor = 2 within 5%) is a unit test, not a validation criterion. Tip clearance: ignored when clearance/D is under 1% (both NASA fans), and the referee flags any design above that as outside its validity. No fitted constants anywhere.

## Result of E1 (2026-11-29): built, FAILS its own identity; E2 not run
See `docs/duct-e1-result.md`. The model (rotor vortex rings, thick vortex-ring duct, Kutta with head rise) passes its component checks (sphere within 0.9%, D'Alembert residual falling with refinement, swirl-sign thrust relation) but gives rotor-to-total thrust 1.4 to 1.5 on the cylindrical duct where the identity needs 2.0 within 5%, so it does not go to E2 (no constant may be added to rescue it). E3 and E4 do not start. Waiting for Martin: park (recommended) or one more time-boxed step (free jet and wake alignment).

## PARKED (2026-11-29, Martin: "Park it")
TLDR: the duct referee line is parked, because the E1 build failed its own cylindrical-duct identity (rotor-to-total thrust 1.4 to 1.5 against 2.0) and the fix would be a free-jet model of one to two more agent-days with no guarantee; nothing was run against NASA data, locked or pushed.
- E2 (NASA comparison) and E3 (lock) do not run. `staging/referee_duct/` and `docs/duct-e1-result.md` stay as the record; no further work on this line unless Martin reopens it.
- The duct result stays what proposal 09 says: an unjudged ranking under the 0.81 cap, with the 0.75 to 0.82 measured bracket.
