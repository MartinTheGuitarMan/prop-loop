# Duct model, step D1d: the 7-foot NASA ducted propeller, figure of merit at the target scale

TLDR: the 7-foot (2.13 m) X-22A ducted propeller reaches a measured static figure of merit of about 80% across blade angles 19 to 34 degrees (peak 81%), the same as the 4-foot fan's 78%, and my formula and my figure reading reproduce the report's own curve within 5% at the three angles I could read cleanly, so real ducts at 1 to 2 m do reach about 0.8 of the ideal duct and the blade-element model, which predicts 0.85 to 0.91 for the 4-foot fan, is optimistic by 5 to 15%; I propose capping the modelled duct figure of merit at 0.81 for the duct comparison instead of retuning the model.

2026-11-28. Approved by Martin ("Check the 7-foot data"). No code run, no loop run, no locked file touched. Source: NASA TN D-4142 (`data/raw/13/19670025554.pdf`), Table I, Fig. 4 and Fig. 10(a) read from rendered pages.

## What was checked
- Figure of merit on the net exit area: FM = CT^1.5 x d / (2 sqrt(Ae) CP), with d = 7 ft and net exit area Ae = 44.08 ft2 (factor 0.527). This is the duct ideal, T^1.5 / (2 sqrt(rho Ae)).
- Static (J = 0) CT and CP read from Fig. 4 (reading error about plus or minus 0.02):

| Blade angle (3/4 radius) | CT | CP | FM from my reading | FM in the report (Fig. 10a) |
|---|---|---|---|---|
| 14 deg | 0.20 | 0.075 | 63% | about 66% |
| 19 deg | 0.31 | 0.12 | 76% | about 79% |
| 29 deg | 0.54 | 0.26 | 80% | about 80.5% |

  The 34 and 39 deg curves were too crowded to read cleanly and are left out. Within 5% at all three: the formula and reading method are right.
- Report plateau: FM about 80% from 19 to 34 deg, peak 81% near 22 deg, falling to 30% at 49 deg (stall). Propulsive efficiency 74%. Same scale class as the 2 m target, 3 blades, tip clearance 0.47% of diameter, exit expansion about 1.17 on net areas.

## What it says about the model
- Real ducts at 1.2 and 2.1 m reach FM 0.78 to 0.81 at their best; the model predicted 0.80, 0.85, 0.91, 0.91 for the 4-foot fan (D1c), so it is optimistic by 5% at light loading and 15% at heavy loading.
- A blade-element check on the 7-foot rotor is not possible: only activity factor 504 and a design lift coefficient are given, no chord or twist.
- Scale: the 4-foot and 7-foot results agree (0.78 and 0.81), so there is no sign that FM falls at the larger size.

## Proposed use (needs Martin's yes)
Instead of retuning the model: in the duct comparison (D3), cap the ducted rotor's figure of merit at **0.81** (the best measured, on the exit-area basis), and keep the open rotor at the model's value capped at the same measured level for open rotors (not measured here; the open-rotor model error is already known from the first loop). Fixed now, not after results. A duct then counts as worth continuing only if it beats the open rotor by the 85% rule of proposal 09 under these caps. This makes the optimism visible rather than hidden and needs no new fitted constant.

## Honest limits
Static hover only; reading error 4 to 10%; a good, dedicated design (X-22A) versus a first-pass optimiser design; no crosswind; duct mass and length (R4, R12) not counted.
