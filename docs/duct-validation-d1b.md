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

## Addendum 2026-11-28 (evening): more data found and downloaded, with Martin's yes ("Hunt for more data", "Yes, download both")
Two NASA reports, rows 13a and 13b in `docs/sources-manifest.md`. Text layers read with a macOS built-in tool; figures not yet read.

| | NASA TN D-3122 (Mort 1965), `19660002851.pdf` | NASA TN D-4142 (Gamse and Mort 1967), `19670025554.pdf` |
|---|---|---|
| Fan | 4 ft (1.22 m), 7 stators, inlet guide vanes, fixed pitch, tip clearance about 0.5% | **7 ft (2.13 m)**, 3 blades, X-22A duct, tip clearance 0.4 in (0.47% D) |
| Duct | inside diameter 4 ft, exit diameter 4 ft 6.3 in (sigma about 1.27 on diameters), chord 2 ft 9 in, exit area 14.9 ft2 | inside diameter about 84.8 in, exit diameter 93.3 in, net exit/propeller area about 1.165, chord 49 in |
| Blade geometry | **plan-form curves in a figure** (chord distribution; section data to be read) | only **total activity factor 504 and design CL 0.43** in text; no chord/twist table |
| Hover data | CT and CP versus advance ratio and blade angle (figures 4 and 5), FM about 78% for blade angles 11 to 20 deg | CT and CP versus J and blade angle (figure 4), **FM up to 81%**, propulsive efficiency 74% |
| Figure of merit basis | stated on exit area (net exit area in D-4142) | net exit area |

What this changes:
- **A usable check exists in principle**: D-3122 has geometry (in figures) and hover curves at 1.22 m, near the scale of interest, and D-4142 has the same at 2.13 m but with thin blade geometry (only activity factor and design lift coefficient), so it supports a figure-of-merit and duct-split check, not a blade-element one.
- **Correction to the Abrego figure-of-merit line above (found while doing D1c):** the duct ideal power is T^1.5 / (2 sqrt(rho x exit area)), not the open-rotor T^1.5 / sqrt(2 rho A). On the exit-area basis the Abrego near-hover figure of merit from the read-off CT 0.16 and CP 0.082 is about **0.41 to 0.42** (sigma 1.10 to 1.16), not 62%; the paper states about 50%. The gap is still about 20%, now the other way, and still unexplained (the CP reading is the likely source). The same formula applied to the NASA D-3122 curves gives 0.75 to 0.79 against that report's own stated 78%, so the formula and the reading method are right.
- Done as D1c (approved): see `docs/duct-validation-d1c.md`.
