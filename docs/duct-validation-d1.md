# Duct model, step D1: what was built and what the published data can and cannot check

TLDR: the duct momentum model is built and reproduces the published momentum table exactly, but the real-world accuracy of the duct at 2 m cannot be checked to 15% with the data in hand, because the measured hover curves are in figures, not text, so D1 is only partly passed and Martin decides how to proceed; the rough 2 m number says a duct saves about a quarter of the power but leaves only a thin margin under 12 kW.

2026-11-28. Approved by Martin ("Yes, approve D1"). Code: `src/proploop/model/duct.py` (unlocked, not used by the loop), tests `tests/test_duct.py` (5 pass). Held-out and locked files: none touched. No loop run.

## Pre-registered criteria (proposals/07) and results
| Criterion | Result |
|---|---|
| Momentum identity, ideal duct = open / sqrt(2) at equal exit area, 1e-6 | **PASS** (tested, sigma = 1) |
| Reproduce a published ducted-rotor momentum/thrust-split table | **PASS**: Pereira (2008) Table 2.2, all five models, thrust fraction, thrust ratio and power ratio, within the table's rounding |
| Reproduce published ducted-fan measured hover data to 15% on thrust and power | **NOT TESTED, not possible from the text.** The measured curves (CT and CP against advance ratio, Abrego and Bulaga Fig. 4; Pereira Figs. 3.x) are in figures. The text gives only: Abrego near-hover CT 0.16 (J 0.05-0.10), FM about 50% (the paper's FM formula is garbled in the extracted text, so I cannot tell what disc area it uses); Pereira best measured shroud: -62% power at the same thrust. |

## What the text-level comparisons show
- **Pereira, MAV scale (Re about 20,000):** momentum theory predicts power reductions of 36% to 45% for these shrouds (D10-L50 sigma 1.22: 36%, D10: 38%, D20: 45%). The best measured was 62% at the same thrust. The model under-predicts the duct benefit at that scale because the shroud also reduces non-ideal rotor loss at low Reynolds number. That is the opposite error direction from what matters at 2 m (Re about 1e6), where the benefit is probably closer to the ideal or smaller. Not usable to calibrate a 2 m model.
- **Abrego and Bulaga, 38 in fan:** geometry from Table 1 gives sigma 1.10 to 1.16 (expansion angle 6 deg, read as half or included angle). The ideal duct would improve FM by a factor of about 1.5. The measured FM is about 50%, so this poorly optimised, fixed-pitch fan with uneven tip clearance (0.07% to 2.4% of diameter) realised far less than the ideal duct gain. Real ducts do not come close to the ideal.

## The 2 m number (hand estimate, UNVERIFIED)
Rotor annulus from a 1.9 m disc with hub ratio 0.2, thrust 1,000 N, motor and controller 93%, rotor figure of merit 0.75 to 0.85, duct drag and tip-gap loss not included:
| sigma | electrical power at FM 0.75 | at FM 0.85 |
|---|---|---|
| 1.0 (cylindrical) | 12.4 kW | 11.0 kW |
| 1.1 | 11.8 kW | 10.4 kW |
| 1.2 | 11.3 kW | 10.0 kW |
Open rotor at 2.0 m for comparison: about 16.3 kW at FM 0.75. So a duct could save roughly a quarter, but the margin under 12 kW is thin, depends on a good rotor (FM 0.75 or more inside the duct), and the duct mass (rough 8 kg) and crosswind are not counted.

## Honest verdict for D1
Partly passed: the formulas are right; real-world accuracy at 2 m is not established and cannot be from text. To finish the pre-registered 15% check I would need to digitise the measured curves from the figures (Abrego Fig. 4, Pereira Figs. 3.x), which is a data-reading step of its own, with its own error (a few percent), and I would state that error. The non-ideal factors in `duct.py` (diffuser loss, tip-gap loss) are hand-set trends from the sign and size of Pereira Table 3.2, not fitted and not validated.
