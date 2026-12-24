# 12 Skill first, then one small CFD test of the duct

**Status: PARKED (2026-12-24).** Nothing starts until Martin says so. SkyLink always wins.

Based on commit `20ac5ad` (2026-11-29). `BRIEF.md` stays in charge: frozen requirements, locks, gates and stop rules are unchanged.

TLDR: the repo already has a solver ladder and pre-registered validation, and that validation failed. More of the same is not the answer. First collect what was learned into one `SKILL.md`. Then use a cheap axisymmetric CFD case on the thing that stopped the duct referee: a jet that was not allowed to contract.

## Where the project stands

| Item | State |
|---|---|
| Optimiser (BEMT v2) | Not validated: thrust median error 15.6%, power 9.7%, limit 10% |
| Referee (vortex wake v2) | Fails every accuracy criterion |
| Reynolds fixes (proposals 06, 08) | Both failed, line stopped |
| Best open rotor, D3 | 16.3 kW electrical, limit 12 kW |
| Best ducted rotor, motor fitting in the hub | 11.5 to 11.7 kW, **unjudged**, needs figure of merit of about 0.78 |
| Measured NASA ducts | Figure of merit 0.75 to 0.82 |
| Duct referee (proposal 11) | Parked: cylindrical duct gave total/rotor thrust 1.42 to 1.53, needed 2.00 +/- 0.10 |
| CFD | Not started |

## Part A: write SKILL.md

Mostly consolidation. Today the knowledge is spread over about 30 notes, so a new session has to rediscover it.

1. **Physics in use:** momentum limits (open and ducted), BEMT at zero inflow, tip loss, exit-area figure of merit. Each with a source.
2. **Validity table per tool:** BEMT, vortex referee, QPROP, XROTOR, XFOIL polars. Where each was tested, its error and its direction.
3. **Dead ends, with the reason:** Reynolds-dependent polars, the Reynolds blend, thin-shell duct, closed body without a proper Kutta condition, free tip tube in the gap.
4. **Traps already found:** motor larger than the hub, fixed blade angle as a test, unknown airfoils in measured data.
5. **Missing knowledge:** no measured open propeller at 2 m, no duct referee, noise and crosswind unmodelled.
6. **ASSUMPTION list:** every number without a source, such as the 0.97 x 0.95 motor chain.

New research only where 1 to 5 has a hole. Any download still needs Martin's yes.

**GATE A (Martin):** approve the skill, its sources and the ASSUMPTION list.

## Part B: axisymmetric duct CFD

**This reopens the parked duct line, so it needs its own yes.**

Method: OpenFOAM, steady, incompressible, axisymmetric wedge. The rotor is an actuator disc with a prescribed pressure jump. No blades. The jet finds its own shape, which is the piece the vortex model lacked. Incompressible is reasonable here: R9 caps tip Mach at 0.35, and the best ducted design sits at about 0.17.

| Step | Case | Fixed criterion |
|---|---|---|
| B0 | Long cylindrical duct, rounded lip, slip walls, no hub, no swirl | Total/rotor thrust 2.00 within 5%, and total thrust equal to momentum flux within 5% (same limits as E1) |
| B1 | Same case, three grids | Thrust changes under 2% between the two finest |
| B2 | NASA 4-foot duct contour (TN D-3122), real walls, turbulence model | Figure of merit must not fall below the measured 0.75 to 0.82 at matching CT, within 5% |
| B3 | The D4 duct with a hub that holds the motor | No pass limit. Report the duct-only ceiling |

- Fail at B0 or B1: stop and report. No constants added, no limits loosened.
- B2 is a one-sided test. With no blade drag or tip gap, the model should be **better** than the measurement. Passing shows it is not contradicted, not that it is validated.
- **B3 answers the useful question.** If the duct alone is already below 0.78, this duct cannot meet 12 kW with the current motor assumption. If it is above, `0.78 / ceiling` is what the blades must achieve.

**GATE B (Martin):** continue to a bladed MRF case, reopen the duct referee, or stop.

## Practical

- **Idle check conflict:** `idle.py` treats Colima and Lima processes as SkyLink work. OpenFOAM in a Colima container would therefore make prop-loop report the machine as busy. Look for a native build first. Do not weaken the check without asking Martin.
- Installing OpenFOAM needs Martin's yes, with name, source and size.
- Compute rules from `BRIEF.md` section 8 apply. Time B0 on the coarsest grid before estimating the rest.
- Every result stays UNVERIFIED and is logged, failures included.

## Housekeeping when the project wakes

`STATUS.md` and `status.json` are dated 2026-11-28. They still show the 15% stop and 28.2 kW, and miss the duct work and the parking. The code already uses the 15% flag and 30% stop from proposal 10, but that file still says "waiting for Martin's yes". Confirm the approval and bring the files into line.

## Not included, and why

- **OpenVSP / VSPAERO:** another low-order model beside two that already disagree with the data. It would not settle the duct question.
- **Full bladed CFD:** expensive, and pointless until B0 passes.
- **More fitted constants:** two attempts failed, and there is no measured 2 m data to fit to.

## Deliverables

`SKILL.md`, one result note per step in `docs/`, updated status files, and a one-page proposal at each gate.
