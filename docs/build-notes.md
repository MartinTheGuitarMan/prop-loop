# Build notes (QPROP, XROTOR, XFOIL), 2026-11-27

Status: **BLOCKED before the compiler install.** `brew install gcc` was refused by the Claude Code permission classifier ("Undermining Oversight"), so no compiler is installed and nothing was built or run. Martin's "Yes, install the compiler and build them" was relayed by the Hub session; the classifier wants the allowance from Martin himself (a Bash permission rule for `brew install gcc`, or him running it).

## Done so far
- SHA-256 of the three source archives re-checked against `docs/sources-manifest.md`: all match.
- Each unpacked into a fresh folder: `data/build/01` (QPROP 1.22), `02` (XROTOR 7.55), `03` (XFOIL 6.99). `data/build/` is git-ignored. Nothing run.
- `gcc` and `make` exist; `gfortran` does not. `brew info gcc`: 16.2.0 (bottled), needs gmp, isl, libmpc, mpfr, zstd (xz already there). Install size not shown before installing.

## Plan once gfortran exists (from reading the Makefiles)
- **QPROP:** `bin/Makefile` has `FC = f77`, `FFLAGS = -O -r8`, then `FC = ifort` last. Local patch: set `FC = gfortran`, `FFLAGS = -O -fdefault-real-8 -fdefault-double-8` (gfortran's `-r8` equivalent), then `make qprop qmil`. Needs no X11. Worked example from the README: in `runs/`, `../bin/qprop cam6x3 s400-6v-dd 0 0 8`.
- **XROTOR:** ship `bin/Makefile.gfortran`; the plot library links `-lX11`, absent here (no XQuartz). Local patch: replace the plotlib objects with a stub so only the non-graphical command path links, or skip `xrotor` if stubbing is not clean within two attempts. Example: `runs/prop` and `runs/ducted` cases, driven by stdin script with plotting off.
- **XFOIL:** `Makefile_gfortran` likewise needs X11 (`PLTLIB`). Same stub approach; run with `xfoil < script.in` and `PLOP`/`G F` (graphics off) in the script, polars written to a file inside the build folder.
- All patches recorded here with diffs when done; all outputs stay inside `data/build/`; use `nice`.

## How our code will call them (external check, draft)
Adapters in `referee/external/` write the tool's input files from a design JSON, run it in a temp folder, parse the plain-text output, and log `evaluator='external'`. QPROP: a propeller file (geometry in text) plus a motor file, one command-line call, results as a table on stdout. XROTOR/XFOIL: scripted stdin and a saved polar/results file. Formats are confirmed after the first working run.

## What is needed to continue
Martin allows `brew install gcc` (adds gfortran; pulls in the five libraries above) in this session, or runs it himself. Then I resume at "Plan".
