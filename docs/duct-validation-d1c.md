# Duct model, step D1c: the 4 ft NASA fan, static thrust and power

TLDR: the ducted blade-element model matches the measured static thrust and power of the NASA 4-foot fan within 10% at the two lightest blade angles but over-predicts thrust by 20 to 22% and power by 11 to 18% at the two heavier ones, so it fails the 15% criterion I set before running, and the model is too efficient as the blades load up; per proposal 07 a D1 fail stops the duct plan, and Martin decides whether to accept it as a ranking tool with this known bias.

2026-11-28. Approved by Martin ("Yes, run D1c"). Code: `src/proploop/model/duct_bemt.py`, `scripts/run_duct_d1c.py` (unlocked, not used by the loop), committed **before** the first run. Result file: `data/validation/duct-d1c.json`. No tuning, one run. Held-out: none (no split; all four angles read and scored).

## Fixed before the run
- Data: NASA TN D-3122 (Mort 1965), Fig. 4a, 4b at advance ratio J = 0: tip blade angle 11, 15, 23, 27 deg (35 and 43 deg left out: stalled or off the curve). CT, CP read from the faired curves, reading error about plus or minus 0.015 each (4 to 10%).
- Geometry: 8 blades, D = 4 ft, hub ratio 0.333, chord and blade-angle distribution read from Fig. 3 (8 stations), twist taken from Fig. 3 with the tip angle set to the test tip angle. **Ambiguity stated:** Table I says tip angle 15 deg, Fig. 3 shows 10 deg at the tip; I used Fig. 3 for the twist only.
- Section: NACA 4412 family of the loop's polar (the report gives no fan section). Model version 2 constants, unchanged. Tip speed assumed 152 m/s (the rpm is in figures not read), so section Reynolds numbers are about 2e5 to 6e5, above the range the constants were fitted on.
- Duct: ideal momentum closure, expansion ratio sigma 1.334 (net exit area 14.9 ft2 over the rotor annulus), rotor carries 1/(2 sigma) of the thrust, no tip loss, no clearance loss (0.03 in on 48 in).
- Pass: thrust and power each within 15% of the read-off value at every angle.

## Result
| Tip angle | CT measured / model | error | CP measured / model | error | Pass |
|---|---|---|---|---|---|
| 11 deg | 0.35 / 0.355 | +1% | 0.14 / 0.137 | -2% | yes |
| 15 deg | 0.43 / 0.471 | +9% | 0.19 / 0.196 | +3% | yes |
| 23 deg | 0.62 / 0.744 | **+20%** | 0.31 / 0.365 | **+18%** | **no** |
| 27 deg | 0.73 / 0.888 | **+22%** | 0.43 / 0.477 | +11% | **no** |

Overall: **FAIL** (2 of 4 angles outside 15%).

## Reading
- The error grows with blade loading. Figure of merit on the exit-area basis (CT^1.5 / (2 sqrt(sigma pi/4)... as in `duct-validation-d1b.md`) is measured 0.75 to 0.79 at all four angles but modelled 0.80, 0.85, 0.91, 0.91: the model is too efficient by 5% at the lightest angle and 15 to 20% at the heaviest. Power at the same thrust is under-predicted by about 10% (23 deg) and 17% (27 deg).
- Likely causes (not tested, so not conclusions): the ideal duct closure (no diffuser loss, no duct drag, no swirl or stator loss, F = 1), the unknown fan section, the assumed tip speed. The tip angle ambiguity (5 deg) is large compared with these errors: a 5 deg offset would swing CT by about 40% (measured CT goes from 0.35 to 0.43 between 11 and 15 deg), so the comparison has a built-in uncertainty beyond the reading error. I did not retry with another offset after seeing the result.
- The two passing angles are the lightly loaded ones. The 2 m target is lightly loaded in the sense of disc loading, but whether it sits in the passing regime depends on rpm and solidity and has not been checked.

## What this means for the duct plan
- Proposal 07 says a fail at D1 stops the plan and is reported. It is reported. **Not** a statement that ducts do not work: the model is optimistic, and a model that is optimistic about both the duct and the open rotor could still rank them, but the 85% rule in proposal 09 was set against a model error of 15 to 25% and this one reaches 20% on thrust.
- Options for Martin: (1) stop the duct line here, with the numbers; (2) go on to D2 and D3 as ranking only, noting the known high-loading optimism and keeping the 85% rule; (3) first try the 7-foot NASA data (TN D-4142, X-22A), which has hover data at the target scale but thin blade geometry (activity factor and design lift coefficient only), as a second check at momentum level.
