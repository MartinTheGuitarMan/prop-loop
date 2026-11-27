# 01 Model and experiment plan (Document gate)

Status: **points 1-4 APPROVED by Martin, 2026-11-27** ("Yes, approve 1 to 4": plan and Stage 1/2 split; validation tolerances as written; external check = open propeller code plus published data now, CFD on the finalist only; permission in principle to download reference codes and public datasets, each download still stated with filename, source and size first). **Point 5 (variable list and bounds) NOT approved yet**; draft in `spec/design-variables.draft.md`. No model has been built or run. Builds on the approved decisions in `00-ambiguities.md` (no duct by default, duct is a search option, crosswind later, external referee check).

## 1. Shape: first loops, then deeper evaluation
- **Stage 1, first loops (cheap, coarse, no LLM):** a fast model evaluates ~10^5-10^6 designs per day on one niced core. Output: a ranked list and the binding constraint per architecture. Models are deliberately simple and flagged UNVERIFIED.
- **Stage 2, deeper evaluation (higher fidelity, few designs):** the ~5-10 survivors, plus any design Stage 1 is suspicious of. Output: referee numbers, robustness (probability of meeting R1 and R3), crosswind (speed and direction, per decision A4), then finalists for CFD/FEA and CAD (section 9).
- Stage 1 never self-promotes: survivors are chosen by the referee's score, not the optimiser's.

## 2. Architectures
**First loops: open rotor only, duct fixed OFF** (Martin, 2026-11-27: "duct off at first. We go with evidence. If indicators suggests it we test it"). The duct switch exists in the design record but is held at 0 and the duct dimensions are not search variables. A duct is turned on only through the duct trigger in section 9, with Martin's yes. When on it is counted inside the 2.0 m and 1.2 m (R2, R12). Contra-rotating and multi-rotor are added as architecture flags after the baseline passes validation. Hand estimate to be tested, not a result: open rotor at 2 m needs ~11.4 kW ideal, so with real blade efficiency (FM 0.75-0.85), motor and inverter it lands near 15-17 kW electrical, i.e. R3 binds. Whether a duct would close this is answered by evidence from the open-rotor loops (section 9), not assumed.

## 3. Models
| Part | Stage 1 (optimiser) | Stage 2 / referee |
|---|---|---|
| Aerodynamics | momentum + blade-element (BEMT), tip loss, a fixed airfoil family with tabulated polars; duct via momentum with area ratio, thrust split and tip-gap loss | independent lifting-line/vortex-wake code with its own polars; duct with a panel/vortex-ring model; CFD (steady MRF) for finalists only |
| Structure | rotating beam, centrifugal and thrust loads, material knock-downs | beam finite elements with centrifugal stiffening, modal analysis, Campbell diagram (R5); FEA for finalists |
| Mass | regression for motor and gearing (from catalogue data points), computed for blades, hub, duct, struts | same sources, catalogue entry per part (R7) |
| Noise | empirical rotor model (Gutin-type loading and thickness tones plus broadband estimate) | second empirical model; uncertainty +/-5 dB reported, never "verified" |
| Robustness | none | Monte Carlo on drag, tip clearance, efficiencies, material properties; crosswind as inflow angle and speed |

Design variables (draft with bounds in `spec/design-variables.draft.md`): diameter, hub ratio, blade count, chord and twist (few control points each), airfoil, rpm, drive (direct or gear ratio), motor choice from the catalogue list, material, struts. The duct switch is fixed at 0 and the duct dimensions are not variables in the first loops.

Search: random/Latin-hypercube start, then an evolutionary or CMA-ES style optimiser in Python; checkpoint after every batch; every design goes in the SQLite log; designs on a bound or outside a validated range are flagged.

## 4. Validation cases (must pass before any model change is accepted)
| Case | Pass |
|---|---|
| Momentum theory: ideal power and Figure of Merit <= 1; duct ideal = open ideal / sqrt(2) at equal exit area | exact to 1e-6 |
| Analytic cantilever: tip deflection, first natural frequency, Southwell centrifugal stiffening | within 0.5% |
| Published rotor measurements (hover rotor with tip-pressure data, Caradonna-Tung type) | thrust and power within 10% |
| Published propeller static thrust data (UIUC propeller data site) | within 10%, in the data's Re/Mach range |
| Published ducted-fan hover data (shrouded rotor thesis-class data) | within 15% |
| Atlas human-powered helicopter | rough sanity only, no pass/fail |
Sources are fetched in the Discover step and recorded with a snapshot; downloads need Martin's yes. Tolerances are my proposal, pre-registered here before any result exists.

