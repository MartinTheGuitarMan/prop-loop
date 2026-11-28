# 08 Step B: blend the two sets of constants by Reynolds number (model version 3b)

TLDR: the optimiser's two fitted constants were fitted on small, low-Reynolds propellers but are used for a 2 m propeller at much higher Reynolds number, so this proposes keeping them at low Reynolds number and fading back to the original un-fitted values at high Reynolds number, with no new fitting at all, because that tests the likely cause of the size-dependent error without adding anything to tune.

Status: **PROPOSED, waiting for Martin's yes.** Nothing below has been run. Written 2026-11-28 after Step A failed (`06-reynolds-dependent-polars.md`).

## Why this, and why not the four-parameter fit
Proposal 06 described Step B as about four fitted parameters (low-Re and high-Re value of each constant). The open data (9 to 11 in props, chord Re about 3e4 to 1.5e5) says nothing about high Re, so a fitted high-Re value would be a guess dressed as a fit. Instead, both ends are values we already have, set before any new run:

| | Low Re (at or below 1e5) | High Re (at or above 1e6) |
|---|---|---|
| Lift-slope factor KS | 0.75 (version 2, fitted on open data) | 0.95 (the original value before proposal 03) |
| Drag scale KD | 2.56 (version 2, fitted on open data) | 1.00 (the original value; the 1e6 drag table is the reference) |

Between Re 1e5 and 1e6 each constant moves linearly in log10(Re). That transition shape is the only design choice, and it is fixed here, now.

**New fitted parameters: zero.** On the open data the model behaves almost exactly like version 2 (all open props sit at low Re), so it should keep the version 2 pass on V3 and V4. The real test is large props, where version 2 under-predicts thrust by 24 to 26%.

## What changes
Only `src/proploop/model/polar.py` (unlocked): a `SOURCE = "blend"` mode, off by default until it passes. Version 2 (`"param"`) stays the loop's model until then. No locked file changes, no spec change, no tolerance change, no lock re-run.

## Pre-registered criteria (set now, before any run)
1. All pass criteria in `spec/validation-cases.json` unchanged, same cases V1 to V6, same 10% tolerance. Open-data cases must still pass as version 2 did (V3 power, V4 Caradonna-Tung 8 deg). If the blend breaks any of them, it fails.
2. Reported, not a new pass rule: signed median thrust and power error per size bin (9, 10, 11 in open; 14, 17, 19 in held-out).
3. Held-out data (14 in and above, Caradonna-Tung 12 deg) is read **once** for this model version, only after criterion 1 passes on open data.
4. Pass on held-out means: median thrust error within 10% of zero in every held-out bin that has data, and no bin worse than version 2. Thin bins are labelled as thin.
5. Cross-check: rerun the QPROP comparison on the first loop's top 3 designs. The loop's stop rule (gap limit 15%) is not loosened.
6. Whatever the result, it is written up as it is: a pass changes the loop's default to `"blend"` (model version 3b, new fingerprint); a fail is logged with the numbers and this line of work stops. No second transition shape is tried on the same held-out data.

## What it must not do
Tune the transition (Re 1e5 to 1e6, linear in log Re) after seeing any result; read held-out data more than once; add a constant to rescue a poor fit; change the referee or any locked file.

## What a pass does and does not mean
A pass means the optimiser's known size-dependent bias is gone on the four UIUC props (14 to 19 in) and Caradonna-Tung. It does **not** validate absolute power at 2 m: there is still no measured 2 m propeller in the sources (see proposal 06, "Data gap"). A better large-prop reference needs new downloads, each with your yes.

## Cost
A small code change and a validation run: about 4 minutes on one niced core on the Air, inside the 08:00 to 16:00 window, never against SkyLink.

## Decision for Martin
Approve this as written (recommended). After approval nothing else needs you: no lock re-run.

## Result (2026-11-28, 19:5x, run at Martin's word outside the window: "Run it now"): FAILED on the open data, held-out not read
Run with `scripts/run_validation_v3b.py`, fingerprint `0735eceec6dcaa9d`, about 1 minute on one niced core. Version 2 reference: fingerprint `2c7d61c7141d2bc7`.

| Measure (open set, optimiser) | Version 2 | Version 3b (blend) | Pass? |
|---|---|---|---|
| V3 thrust median error / bias | 15.6% / -14.8% | 15.6% / -14.8% (identical) | fail both (as v2) |
| V3 power median error / bias | 9.7% / -2.5% | 9.7% / -2.5% (identical) | pass both |
| V4 Caradonna-Tung 8 deg thrust error | +8.7%, +9.7% | +24.3%, +25.5% | v2 pass, **3b fail** |
| V1 momentum | pass | pass | |

Reading: as designed, the blend changes nothing on the 9 to 11 in props (all below Re 1e5). It changes the Caradonna-Tung rotor (chord Re near 1e6), where it returns to the original constants and thrust is over-predicted by 24 to 25%, against 9 to 10% for version 2. Criterion 1 says the blend must keep the version 2 pass on V4, so it fails. Per criterion 6, held-out was **not** read and this line stops; no other transition shape is tried.

What this does and does not show: the evidence at high Re is mixed (Caradonna-Tung wants the version 2 constants, the large UIUC props under-predict thrust under them), so a single Reynolds-only fix does not reconcile them. That is a result, not a conclusion about the cause. Version 2 stays the loop's model; `"blend"` stays in the code, off.
