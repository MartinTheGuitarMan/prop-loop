# status.json: facts for the board

Written by the report generator (`proploop.report.write`) next to `STATUS.md` in the repo root, atomically, on every report (run, paused, busy, failed). Read-only for the board. Field names are a stable contract; `schema_version` bumps only on a breaking change.

| Field | Type | Meaning |
|---|---|---|
| `schema_version` | int | 1 |
| `project` | string | always `"prop-loop"` |
| `report_date` | string `YYYY-MM-DD` | date of this report |
| `generated_at` | ISO-8601 string with offset | when the file was written |
| `state` | `"running"`, `"paused"`, `"waiting at gate"`, `"stopped"` | section 10 state. "paused" also covers SkyLink busy |
| `last_run_date` | string or null | last day a real compute run happened; not moved by paused/busy/failed-preflight reports. null = never |
| `progress` | string | one-paragraph progress line |
| `best_design` | object or null | best feasible design, or the closest infeasible one. Carried over from the previous report when a report has none. null until the baseline exists |
| `best_design.kind` | `"feasible"` or `"closest_infeasible"` | |
| `best_design.power_w_at_1000n` | number or null | electrical power (W) at 1,000 N, referee-evaluated |
| `best_design.binding_requirement` | string or null | e.g. `"R3"`; null if all met |
| `best_design.architecture` | string or null | open, duct, contra, multi, tip-drive, other |
| `best_design.design_id` | int or null | row in the SQLite design log |
| `best_design.verification` | string | `"UNVERIFIED"` until CFD/FEA exist |
| `best_design.scope` | string | `"full"` or `"aero_only"` (added 2026-11-27, additive): `aero_only` means only aerodynamics was evaluated (R1, R2, R3, R9), so the design is never a verified feasible one |
| `blockers` | list of strings | what is stuck (a failed run is listed first as `RUN FAILED: ...`) |
| `needs_martin` | list of strings (max 5) | decisions, each with a recommendation |
| `next_plan` | string | next run's plan |
| `failed` | string or null | error text if the last run failed |

Not included: design details, parameters, secrets. Protected facts: none (invented/public-grade engineering data).
