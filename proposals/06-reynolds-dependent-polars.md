# 06 Reynolds-dependent section data for the optimiser (model version 3)

TLDR: the first loop stopped because the fast optimiser model is 15-25% off on thrust and the error grows with propeller size, which points at Reynolds number; this page proposes replacing the two fixed constants with section data that depends on Reynolds number, tested against the same pass criteria, because ranking designs on a model with a known size-dependent bias would mislead.

Status: **PROPOSED, waiting for Martin's yes.** Nothing below has been run. Written 2026-11-28 after the first loop (`reports/loop-2026-11-28.md`).

## What the evidence says
- First loop: 96 designs, then the stop rule fired. Optimiser vs QPROP at the top 3: median power gap 14%, max thrust gap 21% (limit 15%), and one design 52% off on power.
- Validation report 2: thrust is under-predicted more as the propeller gets bigger (about -12% at 9 in, -24% to -26% at 14-19 in). Power error moves the same way for the referee.
- The two fitted constants (KS 0.75, KD 2.56) were fitted on small 9-14 in propellers that run at low Reynolds number (chord Re about 3e4 to 1.5e5). The target is 2 m at much higher Re. Constants that stand in for low-Re physics will be wrong at high Re. That is a hypothesis that fits the size trend; it is not proven.

## What changes
Only the optimiser's section model, in `src/proploop/model/polar.py` (unlocked), as **model version 3**. No locked file changes, no spec change, no tolerance change.

**Step A (primary, no free parameters).** Replace the parametric polar and its two constants by lookup of lift and drag from the existing XFOIL tables (`referee/data/polars.json`, read only), interpolated in angle of attack and Reynolds number, with KS and KD back at 1.0. If a section family or Re range is missing from the tables, the code falls back to the current polar and flags the design as outside range (no silent mixing).
- Why this first: it adds no fitted constant, so it cannot overfit, and it uses data the referee already depends on.
- Risk: XFOIL is least reliable at low Re, where the open data sits. If Step A fits the small props badly, that is a result to report, not something to patch with a constant.

**Step B (only if Step A fails the criteria below).** One Reynolds-dependent form, fixed before fitting: lift-slope factor and drag scale each move smoothly between a low-Re value and a high-Re value (about 4 parameters in all), fitted on the open data. This is the "more than two constants" option report 2 named. It needs a second proposal first, because it adds fitted parameters.

## Pre-registered criteria (set now, before any run)
1. All pass criteria in `spec/validation-cases.json` stay exactly as they are, for the same cases (V1 to V6). No tolerance changes.
2. Added as a reported diagnostic, not a new pass rule: signed median thrust and power error per size bin (9, 10, 11 in; 14, 17, 19 in). Step A counts as removing the size trend if the thrust error is within 10% of zero in every bin that has data, with the thin large-prop bins labelled as thin.
3. The open data is used to check Step A (and to fit Step B). Held-out data (14 in and above, Caradonna-Tung 12 deg) is read **once for version 3**, as the rules allow for a new model version. Version 2's held-out results stay on record and are not re-opened.
4. A pass means: criteria 1 and 2 met on open data, then held-out read once. A fail is logged with its reason and Step B is proposed, not improvised.
5. Cross-check: rerun the same QPROP comparison on the first loop's top 3 designs. The loop's own stop rule (gap limit 15%) is not loosened.

## What it must not do
Tune on held-out data; add a constant to rescue a poor fit; hide a bad size trend; change a tolerance after seeing results; change the referee or any locked file.

## Cost and effort
Code: a polar lookup with interpolation and a speed check (the optimiser runs thousands of evaluations per batch, so lookups must stay fast; tables are tiny). Compute: validation takes about 4 minutes of one niced core on the Air. Nothing runs against SkyLink's priority or outside the window.

## Data gap, honestly
Large-prop evidence is thin: four held-out UIUC props (14-19 in) and Caradonna-Tung. There is no measured 2 m propeller in the sources. Even a pass leaves absolute power at 2 m **unvalidated**; version 3 would only remove a known size-dependent bias. A better large-prop reference (cleaner Caradonna-Tung appendix, a second rotor with thrust and power at 1-2 m) is the real fix and would need new downloads, each needing Martin's yes.

## Decision for Martin
Approve Step A as written (recommended), run the open-data validation, read held-out once, report. If it fails, Step B comes back as its own proposal. After approval nothing else needs you: no lock re-run, because no locked file changes.