## 5. Held-out data
Part of each published dataset is locked away in `referee/data/` and never used for tuning or by the optimiser (rule: split by geometry or collective setting, not by random row). Model constants may be calibrated on the open part only. The held-out part is read once per model version and its error goes in the log.

## 6. Referee and external check
- Referee = the Stage 2 column above: a different method, written from published formulas, tested against the cases, then locked (hash lock). **Martin sees the referee design (a separate one-page `02-referee-design.md`) before it is used.** Trust metric = referee vs optimiser gap; stop optimising above 15% (section 11).
- **External check options (Martin wants one, pick 1-2):**
  1. **Established open code:** run the referee and optimiser on ~10 reference cases through an open propeller/rotor code (QPROP, XROTOR or similar; download needs your OK) and compare. Cheap, independent of me.
  2. **Published measured data as truth:** the held-out sets in section 5 define the score; any claim at the 2 m scale is flagged extrapolated, since measured data at that size is scarce. Free, but only validates the range of the data.
  3. **A different model run:** a blind re-implementation by another model from the spec only (not my code), or CFD on the finalist. Catches shared blind spots; CFD costs real compute (night, after SkyLink).
- My recommendation: 1 plus 2 now, 3 (CFD) for the finalist only.

## 7. Compute and limits
Stage 1: seconds per day per core, nice, only when `proploop preflight` says idle, inside 08:00-16:00. Stage 2: minutes per design, same rules. CFD/FEA: hours; only with your OK and a night slot. Agent sessions: max 2 per day, 60 turns each. Stop rules from section 11 apply unchanged.

## 8. Needs approval before any baseline run or optimisation
1. This plan and the Stage 1/Stage 2 split. Recommendation: approve.
2. Design variable list and bounds (I will put the draft in `spec/` for you to read, then you lock it with the install script).
3. Validation tolerances in section 4. Recommendation: approve as written.
4. The external-check choice (section 6). Recommendation: options 1 and 2 now.
5. Permission to download the reference codes and public datasets (named files and sizes before each download).
Separately, after approval of 1-5: `02-referee-design.md` for your review before the referee is used.

## 9. Duct trigger (pre-registered 2026-11-27, before any result exists)
Rule: **a duct test is proposed only if indicator T1 is true and at least one of T3, T4 is true, and precondition P holds.** T2 is context. Every threshold below was fixed here, before any model run; I may not change it after seeing results, only propose a revision at a gate.

| ID | Indicator | Threshold | Measured by |
|---|---|---|---|
| T1 | Best open-rotor design that meets R2, R4, R5, R6, R9, R12 still needs more than 12 kW electrical at 1,000 N after the plateau rule (< 1% improvement over 5 run days), with margin | referee power > 12.6 kW (12 kW + 5%) | referee; cross-checked with QPROP, difference < 15% |
| T2 | Momentum ceiling: required overall efficiency of an open 2.0 m rotor, ideal power / 12 kW (ideal power from momentum theory, no model run) | > 0.90. Already true on paper: 11.4 / 12 = 0.95 | analytic momentum theory (checked by the validation case) |
| T3 | Tip-speed limit binds: share of the top 10% designs by power that sit at tip Mach >= 0.33 (R9 is 0.35) | >= 50% | optimiser log, confirmed by referee on the top 10 |
| T4 | Noise binds: share of the top 10% designs by power with predicted noise above the R8 limit | predicted > 85 dB(A) in >= 50% (the +/-5 dB uncertainty is reported, not subtracted) | both noise formulations; both must agree |
| P | Mass room for a duct: best open design's R4 mass | <= 52 kg (60 kg minus about 8 kg for a CFRP duct of ~1 m radius and ~0.4 m length, my rough estimate) | mass model, catalogue masses |

Gate: when the rule is met I write `proposals/03-duct-test.md` (duct variables and bounds, validation on the ducted-fan data to 15%, compute cost). **No duct run happens without Martin's yes.** If the trigger never fires, the final report states the open-rotor result and "duct not tested because T1 was not met".
Duct data and references are kept for that moment in `docs/duct-references.md`.
