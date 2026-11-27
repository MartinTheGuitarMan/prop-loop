# Validation report 2: after the calibration pass, 2026-11-27

Model version 2, fingerprint `2c7d61c7141d2bc7` (locked-set hashes with the staged referee file in place, plus the optimiser sources). Changes versus report 1: optimiser constants KS 0.75 and KD 2.56 (`proposals/03`, fitted on the open data only: 2 parameters, 500 numbers); referee inboard wake descent (`proposals/04`, textbook momentum theory, not fitted). Held-out sets read once for this version. About 4 minutes of one niced core on the Air; no search, no optimisation.

**Verdict: still not validated. Two models, three of the pre-registered criteria met by the optimiser, none by the referee beyond V1 and V2.**

| Case | Optimiser (calibrated BEMT) | Referee v2 (staged) |
|---|---|---|
| V1 momentum formulas; FM <= 1 on 60 designs | pass (max 0.660) | **pass (max 0.9975)**, was 1.008 |
| V2 cantilever | pass | pass |
| V3 open set (83 props): thrust median | **FAIL 15.6%** (bias -15%) | **FAIL 14.5%** |
| V3 open set: power median | **pass 9.7%** (bias -2.5%) | **FAIL 11.4%** |
| V4 Caradonna-Tung 8 deg (open) | **pass +9%, +10%** | **FAIL +37%, +39%** |
| Held-out V3 (4 props, 14-19 in), thrust / power median | **FAIL 23.4% / 7.6%** | **FAIL 12.6% / 28.1%** |
| Held-out V4 (12 deg) | **pass +5%, +4%** | **FAIL +33%, +31%** |
| External QPROP (not a model under test), C-T 8 / 12 deg | +32-38% / +31-35% | same |

Before-and-after on the open set: optimiser power 21.8% -> 9.7%, C-T +24% -> +9%; thrust 9.0% -> 15.6% (worse). Referee C-T +54% -> +37%.

## Error as a function of propeller size (signed median, model minus measured, open set plus held-out)
| Diameter (props) | Optimiser thrust | Optimiser power | Referee thrust | Referee power |
|---|---|---|---|---|
| 9 in (29) | -12% | +5% | -10% | -3% |
| 10 in (22) | -18% | -5% | -11% | -11% |
| 11 in (32) | -18% | -4% | -9% | -14% |
| 14 in (2, held-out) | -24% | +6% | -13% | -29% |
| 17 in (1, held-out) | -17% | -6% | -2% | -27% |
| 19 in (1, held-out) | -26% | -20% | -14% | -23% |

The size trend persists in both models: thrust is under-predicted more as the prop gets bigger (optimiser -12% to -26%), and the referee's power under-prediction grows from -3% to about -25%. Only four large props exist, so the large-size end is thin evidence.

## Likely physics (no more constants added, as agreed)
- **Reynolds number.** The tiny UIUC props run at chord Reynolds numbers of about 3e4-1.5e5, where sections have laminar separation bubbles, a lower lift slope and high drag. Two Re-independent constants (KS 0.75, KD 2.56) are a stand-in for that. Larger props, and the 2 m target, run at higher Re where the lift slope returns toward 2 pi and drag falls, so the same constants under-predict thrust more as size grows. The size trend is the signature of this, not noise. That the calibrated optimiser still passes C-T 12 deg (+5%) fits: that rotor is at Re near 1.5e6 but was weighted equally in the fit.
- **Unknown real sections.** I assumed NACA 4412 for every prop; real APC sections, thick roots and twist are not known. This affects power more than thrust.
- **Referee-specific:** the prescribed wake (no free-wake roll-up, truncated at 4 revolutions, contraction a tip-vortex fit), and polars from XFOIL at low Re where XFOIL itself is least reliable.
A model-form answer would be Re-dependent KS and KD, which is more than two constants and needs a new proposal and new data (larger props at higher Re). I did not add it.

## Caradonna-Tung: all three tools over-predict (pre-calibration) the thrust
- Is the OCR-derived reference a plausible cause? **Unlikely.** The values come from the figure captions (0.00459 at 1250 rpm, 0.00455 at 1750, 0.00462 at 2250, 0.00473 at 2500 rpm, and "CT = 0.00460" in a second figure), so two independent captions agree to 0.2%, and the trend with rpm is smooth. A misread digit would break that pattern. A 25-50% gap is not an OCR slip.
- More plausible: the geometry I assumed (R from the tip Mach, chord from aspect ratio 6, root cutout 0.1 R; cutout 0.2 changes CT by only 1-3%) and the physics of a low-aspect-ratio, lightly loaded rotor whose tip vortex passes close under the following blade, which lifting-line and BEMT models handle poorly.
- A better reference: the tabulated Appendix A of the same report in a clean copy (the scan is unreadable as text), including the geometry list (cutout, collective definition, blade count), and a second rotor with both thrust and power measured at 1-2 m scale. Also published validation papers that quote C-T CT with the same collective settings (to cross-check 0.0046). The 2 m class is the real gap.

## What this means for the loop
- The optimiser is usable for ranking only after Martin accepts that thrust is biased low by 15-25% on mid-size props and power is about right; the absolute power is **not** validated at 2 m. The referee v2 is better on the momentum limit but fails every accuracy criterion; it should not be used as the final judge yet.
- Per the plan, no search starts until Martin sees this report.

## Locked-file consequence and how it was handled
Only one locked file would change: **`referee/vortex.py`** (replace with `staging/referee_v2/vortex.py`). I did not edit it. The optimiser constants are in the unlocked `src/proploop/model/polar.py`. Version 2 was evaluated from the staged copy with `scripts/run_validation_v2.py`, whose fingerprint equals the real one after the move. After Martin approves proposals 03 and 04: I copy the staged file into `referee/`, he re-runs `cd ~/Code/prop-loop && scripts/install-lock.sh`, and I re-run `python -m validation.run` to confirm identical open-set numbers (the held-out read is refused for the same version, by design).

## Choices for Martin (one decision)
1. **Recommended:** approve proposals 03 and 04 as applied (v2), and let me write one more proposal for a Reynolds-dependent drag/lift-slope correction using larger-prop data (new version, new held-out read). 
2. Stop calibrating: accept v2 for ranking only, with the stated biases, and proceed to mass/motor/noise models.
3. Download the NASA HOVER report (NTRS 19970011616, 1,164,783 bytes) to cite the original Kocurek-Tangler inboard rule for the referee (needs a yes with that filename and size).
