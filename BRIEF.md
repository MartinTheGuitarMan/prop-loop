# Brief: autonomous ducted/open air propeller loop

Status: draft 1, 2026-11-27. Owner: Martin. Executor: Claude Code on the Mac Mini.

## 0. Priority (overrides everything below)

- This project is LOW priority. **SkyLink always wins**: machine time, Claude usage and Martin's attention.
- Before every run and every agent session, check for a pause flag (`~/PAUSE_PROPLOOP`). If present, do nothing except report "paused".
- Run compute at low OS priority (`nice`). Checkpoint so a run can be killed at any time without loss.
- First task: find out how SkyLink work can be detected on this machine and propose an automatic check. Until Martin approves one, ask when in doubt.

## 1. Target outcome

A defensible design (or a defensible "infeasible") for an electrically driven air propulsor giving 1,000 N static thrust inside a tight envelope, with CAD of the finalists.

## 2. Research questions

1. Can the requirements in section 3 all be met at once?
2. If not, which constraint binds, and what would it have to be relaxed to?
3. Which architecture wins: open rotor, duct, contra-rotating, multiple rotors, tip drive, other?

## 3. Requirements (FROZEN: agent must not edit)

| ID | Requirement | Target |
|----|-------------|--------|
| R1 | Static thrust, sea level, 1.225 kg/m3 | >= 1,000 N |
| R2 | Outer diameter, everything in the air path including duct | <= 2.0 m |
| R3 | Electrical input at drive input | <= 12 kW, then minimise |
| R4 | Mass: rotating assembly + duct + struts + transmission + motor | <= 60 kg |
| R5 | Resonance separation from main excitations (rotation harmonics, blade and strut passing), 80-110% speed | >= 15% |
| R6 | Strength: limit loads at 125% speed with stated material knock-downs | no failure; safety factor >= 1.5 |
| R7 | Physically plausible, purchasable or manufacturable materials and parts | evidence per item |
| R8 | Noise, A-weighted, 10 m from hub, worst direction, free field | <= 85 dB(A) |
| R9 | Blade tip Mach number at 100% speed | <= 0.35 |
| R10 | Crosswind: thrust at 5 m/s side wind | >= 950 N |
| R11 | Crosswind: R5 and R6 still met up to | 8 m/s |
| R12 | Axial length, including duct, struts and motor | <= 1.2 m |

Excluded from R4: drive electronics, power supply, test stand.
R8-R12 are provisional engineering judgement, delegated by Martin 2026-11-27. Noise and crosswind predictions are the least reliable: report the uncertainty, and propose a revision at a gate if a limit proves unrealistic.

Notes:
- An ideal open 2 m rotor already needs about 11.4 kW. An ideal duct with exit area equal to disc area needs about 8.1 kW. Both before real losses.
- A typical industrial 15 kW motor is likely to consume most of R4 on its own (verify).
- 10 kW is a stretch goal only after 12 kW is met with margin.

## 4. Success metrics

- Primary: electrical power at 1,000 N, evaluated by the referee, not the optimiser.
- Feasibility: every R1-R12 met with uncertainty margins.
- Robustness: probability of meeting R1 and R3 when drag, tip clearance, efficiencies and material properties are varied.
- Trust: gap between optimiser model and referee, tracked over time.

"Infeasible, binding constraint is X" is a successful result if it is shown properly.

## 5. Starting point: clean sheet

No seed code, no premade design, no preferred architecture or size within the requirements. Choose methods and tools, build them, and justify them at the Document gate.

## 6. Loop and gates

| Stage | Who | Output |
|-------|-----|--------|
| Define | Martin | this brief |
| Discover | agent | literature, data, tools, with sources |
| Document | **GATE: Martin** | model and experiment plan |
| Measure | Python | baseline and validation results |
| Make | Python + agent | designs, optimiser runs |
| Analyse | agent | what improved, what looks like model abuse |
| Implement | agent | approved model changes only, tests passing |
| Control | **GATE: Martin** | accept, reject or stop |

Anything needing a gate becomes a one-page proposal in `proposals/`. While waiting, continue other work or idle. Never self-approve.

## 7. Referee and guardrails

- `spec/` and `referee/` are read-only to the optimiser and agent. Verify their hashes at the start of every run; stop on mismatch. Set this up so the agent cannot rewrite the hashes either.
- Validation cases must pass before any model change is accepted: momentum theory limits, analytic cantilever cases, published rotor and ducted-fan measurements. The Atlas human-powered helicopter is a rough sanity check only.
- Hold out some measured data the optimiser never sees.
- Higher-fidelity checks (CFD, FEA) for finalists. Until they exist, label every result UNVERIFIED.
- Flag any design sitting on a variable bound or outside a model's validated range.
- Log every design with inputs, code version and results (SQLite).

## 8. Runtime and budget

- Mac Mini, daytime only. Window 08:00-16:00. Use `launchd`; keep awake only while running.
- Search runs without an LLM. Agent sessions: at most 2 per day, with a turn limit.
- No spend cap set (Martin: not a concern). The session and turn limits above stay as a runaway guard. SkyLink still has priority on usage.
- No purchases, no publishing, no pushing to public repos, no work data or work equipment.

## 9. CAD (finalists only)

- Parametric code (build123d or CadQuery) driven by the same parameters as the models.
- Export STEP and STL: blades, root fittings, hub, duct, drivetrain, stand.
- Checks: valid solids, interference and tip clearance, CAD mass against model mass.

## 10. Daily report

One file per run day: `reports/YYYY-MM-DD.md`, also copied to `STATUS.md`. Include the short version in the Hub chat handoff. Under one screen:

1. **State:** running / paused / waiting at gate / stopped
2. **Progress:** best feasible design and change since last report (or closest infeasible one)
3. **Blockers:** what is stuck and why
4. **Needs Martin:** decisions, with a recommendation (max 5)
5. **Next:** the next run's plan

Send the report even when nothing happened, and say so. A failed run must still produce one.

## 11. Stop conditions

- No meaningful improvement (< 1% power) over 5 run days: stop and report.
- Infeasibility demonstrated.
- Referee and optimiser disagree by more than 15%: stop optimising, fix the model.
- Martin says stop.

## 12. Safety

Digital only. No physical build or spin test follows from this loop without review by a qualified engineer.

## First session

1. Read this brief; list ambiguities.
2. Set up the repo, pause flag, report generator and tests.
3. Build a baseline model from first principles and validate it against section 7.
4. Propose the model plan at the Document gate. No optimisation before approval.
