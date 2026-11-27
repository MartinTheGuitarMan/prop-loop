# 02 Referee design (for Martin's review before any use)

Status: **APPROVED by Martin, 2026-11-27** ("Referee ok"). Original proposal follows; you asked to see this before the referee is used. Nothing here is built. Depends on plan `01-model-plan.md` (approved points 1-4).

## 1. What the referee is
The referee is the only thing that decides whether a design meets R1-R12 and what its power is (brief section 4). The optimiser has its own fast model and never sees the referee's code or the held-out data. Their gap is the trust metric; above 15% the optimising stops.

## 2. How it differs from the optimiser (the point of having two)
| Part | Optimiser (fast) | Referee (independent method) |
|---|---|---|
| Blade aerodynamics | BEMT with Prandtl tip loss, a simple parametric polar (thin-airfoil lift slope, stall, drag bucket) | Prescribed-wake lifting-line / vortex model (no momentum assumption), Reynolds-dependent polars from XFOIL runs |
| Duct | momentum with area ratio and an empirical thrust split | vortex-ring (axisymmetric panel) model of the duct coupled to the rotor, plus the tip-gap loss from published data |
| Structure | analytic beam with few modes | beam finite elements with centrifugal stiffening, Campbell diagram, stress at 125% speed with knock-downs |
| Mass, motor | regression through the catalogue points | exact catalogue entries (datasheet per part, R7 evidence) |
| Noise | one empirical formula | a second formulation; reported with +/-5 dB, never "verified" |
Code independence: separate package, no imports from the optimiser, written from published formulas. The only shared things are `spec/` constants and the design-variable list.

## 3. What it is tested on
Same validation cases as plan section 4 (momentum limits, cantilever, published rotor, propeller and ducted-fan data), run against the referee first and the optimiser second. Plus **planted-error tests**: deliberately broken copies (wrong tip loss, units off by 10, sign flip) must fail the cases; if a broken copy passes, the case set is too weak. Held-out data stays inside `referee/data/`, read once per model version.

## 4. Hash lock coverage
- `referee/` (code, data, adapters) and `spec/` are in the locked set; the manifest is root-owned outside the repo (`docs/hash-lock.md`). The agent cannot change the referee or its data.
- **Your sign-off is a locked file:** `spec/approvals.json` with `referee_design_approved: true` and the date. The referee refuses to run without it. You add it and re-run `sudo scripts/install-lock.sh` yourself; the agent never can.
- Limit: a same-user process with passwordless sudo, or an edited launcher, bypasses the lock (see the limits section of `docs/hash-lock.md`).

## 5. Where the external check plugs in
Adapters in `referee/external/` turn a design JSON into input for an outside tool and read its output back; results are logged with `evaluator = 'external'` (schema updated, test added), next to the referee row for the same design. Tools: QPROP and XROTOR (rotor, ducted-capable), published data (UIUC, Caradonna-Tung, ducted-fan hover). They are run on about 10 reference cases at each model version and the table of referee vs external vs published goes in the daily report. Any case where referee and external differ by more than 15% is reported to you and stops model changes until explained. CFD on the finalist is the later third check.

## 6. What I need from you
1. Approve this design, or say what to change. Recommendation: approve.
2. Later, after the referee passes its own tests: add the sign-off file and re-lock (two commands, listed in the report then).
