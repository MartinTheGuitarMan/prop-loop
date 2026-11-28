# Duct step E0: XROTOR on the NASA 4-foot fan

TLDR: XROTOR's ducted mode, run on the same NASA 4-foot fan, over-predicts power at the measured thrust by 12 to 23% while the optimiser under-predicts it by 4 to 17%, so the two tools bracket the measurement (figure of merit: XROTOR 0.65 to 0.69, measured 0.75 to 0.82, optimiser 0.80 to 0.91), which means the optimiser's optimism is real but its size is uncertain, and it also shows that matching the fan at a given blade angle is a poor test because the angle and the airfoil are not known well enough.

2026-11-28. Approved by Martin ("Yes, E0 first", proposal 11). Code: `scripts/duct_e0_xrotor.py` (unlocked), fixed before the first run; result `data/validation/duct-e0.json`. Ran on the Mini, niced, after the idle check; the XROTOR binary there was repointed to its own copied Fortran libraries (the Air's original is untouched). Two bugs of mine were fixed before any result was read: the input file needed the `XROTOR VERSION` header line (first runs did not load), and the parser took XROTOR's first printed solution (at load, duct ratio 1) instead of the last (after the duct ratio is set).

## Setup (fixed beforehand)
Same fan as D1c (8 blades, 4 ft, chord and twist from NASA Fig. 3, tip speed 152 m/s, tip angles 11, 15, 23, 27). Section constants XFOIL-derived for NACA 4412 at Re 5e5, as the QPROP adapter does. Duct velocity ratio set from the area ratio: 0.75 (annulus basis, same as the optimiser run, the primary) and 0.843 (gross-disc basis, a labelled sensitivity). Thrust is XROTOR's total.

## Result (annulus basis)
| Tip angle | Measured CT, CP | Optimiser CT, CP | XROTOR CT, CP | Power at the measured thrust: optimiser | XROTOR |
|---|---|---|---|---|---|
| 11 | 0.35, 0.14 | 0.355, 0.137 | 0.425, 0.209 | -4% | +12% |
| 15 | 0.43, 0.19 | 0.471, 0.196 | 0.535, 0.296 | -10% | +12% |
| 23 | 0.62, 0.31 | 0.744, 0.365 | 0.739, 0.495 | -10% | +23% |
| 27 | 0.73, 0.43 | 0.888, 0.477 | 0.795, 0.567 | -17% | +16% |

Figure of merit on the exit-area basis: measured 0.77, 0.77, 0.82, 0.75; optimiser 0.80, 0.85, 0.91, 0.91; XROTOR 0.69, 0.68, 0.66, 0.65.

## Reading
- **The tools bracket the data.** The optimiser is too efficient, XROTOR too inefficient; the measured figure of merit sits between them at every angle. So the optimiser's optimism is not a one-off: an independent code with the same blade data lands on the other side.
- **XROTOR's duct is not the ideal momentum duct.** It does take the area ratio (the `VRAT` command), correcting what proposal 11 said (it does not need the duct flow per blade station). But it gives the duct only 34 to 35% of the thrust at ratio 0.75, where ideal momentum gives 62%. It is a "long duct" approximation, so it is not an independent judge of this duct.
- **Thrust at a given blade angle is the wrong test.** Both tools are 9 to 32% high on thrust at the same tip angle. The tip angle itself is ambiguous by 5 degrees (Table I says 15, Fig. 3 shows 10), which moves the thrust by about 40%, and the fan's airfoil is unknown (NACA 4412 assumed). The blade-angle-independent quantities, power at the measured thrust and figure of merit, are the fair comparison, and they show the bracket above.
- **The sensitivity (gross-disc basis, 0.843)** changes thrust by up to 11% and power by up to 5%, same pattern.

## What it means for the referee plan (proposal 11)
- E1 to E2 as written would validate the new duct model on thrust and power at fixed blade angles within 10%, which this fan cannot support: the angle and airfoil uncertainty alone is larger. **Proposed amendment (needs Martin's yes, nothing changed yet):** make the primary E2 criteria blade-angle independent: power at the measured thrust within 10% and exit-area figure of merit within 10% of the measured values at the four angles, with thrust and power at fixed angle reported but not used as pass criteria.
- A pass is then possible only if a model lands inside a bracket that is 0.65 to 0.91 wide on figure of merit today; a duct model that gets within 10% of 0.75 to 0.82 would be a real improvement over both tools.
