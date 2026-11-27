# 03 Optimiser calibration: one lift-slope and one drag constant

Status: **APPLIED after Martin's yes to the calibration pass** ("Yes, run the calibration pass", 2026-11-27); this page was written BEFORE the fit was run. Results are added in the section at the end.

## What changes
Only `src/proploop/model/polar.py` (unlocked): the lift-slope factor (now fixed at 0.95 x 2 pi) becomes `ks x 2 pi`, and every drag value is multiplied by `kd` (now 1.0). Two constants, nothing else. No locked file changes.

## Why
Validation report 1: the optimiser under-predicts power by 21% (signed median) on the open UIUC props while thrust is close (-2%). That points at drag (and a little lift slope). Plan section 5 allows calibration on the open part only.

## Fit design (fixed before running it)
- **Data:** the open set only: 83 UIUC props (9-14 in) x 3 rpm points x (CT, CP) = 498 numbers, plus the 2 open Caradonna-Tung thrust values (8 deg, 1250 and 1750 rpm) = 500 numbers. Degrees of freedom used: 2. Props are correlated within themselves, so the independent information is closer to 85 groups.
- **Objective:** J = 0.5 x mean over props of mean over its points of (ln(CT_model/CT_meas)^2 + ln(CP_model/CP_meas)^2)/2 + 0.5 x mean over the 2 C-T points of ln(CT_model/CT_meas)^2. The two datasets have equal weight, because the target machine is large and high Reynolds number, which the small UIUC props are not.
- **Search:** coarse grid ks 0.60-1.05 (step 0.05), kd 0.5-3.0 (step 0.1), then a finer grid of 0.01 / 0.02 around the best cell. Bounds are physical (ks above 1.05 would exceed thin-airfoil theory; kd below 0.5 has no basis).
- **Not touched:** held-out props (14 in and above), Caradonna-Tung 12 deg, the polars of the referee, tolerances, and every other optimiser constant.

## What it must not do
Fit to the held-out data; add a third constant when the fit is poor; hide a bad fit. If the open-set criteria still fail, that is the result.

## Results
(added below after the run)
