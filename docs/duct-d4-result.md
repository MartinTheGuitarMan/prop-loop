# Duct step D4: rough mass and length of the best ducted design

TLDR: a hand estimate puts the best ducted design from D3 at about 50 kg with a 30% contingency against the 60 kg limit, and about 0.8 m long against 1.2 m, so the mass and length precondition passes with room to spare; but the motor does not fit in that design's hub, and when the hub is made big enough the duct's power rises to 11.5 to 11.7 kW, so it clears the 12 kW limit by only about 0.3 to 0.5 kW, which needs a real figure of merit of about 0.78, right at the lowest measured value.

2026-11-28. Approved by Martin ("Yes, start D4"). Code: `scripts/duct_d4_mass.py` (result `data/validation/duct-d4.json`), `scripts/duct_d4_hubcheck.py` (diagnostic). Both ran on the Mini, niced, after the idle check said not busy, a few seconds each. An **estimate from stated assumptions, not a mass model and not validated.** The pass rule was fixed in the script before computing: rotor + duct + struts + transmission + motor, with +30% contingency on everything except the motor, at most 60 kg (R4), axial length at most 1.2 m (R12).

## Design used
D3 seed-1 best ducted design: rotor diameter 1.76 m, expansion ratio 1.165, 6 blades, hub ratio 0.117, shaft power 10.5 kW at 644 rpm, so hover torque 156 Nm. Direct drive, no transmission.

## Result
| Item | Mass |
|---|---|
| Motor, EMRAX 268 (smallest whose continuous torque, 226 Nm, covers 156 Nm with 15% margin; the 228 gives only 130 Nm) | 22.3 kg |
| 6 CFRP blades | 5.0 kg |
| Hub and motor adapter | 1.5 kg |
| Duct (exit diameter 1.90 m, chord 0.70 m, sandwich shell with lip and stiffening rings) | 10.9 kg |
| 6 struts with fittings | 4.3 kg |
| Non-motor subtotal | 21.6 kg, times 1.30 = 28.1 kg |
| **Total** | **50.4 kg, limit 60 kg: pass** |
| Axial length (duct chord plus 0.10 m fairing tail; motor sits at the rotor plane) | **0.8 m, limit 1.2 m: pass** |

Even with the duct 50% heavier the total stays under 60 kg (about 57 kg). The earlier rough duct figure was 8 kg; this estimate gives 10.9 kg because of a longer chord and stiffening rings.

## What the check found that D3 missed
- **The motor does not fit in the design's hub.** Hub diameter 0.206 m, EMRAX 268 diameter 0.268 m. The optimiser's hub ratio can go down to 0.10 and has no link to the motor.
- **Diagnostic: force the hub to hold the motor** (hub diameter at least 0.30 m, motor plus fairing), same search, same seeds, both open and ducted:

| Seed | Open rotor | Ducted | Ratio | Duct hub ratio |
|---|---|---|---|---|
| 1 | 16.3 kW | 11.54 kW | 0.71 | 0.174 |
| 2 | 16.5 kW | 11.70 kW | 0.71 | 0.235 |
| 3 | 17.5 kW | 11.59 kW | 0.66 | 0.193 |

  The 85% rule still holds. But the duct's margin under 12 kW drops from 0.56 kW to **0.30 to 0.46 kW**. At 11.54 kW the duct needs a real figure of merit of at least about **0.78**: the 4-foot NASA fan measured 0.78, the 7-foot 0.81 at best. **Zero margin against the lowest measured value.**

## Honest limits
Mass inputs are hand-set (laminate thickness, duct areal density, struts); no stress, resonance (R5) or strength (R6) check; the stiffness needed to hold a tip clearance of about 1 cm on a 1.9 m duct is only covered by the 1.45 overhead factor; motor cooling, controller, wiring and the exit vanes and stators the NASA fans carried are not counted; noise (R8) and crosswind (R10, R11) not evaluated; the motor chain (0.97 x 0.95) is still a placeholder.

## What it means
Mass and length are not what blocks the duct. The power margin is. The duct is under 12 kW only if its figure of merit is at least about 0.78, and the best evidence says 0.78 to 0.81 for dedicated NASA designs. The next steps that would change the picture: a duct-capable referee (a locked-file change, your lock re-run) and a better motor and drive model than the 0.97 x 0.95 placeholder. Neither is started.
