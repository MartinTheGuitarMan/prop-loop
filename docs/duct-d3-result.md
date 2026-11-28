# Duct comparison D3: open rotor against ducted rotor, same model, 0.81 cap (UNJUDGED RANKING)

TLDR: in the same optimiser model with the figure of merit capped at the measured 0.81, the best ducted design needs 11.4 kW electrical at 1,000 N against 16.3 kW for the best open rotor, 70% of it, so the 85% rule is met and the duct is worth continuing; but the duct only gets under the 12 kW limit if its real figure of merit is at least about 0.77, the NASA ducts measured 0.78 to 0.81, so the margin is thin and nothing here is a feasibility claim.

2026-11-28. Approved by Martin ("Yes, with the cap"). Code: `src/proploop/loop/duct_compare.py`, `scripts/run_duct_d3.py` (unlocked; locked spec and referee untouched; tests `tests/test_duct_compare.py`), committed with all rules **before** the first run. Result: `data/validation/duct-d3.json`. Ran at about 21:00, outside the 08:00 to 16:00 window, on the Air, about 4 seconds of one niced core; SkyLink runs on the Mini and was not affected.

## Fixed before the run
Model version 2 unchanged; same trim to 1,000 N, same electrical chain (inverter 0.97, motor 0.95 placeholder), tip Mach limit 0.35. Same budget and seed: 48 Latin-hypercube points then 6 CMA-ES generations of 24 (192 evaluations each), seed 1. Ducted variables: the 13 rotor variables plus expansion ratio sigma 1.0 to 1.5; rotor diameter clipped so that the exit diameter plus 0.05 m wall and lip on each side stays inside 2.0 m. Cap: shaft power never below ideal / 0.81 (exit-area ideal for the duct, rotor-disc ideal for the open rotor). Rule: duct worth continuing only if its best electrical power is at most 85% of the open rotor's.

## Result (seed 1, the pre-registered run)
| | Open rotor | Ducted rotor |
|---|---|---|
| Best electrical power at 1,000 N | 16.26 kW | **11.44 kW** |
| Rotor diameter | 2.00 m (on its bound) | 1.76 m, outer 2.00 m |
| Sigma | none | 1.17 |
| Blades, tip speed | 7, 69 m/s (Mach 0.20) | 6, 59 m/s (Mach 0.17) |
| Under 12 kW | no | **yes (by 0.56 kW)** |
| Cap binding | no (model figure of merit about 0.76) | yes (4 of the top 10) |

Ratio duct over open: **0.704**. Rule (at most 0.85): **met**.

## Diagnostics (not the pre-registered run, labelled as such)
Seeds 2 and 3, same budget: ratio 0.715 and 0.660; ducted best 11.7 and 11.5 kW, open 16.4 and 17.5 kW. Same conclusion on all three seeds. Not tuned, nothing re-run to improve a number.

## What decides it, and what it does not include
- The duct's whole advantage rests on its figure of merit. Duct shaft power 10.55 kW under the cap; the 12 kW electrical limit is reached at shaft power 11.06 kW, i.e. at a figure of merit of **0.77**. Measured NASA ducts: 0.78 (4 ft) to 0.81 (7 ft) at their best. A first-pass design may well sit lower: **the margin under 12 kW is thin and could vanish**.
- Part of the 30% gap is the cap itself (duct at 0.81, open model at 0.76); at an equal 0.76 the ratio would be about 0.75, still under 0.85.
- Not counted: duct mass (about 8 kg by my earlier rough estimate, against the 60 kg budget R4), axial length R12, crosswind R10 and R11 (ducts suffer most), tip-gap and diffuser losses beyond what the NASA figure of merit already contains, the placeholder motor chain, and any check by the referee or QPROP (none exists for ducted designs; the stop rule's 15% cross-check could not run).
- The open rotor design sits on its 2.0 m bound; the optimiser says the open rotor wants more diameter than allowed, which is the same conclusion as the first loop.

## What it means
By the rule fixed in advance the duct line continues. The next steps proposal 09 names are D4 (mass and length check, rough) and, because the duct has no independent judge, a proposal for a duct-capable referee (a locked-file change; your lock re-run). Neither has been started.
