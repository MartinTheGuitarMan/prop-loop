# 07 Duct test: staged, early, with a clear stop at each step

TLDR: the physics says an open rotor inside 2.0 m would need to be 95% efficient to meet the 12 kW limit, while a duct needs only about 70-75%, so this proposes testing a duct now in small gated steps instead of waiting for the full trigger, because the evidence points that way; nothing is built or run until Martin says yes.

Status: **PROPOSED, waiting for Martin's yes.** Written 2026-11-28 at Martin's request ("Yes, write the duct proposal"). Builds on the duct trigger in `01-model-plan.md` section 9 and Martin's rule "duct off at first. We go with evidence. If indicators suggests it we test it".

## Where the pre-registered trigger stands (honest)
The rule is: T1 true AND (T3 or T4) true AND precondition P holds. Today:
| Indicator | Status |
|---|---|
| T1 (best feasible open design needs more than 12.6 kW, referee-checked) | **Not formally measured.** The first loop ran one batch, stopped on the QPROP gap, and found no design that meets R2, R4, R5, R6, R9, R12 (R4, R5, R6, R12 are not even evaluated yet). The referee cannot be the final judge yet. |
| T2 (momentum ceiling, context only) | **True on paper:** ideal open power at 2.0 m is 11.4 kW, so an open rotor needs 95% overall efficiency (threshold 90%). |
| T3 (tip Mach binds) | **No evidence yet.** In the first batch the best designs sit at tip Mach 0.14-0.20, far below 0.33. One batch is not a result. |
| T4 (noise binds) | Not evaluated (no noise model yet). |
| P (mass room for a duct) | Not evaluated (no mass model yet). |
So by the letter of the rule **the trigger has not fired**, and I may not change thresholds after seeing results. What I can do is propose that Martin accepts T2 as the "indicator" he asked for, and permits a **bounded early duct test**, with the trigger checks still run as the loop matures. That choice is his.

## Evidence that a duct is worth testing (analytic, no model run)
Ideal hover power at 1,000 N, sea-level air, from momentum theory (ideal duct = ideal open / sqrt(2) at equal exit area):
| Disc diameter | Open ideal | Duct ideal | Efficiency needed for 12 kW: open | duct |
|---|---|---|---|---|
| 2.0 m | 11.4 kW | 8.1 kW | 95% | 67% |
| 1.9 m (duct wall and lip inside the 2.0 m envelope) | 12.0 kW | 8.5 kW | 100% | 71% |
| 1.8 m | 12.7 kW | 9.0 kW | 106% | 75% |
The open rotor is out of reach at any real efficiency (rotor 70-80% of ideal, motor and controller a few percent more). A duct at 1.9 m needs about 71% overall, which is about what a good open rotor plus a good motor achieves. So a duct is the only route on paper to R3. These are ideals: tip-gap loss, duct drag, diffuser separation and the extra mass are not in them, and some of them eat the gain. A real duct may not close the gap. That is exactly what the test is for.

## The staged plan
**D1: build the duct model (Stage 1 only).** Add to the optimiser (unlocked code, `src/proploop/model/`) a momentum duct model with area ratio, thrust split between rotor and duct, tip-gap loss. Fixed before running: **must reproduce the published ducted-fan hover data in `data/raw/` (Pereira 2008; Abrego and Bulaga, NASA Ames) to within 15% on thrust and power, and the momentum identity (ideal duct = open / sqrt(2)) to 1e-6.** The data is micro-scale and one mid-size fan, so a pass says the model is plausible, not that it is right at 2 m. Open data only for any fitting; held-out parts read once. No search runs.
**D2: spec change.** Duct variables (`duct_on`, length, diffuser angle, lip radius, wall thickness, tip gap) and bounds exist in `spec/design-variables.md` as parked entries. Turning them on is a locked-file change: I write the exact edit, Martin approves, Martin re-runs `scripts/install-lock.sh`. R2 and R12 count the duct inside 2.0 m and 1.2 m.
**D3: a short duct loop.** Same runner, same stop rules (QPROP/XROTOR cross-check on the top designs, gap limit 15%), same 08:00-16:00 window, SkyLink priority. Question it answers: does any duct design get electrical power at 1,000 N below the best open design, and below 12 kW, before mass is counted? Open and duct designs are compared on the same footing.
**D4: duct mass check (precondition P).** Rough CFRP duct mass (my estimate was about 8 kg) against the 60 kg budget, with the mass model, before any claim of feasibility.

## What it must not do
Change any trigger threshold or tolerance after seeing results; report a duct as feasible before D4; use unvalidated duct numbers for anything but ranking; skip a gate. A fail at D1 (model does not reproduce the published data) stops the plan and is reported.

## Open risk
Crosswind (R10, R11) hurts ducts most, and the first loops do not model it. A duct that looks good in hover may fail at 5 m/s side wind. D3 ranks hover only; the crosswind model is a later stage and could undo a duct win. Stated now so it is not a surprise.

## Decision for Martin
Approve D1 (build and validate the duct model, no loop, no lock change)? Recommended. D2 to D4 each come back to you as their own step. If you would rather wait until the open-rotor loop has produced a trigger result, that is a valid answer too, but the loop cannot produce a feasible open design on the numbers above.
