# Propulsor loop report 2026-11-27

**State:** waiting at gate

## Progress
Baseline built and validated: FAILS V3 (power under-predicted 11-37%) and V4 (Caradonna-Tung thrust over-predicted 24-56%), passes V2 and the momentum formulas. Held-out read once. No search run.

## Blockers
- Validation not passed, so no model change or search is justified (plan rule).
- Hash lock not installed yet; preflight exits 11 until Martin installs it.

## Needs Martin
- Calibrate on the open set only, then re-validate with a new held-out read? Recommendation: yes (docs/validation-report-1.md).
- Install the lock: cd ~/Code/prop-loop && scripts/install-lock.sh

## Next
After Martin's decision: one-page calibration proposal, new model version, re-run validation. Then mass/motor/noise models. No search before he sees the new report.
