# Duct model, step D1b: the measured data can only be checked at momentum level, and it does not close cleanly

TLDR: I read the measured hover curves from the Abrego and Bulaga figures, and the 15% check on the model cannot be finished, because the paper gives no blade geometry (only the tip angle) so no blade-element model of that fan can be built, and the one number I can derive (figure of merit from the read-off CT and CP) is about 62% while the paper states about 50%, a gap I cannot explain from the text; this is neither a pass nor a fail, and Martin decides how to go on.

2026-11-28. Approved by Martin ("Yes, approve D1b", proposal 09). No code changed, no loop run, no locked file touched. Pages rendered with a macOS built-in tool (no download).

## What the paper gives (Abrego and Bulaga, NASA Ames, 38 in ducted fan, Table 1 and Fig. 4)
- Fan: 5 blades, 38 in diameter, hub ratio 0.211, fixed pitch, **blade angle at the tip 14.5 deg**. No chord, twist or airfoil. Tip clearance 0.07% to 2.4% of diameter (uneven, manufacturing defect). Duct: 38 in inner diameter, 25.4% length, 6 deg expansion angle.
- Fig. 4 (axial flow), near-hover cluster at advance ratio J 0.05 to 0.10: CT about 0.16 (the text says so), CP about 0.08 (read from the curve), FM about 50% (text) and 50 to 55% on the curve.
- Reading error: CT plus or minus 0.01 (6%), CP plus or minus 0.005 (6%).

## What can and cannot be checked
| Check | Result |
|---|---|
| Blade-element model of this fan (thrust and power to 15%) | **Impossible.** No chord, twist or airfoil in the paper; inventing them would make the comparison meaningless. |
| Pereira (2008) measured shrouds | **Out of range.** Chord Reynolds number about 20,000, below the 3e4 to 1.5e5 range the optimiser's constants were fitted on (proposal 06 and 08). Already compared at momentum level in D1. |
| Figure of merit from the read-off CT and CP, open-disc basis | CP_ideal = 0.798 x CT^1.5 = 0.051, divided by CP 0.082 gives **FM about 62%**, plus or minus 11% from the reading error (61% to 56% at the low edge, 69% at the high edge). The paper states about 50% (curve 50 to 55%). A gap of 10 to 20%; **unresolved**, it may be the paper's FM definition (the formula in the extracted text is garbled) or the reading. |
| Duct benefit | With sigma about 1.1 (geometry from Table 1), the ideal duct needs 0.67 of the open-rotor ideal power, so a measured 50 to 62% against the open ideal means the fan plus duct realises only about 35 to 40% of the ideal duct. Consistent with a poorly built fan, as D1 already said. It says nothing about a good 2 m duct. |

## Verdict for D1b
**Not a pass, not a fail: the pre-registered 15% check cannot be performed with the data in hand.** The duct formulas are right (D1), and the one derived measured number is within about 20% of the paper's own, but nothing here validates the duct model's prediction at 2 m, or even at 38 in. Held-out data: none read.

## Options for Martin (his call; not decided here)
1. **Accept the limit and go on to D2 and D3 as a ranking only.** The D3 rule (duct at most 85% of the open rotor's power, same model, labelled "unjudged ranking", not a feasibility claim) was written for exactly this: it needs the duct model to be plausible, not accurate. Cost: the result is only as good as an unvalidated duct model.
2. **Stop the duct line here.** Report: the evidence supports a duct on paper (ideal power 29% lower), cannot be tested with the open data, and the first loop's open rotor cannot meet 12 kW at any real efficiency.
3. **Get better data first.** A ducted rotor with published blade geometry and measured hover thrust and power at 0.3 to 2 m scale. Needs a search and new downloads, each with his yes (the two UMD items already named in `docs/duct-references.md` are micro-scale, so probably not enough).
