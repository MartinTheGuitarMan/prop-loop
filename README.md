# prop-loop

**An air propeller design experiment.** A just-for-fun project: can an AI-run design loop find an electric air propeller (open, or inside a duct) that gives 1,000 N of static thrust at 2 m diameter on at most 12 kW?

This is a hobby project, not research, and it will not revolutionize aerodynamics. The point is to build the loop in the open, with criteria written down before each run, and to report failures as plainly as successes. Nothing here is a design you should fly.

## What is in it
- An optimiser (blade-element model) and a separate, locked referee (vortex wake) that judges its designs. The loop stops when the two disagree by more than a pre-set limit.
- Pre-registered proposals in `proposals/`, and a result note in `docs/` for each step, including the ones that failed.
- A duct study. The duct comes out as an unjudged ranking only, and an attempt at a duct-capable referee failed its own momentum check and is parked (`docs/duct-e1-result.md`).
- Everything is written to be checked: the brief is `BRIEF.md`, the live state is `STATUS.md`.

## Data
All inputs are public reports and open datasets, and simulated numbers. The raw source PDFs and data files are not in this repo (`data/` is git-ignored); `docs/sources-manifest.md` says what was used and where it came from.

## Run it
```
uv sync
uv run pytest -q
uv run proploop preflight
```
The referee tables (`referee/data/`) are git-ignored with the rest of `data/`, so the locked referee will not run from a fresh clone until they are regenerated; that is a known gap. The hash lock and idle-check scripts assume the author's own machines; read `docs/hash-lock.md` before running them.

MIT licensed, see `LICENSE`.
