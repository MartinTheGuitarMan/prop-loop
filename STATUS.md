# Propulsor loop report 2026-11-27

**State:** waiting at gate

## Progress
Calibration pass done: optimiser passes open power, C-T 8 deg and held-out C-T 12 deg, fails open thrust (15.6%) and held-out V3; referee v2 keeps the momentum limit (FM 0.9975) but fails accuracy. Held-out read once. No search run.

## Blockers
- Validation still not passed (report 2): error grows with propeller size, likely Reynolds-number effects.
- Referee v2 is only staged: referee/vortex.py needs replacing and a re-lock.

## Needs Martin
- Approve proposals 03 and 04, then re-lock: cd ~/Code/prop-loop && scripts/install-lock.sh (after I copy the staged file in). Recommendation: yes.
- Allow a Reynolds-dependent correction proposal with larger-prop data? Recommendation: yes, else accept v2 for ranking only.

## Next
After approval: move the staged referee into place, Martin re-locks, I re-run validation to confirm the numbers. No search before he accepts the validation.
