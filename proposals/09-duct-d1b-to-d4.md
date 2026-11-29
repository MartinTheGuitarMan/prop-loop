# 09 Duct plan, steps D1b to D4: what each step needs, and one thing proposal 07 left out

TLDR: proposal 07's steps D2 to D4 cannot run as written, because neither the optimiser nor the referee can yet model a rotor inside a duct and the referee cannot judge a duct design at all, so this proposes finishing D1 first, then a duct-aware optimiser step that is ranked against the open rotor on the same model with a margin larger than the model's known error, and each step comes back to Martin; nothing is built or run until he says yes.

Status: **PROPOSED, waiting for Martin's yes.** Written 2026-11-28 after "Yes, duct next". Builds on `07-duct-test.md` and `docs/duct-validation-d1.md`.

## What proposal 07 left out
- `src/proploop/model/duct.py` is momentum theory only (area ratio, thrust split, ideal power). The blade-element model (`bemt.py`) has no duct inflow, and the locked referee (`referee/vortex.py`, vortex wake) has no duct at all. So "turn the duct variables on" (D2) would let the loop search designs that nothing can evaluate.
- The independent cross-check (QPROP) is open-rotor only. A ducted design would have **no independent judge**, so the loop's stop rule (optimiser vs QPROP, 15%) cannot apply to it.
- D1 is only partly passed: the 15% check against measured ducted-fan data was not possible from text (`docs/duct-validation-d1.md`).

## The steps

**D1b: finish the D1 check (read the figures).** Digitise the measured hover curves from the figures (Abrego and Bulaga Fig. 4; Pereira Figs. 3.x), state the reading error (a few percent), and compare `duct.py` plus the open-rotor BEMT against them. Criterion unchanged from proposal 07: thrust and power within 15% on the open data, held-out read once. Pass: continue to D2. Fail: the duct plan stops and is reported. No new downloads (the PDFs are in `data/raw/`). Effort: a data-reading step, no loop run, no lock change.

**D2: duct-aware optimiser (unlocked code only).** Add a ducted mode to the optimiser: the rotor inflow comes from the duct momentum model (thrust split between rotor and duct, expansion ratio, tip-gap loss factor), and the variables `duct_on`, length, diffuser angle, lip radius, tip gap exist **in the optimiser's own design space only**. The locked spec stays untouched at this point, so no lock re-run. A ducted design counts toward R2 and R12 (outer diameter and length incl. the duct). Tests: momentum identity, the Pereira table (already passing), and a planted-error test (a duct that "violates" momentum must be caught).

**D3: a comparison, not a loop result.** Run the same short search twice on the same model version 2 (open rotor, ducted), same budget, same window (08:00 to 16:00), SkyLink first. Pre-registered decision rule, fixed now:
- The duct is "worth continuing" only if its best electrical power at 1,000 N is **at most 85% of the open rotor's best**, in the same model. Reason: the optimiser is known to be 15 to 25% off against QPROP/referee for open rotors, so a smaller difference cannot be told from model error.
- Reported as **unjudged ranking**: no referee or QPROP check exists for ducted designs. It is not a feasibility claim.
- If the duct is worth continuing, the next step is not "build it" but a proposal for a duct-capable referee (a locked-file change, your lock re-run).
- If not, the duct line stops, logged with the numbers.

**D4: mass and length check (precondition P).** Only after D3 says "worth continuing". Rough CFRP duct mass (my estimate about 8 kg) against the 60 kg budget (R4) and the 1.2 m length (R12), with the mass model as it stands, stated as an estimate.

## What it must not do
Change the 85% rule or the 15% tolerance after seeing results; call a ducted design feasible; treat an unjudged ranking as a result; edit the referee or the spec in D1b to D3; skip a gate. Crosswind (R10, R11) is still not modelled and could undo a duct win, as proposal 07 already says.

## Cost
D1b: about an hour of reading and a few minutes of compute. D2: code and tests on the Air, no compute worth noting. D3: two short loops in the window. Nothing runs against SkyLink or outside the window.

## Decision for Martin
Approve **D1b only** (recommended). D2, D3 and D4 each come back as their own approval. If D1b fails, the plan stops there.

## Result of D1b (2026-11-28): NOT TESTABLE with the data in hand
See `docs/duct-validation-d1b.md`. No blade geometry for the Abrego fan, Pereira is below the model's Reynolds range, and the figure of merit derived from the read-off curves (about 62%) differs from the paper's stated about 50%. Neither a pass nor a fail; D2 to D4 wait for Martin's choice of option (accept as ranking only, stop, or get better data).

## Results of D1c and D1d (2026-11-28)
- D1c (`docs/duct-validation-d1c.md`): the ducted blade-element model on the NASA 4 ft fan is within 10% at the two light blade angles and 11 to 22% high at the two heavy ones. **Fails** the 15% criterion.
- D1d (`docs/duct-validation-d1d.md`): the NASA 7 ft ducted propeller gives a measured static figure of merit of about 0.8 (peak 0.81) on the exit-area basis; the model is optimistic by 5 to 15%. Proposed: cap the modelled duct figure of merit at 0.81 in D3 instead of retuning. Waiting for Martin.

## Result of D2 and D3 (2026-11-28): the 85% rule is met
Duct 11.4 kW against open 16.3 kW (ratio 0.70; seeds 2 and 3: 0.72 and 0.66), unjudged ranking under the 0.81 cap. The duct is under 12 kW only if its real figure of merit is at least about 0.77. See `docs/duct-d3-result.md`. D4 and the referee question wait for Martin.

## Result of D4 (2026-11-28)
Mass about 50 kg (limit 60) and length 0.8 m (limit 1.2) for the best ducted design: precondition P passes. But the motor does not fit in that design's hub; with the hub made big enough the duct needs 11.5 to 11.7 kW, under 12 kW only if its real figure of merit is at least about 0.78. See `docs/duct-d4-result.md`.

## Duct line PARKED (2026-11-29, Martin: "Park it")
The duct-capable referee (proposal 11) failed its own E1 identity and is parked; see `docs/duct-e1-result.md`. The duct stays an unjudged ranking, not a feasibility claim.
