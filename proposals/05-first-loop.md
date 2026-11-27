# 05 First loop: pre-registration (written before any loop result exists)

Status: approved by Martin 2026-11-27 ("Yes, start the first loop", relayed by the Hub session) on these terms: **ranking only, every result UNVERIFIED, best designs cross-checked with QPROP, referee work continues in parallel.** This page is committed before the runner is written or run.

## What this loop is and is not
- Open rotor only, duct off, evaluated by the calibrated optimiser model (BEMT, version 2 constants KS 0.75, KD 2.56). Fast and coarse by design (plan section 1, Stage 1).
- **Plain statement of validity:** the model under-predicts thrust by about 15-25% on mid-size props (report 2), and absolute power at 2 m is **not validated**: the validation data stop at 0.49 m (UIUC) plus one 2.3 m rotor at low loading (Caradonna-Tung). Results are for ranking designs and finding which requirement binds. They are not evidence that any design meets R3.
- Only aerodynamics is modelled. **Mass (R4), resonance (R5), strength (R6), noise (R8), crosswind (R10, R11) and axial length (R12) are not evaluated.** So "feasible" below means "meets R1, R2, R3, R9 on the aero model" and is called `aero_feasible`; it never means a feasible design.

## Questions the loop answers (only these)
1. **Which requirement binds** among R1, R2, R3, R9 (counts of designs failing each, and the one that stops the best designs).
2. **Which design region survives:** ranges of diameter, tip speed, blade count, solidity among the best 5% of designs.
3. **How big the optimiser-vs-QPROP gap is** on the best designs (power and thrust), and how it varies with diameter.
4. **Which variables sit on a bound** in the best designs.

## Evaluation (fixed now)
- Variables (spec/design-variables.md, bounds unchanged): rotor diameter 0.8-2.0 m, hub ratio 0.10-0.35, blade count 2-8, tip speed 40-130 m/s, chord at four control points 0.03-0.25 R, twist at four control points -5 to 50 deg, airfoil family (NACA 4412 or 0012). Motor, drive, material, struts are not used yet. Duct: off, fixed.
- Thrust is trimmed to exactly 1,000 N by solving the collective offset in [-5, +10] deg (bisection). If 1,000 N cannot be reached inside that range the design is thrust-infeasible.
- Shaft power from BEMT at that point. **Electrical power = shaft power / (0.97 x 0.95)**: inverter 97% (approved default A1), motor 95% a **placeholder** until the EMRAX datasheet motor model exists.
- Objective f (minimise), in watts: `P_elec + 20000 x thrust_shortfall_fraction x 100 + 20000 x max(0, tipMach - 0.35)/0.35 x 100`. `aero_feasible` = thrust reached, tip Mach <= 0.35 (using a = 340.3 m/s), P_elec <= 12,000 W.
- "Best design" = lowest P_elec among `aero_feasible`; if none, the lowest f ("closest infeasible", with the binding requirement named).

## Search, budget, checkpoints
- Latin-hypercube start of 240 designs (5 batches of 48), then a separable CMA-ES (diagonal covariance, population 24, start at the best LHS design, sigma 0.2 of the normalised range), batches of 48. Seeded (seed 20261127) so a run is reproducible.
- Per run: at most 12 batches and 60 minutes wall time, whichever first; niced; one run per run day.
- After every batch the state (mean, sigma, diagonal covariance, paths, generation, rng state, best design, batch counter) is written atomically to `data/loop/checkpoint.json`, and every design is already in the SQLite log (`data/designs.sqlite`: inputs, code version, results, flags). The loop can be killed at any moment and resumes from the last batch.
- No LLM in the loop.

## Cross-check and stop rules
- After every batch the top 3 designs by f go through QPROP (XFOIL-derived section constants, same geometry, same rpm) and the gap in power and thrust is logged as `evaluator = 'external'`.
- **Stop rule 1 (brief section 11, referee/optimiser gap):** if the median power gap of the top 3, or any thrust gap among them, exceeds **15%**, optimising stops and the report says so. **This is expected** given the known bias and two models with different section constants; the stop is not a failure to hide, it is the first answer to question 3. It may trigger after the first batch. I will not raise the threshold to continue; that needs Martin.
- **Stop rule 2 (brief section 11, plateau):** best value changes by less than 1% over 5 run days -> stop and report. Run days with no run, or paused, do not count. Within a run: stop after 3 consecutive batches with less than 0.5% improvement in the best f.
- Stop rule 3: infeasibility shown (aero model cannot meet R1+R3 even for the best region) is reported as the result.
- Martin says stop.

## Flags (every design carries them in the log)
- **on a bound:** any normalised variable within 2% of its bound; the names are stored. Also the collective offset if the trim sits at -5 or +10 deg.
- **outside validated range:** true if any of: blade count other than 2; tip Mach outside 0.10-0.65; diameter above 0.49 m while the disc thrust coefficient is outside 0.002-0.010 (the one large rotor tested); solidity outside 0.04-0.20; a section Reynolds number below 3e4. Expect almost every design near 2 m to be flagged: the report states the fraction. No design is dropped for being flagged; the flags go into every statement.

## Gates before it runs (all four, checked by `proploop loop` itself)
(a) hash lock valid; (b) `proploop preflight` idle (SkyLink priority); (c) inside 08:00-16:00; (d) `~/PAUSE_PROPLOOP` absent. Nothing starts by itself. Start command: `cd ~/Code/prop-loop && uv run proploop loop`.

## Outputs
`reports/YYYY-MM-DD.md`, `STATUS.md`, `status.json` (state, best design with power at 1,000 N and the binding requirement, UNVERIFIED), and `reports/loop-YYYY-MM-DD.md` answering the four questions.
