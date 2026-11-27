# spec/ (locked)

Frozen requirements, approved design variables, validation case definitions and approvals. Read-only to the agent and optimiser; hashes are kept outside the repo (`docs/hash-lock.md`).

- `requirements.json`: BRIEF section 3, transcribed.
- `design-variables.draft.md`: approved variables and bounds (Martin, 2026-11-27: "design variables ok. We adjust after learning.").
- `validation-cases.json`: validation cases, tolerances, the held-out split (pre-registered before any result).
- `approvals.json`: Martin's sign-offs, with his words.

## Rule for changing anything here ("adjust after learning")
Bounds, variables and tolerances may change, but only like this: (1) the agent writes a one-page proposal in `proposals/` saying what changes and why, with the evidence; (2) Martin approves it; (3) Martin re-runs `scripts/install-lock.sh` himself; (4) the change is logged in `CHANGELOG-spec.md` with the proposal, his words and the date. The agent never edits the lock manifest, and a spec change without these four steps is a stop condition. Held-out data and thresholds already used to judge a model are never changed after seeing results.
