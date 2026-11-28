# 10 Amendment to the first-loop stop rule: flag the model gap, halt only on a large one, rank within the error band

TLDR: the 15% optimiser-versus-QPROP stop rule halted the loop at batch one because a fast model and a second simple model differ by 14 to 21%, which is normal and already known, so this proposes keeping the gap as a logged flag, halting only above 30%, and claiming a ranking difference only when it is larger than the measured gap, so that the loop can run daily and still say only what the model can support; nothing is changed until Martin says yes.

Status: **PROPOSED, waiting for Martin's yes.** Written 2026-11-28 at Martin's request ("Yes, write the amendment"). Amends stop rule 1 of `05-first-loop.md` (brief section 11). Plain statement: **the new thresholds are chosen after seeing the first loop's result**, which the original pre-registration did not allow; this is an amendment, labelled as one, with its reason, and the old rule and its result stay on record.

## Why
- First loop: 96 designs, then stop rule 1 fired: median power gap 14% and max thrust gap 21% on the top 3 (limit 15%), one design 52% off on power. Report: `reports/loop-2026-11-28.md`.
- Two attempts to shrink the gap by changing the optimiser's section model both failed their own pre-set checks (proposals 06 and 08). Version 2 stays. The gap is a property of fast section models at this Reynolds range, not a bug that the next patch removes.
- A halt on a known, bounded bias gives no information; the loop never gets past batch one. What the model can do is rank, if it says how far apart two designs must be to count.

## What changes
1. **Stop rule 1 becomes a flag, with a higher hard stop.** After each batch the top 3 still go through QPROP and the gaps are logged as before. The loop **continues** when the median power gap is at most 30% and every thrust gap is at most 30% (flag raised above 15%, shown in the daily report). It **halts** above 30% on either measure, as before, and says so. The hard stop is set from the first loop (14% median, 21% max thrust) with room for the known spread; the 52% single-design power gap would have been flagged, and would halt only if the median moved.
2. **Ranking within the error band.** The report states a ranking claim only when two designs differ in electrical power by more than the largest top-3 power gap of the current batch (never less than 15%). Designs inside the band are reported as **indistinguishable**, not ranked. The questions the loop answers (binding requirement, surviving design region, size of the gap, variables on bounds) are unchanged; question 2 now reports the region of all designs within the band of the best, not a single best design.
3. **Everything stays labelled UNVERIFIED and ranking-only.** No feasibility claim; the `aero_feasible` flag keeps its meaning (R1, R2, R3, R9 on the aero model only).
4. **Schedule.** One run per day inside 08:00 to 16:00, as in proposal 05: at most 12 batches and 60 minutes, niced, SkyLink priority, pause flag honoured, hash lock checked (it is current). A daily scheduled task `proploop-daily` runs `proploop loop`, then `proploop report`. No LLM in the loop, unchanged.

## What stays exactly as it is
Stop rule 2 (plateau: less than 1% over 5 run days, or less than 0.5% over 3 batches), stop rule 3 (infeasibility shown), Martin says stop; the gates; the spec and all requirements, including R3 at 12 kW; the model (version 2); validation tolerances for any future model version (10%).

## What it must not do
Change a requirement; claim a design is feasible; loosen the 30% hard stop later without a new amendment; rank designs inside the band; hide the flag in the report.

## What the loop will honestly show, and no target is given up
Martin's comment (2026-11-28): "Too early to give up on some targets." Agreed and written in: **no requirement is changed or dropped, R3 (12 kW) included.** The evidence so far is that R3 is hard: ideal hover power at 1,000 N over 2.0 m is 11.4 kW, so an open rotor needs about 95% overall efficiency (best open design so far 16.3 kW), and a duct is marginal (`docs/duct-d3-result.md`). The loop reports where each requirement stands with the error band attached, as evidence for decisions that stay Martin's; it does not declare any target unreachable.

## Cost and effort
A small change to `src/proploop/loop/runner.py` and `summary.py` (unlocked), tests for the new halt and the band logic, and one scheduled task. No lock re-run, no new data.

## Decision for Martin
Approve as written (recommended). After approval I implement and test, show you the diff, then create the daily task. The duct ducted mode in the runner stays a separate later step.
