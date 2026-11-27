# Build notes (QPROP, XROTOR, XFOIL), 2026-11-27

All three built and ran headless from the verified downloads. Compiler: Martin installed `gcc` himself (`brew install gcc`), giving GNU Fortran (Homebrew GCC 16.2.0) at `/opt/homebrew/bin/gfortran`; I ran no brew command. Source archives re-checked against `docs/sources-manifest.md` (SHA-256 match), unpacked into fresh folders `data/build/01..03` (git-ignored). Everything ran with `nice`, offline, outputs inside the build folders. `scripts` or binaries come only from our own build, never from the archives' prebuilt files (there were none).

## QPROP 1.22 (`data/build/01/Qprop`)
Patch to `bin/Makefile` (3 lines): `FC = f77` -> `FC = gfortran`; `FC = ifort` commented out; `FFLAGS = -O -r8` -> `FFLAGS = -O -fdefault-real-8 -fdefault-double-8 -std=legacy -w`.
```
cd data/build/01/Qprop/bin && nice make qprop qmil      # builds bin/qprop, bin/qmil
cd ../runs && ../bin/qprop cam6x3 s400-6v-dd 0 0 8       # single point; V=0, rpm 0 -> solved from volts=8
../bin/qprop cam6x3 s400-6v-dd 0,10,2 0 8                # speed sweep 0..10 m/s
```
Result of the example (static, 8 V): rpm 14,020, T = 3.275 N, Q = 0.0299 N-m, Pshaft 43.9 W, Pelec 75.4 W. Output is a plain table on stdout, 19 columns (V, rpm, Dbeta, T, Q, Pshaft, Volts, Amps, effmot, effprop, adv, CT, CP, DV, eff, Pelec, Pprop, cl_avg, cd_avg). No X11 needed. Not run: `qmil`.

## XROTOR 7.55 (`data/build/02/Xrotor`)
X11 is not installed (no XQuartz). The plot library is compiled without X: `external/xwin_stub.c` replaces `plotlib/Xwin.c` with no-op versions of every `GWX*` routine (+ `mskbits`), so plotting calls do nothing. No source file of XROTOR itself was changed.
```
cd plotlib
gfortran -c -O2 -std=legacy -w -fallow-argument-mismatch plt_base.f plt_font.f plt_util.f plt_color.f set_subs.f gw_subs.f ps_subs.f
gcc -c -O2 -DUNDERSCORE xwin_stub.c -o Xwin.o   # (copied in as plotlib/Xwin_stub.c)
ar r libPlt_gfortran.a plt_base.o plt_font.o plt_util.o plt_color.o set_subs.o gw_subs.o ps_subs.o Xwin.o && ranlib libPlt_gfortran.a
cd ../bin && cp Makefile.gfortran Makefile.local
# in Makefile.local: FFLAGS = -O -std=legacy -w -fallow-argument-mismatch -fallow-invalid-boz ; LIBS =  (empty)
nice make -f Makefile.local xrotor
```
Only `xrotor` built (not `jplot`, `jplote`).
Worked example (ducted 6-blade, 16,000 rpm, 0.1 m radius, 160 N static):
```
cd runs/ducted && printf 'load duct.prop\noper\n\n\nquit\n' | ../../bin/xrotor > out.txt
```
Converged in 6 iterations. thrust 160 N, power 6,130 W, torque 3.66 N-m, rpm 16,000, FOM 1.19 (a ducted figure, so above 1 is expected on a disc-area basis; do not compare to open-rotor FM). Output is a human-readable report plus a per-station table.

## XFOIL 6.99 (`data/build/03/Xfoil`)
Same X11 stub approach; the plot library must be compiled with `-fdefault-real-8` here (name `libPlt_gDP.a`) and the stub gets one extra symbol `gwxcursc_`. `make` ends with an `install -s` step that fails (`/home/codes/bin` does not exist): harmless, the binary `bin/xfoil` is already linked, and nothing was installed anywhere.
```
cd plotlib && gfortran -c -O2 -fdefault-real-8 -std=legacy -w -fallow-argument-mismatch <same 7 files> ; gcc -c -O2 -DUNDERSCORE xwin_stub.c -o Xwin.o ; ar/ranlib -> libPlt_gDP.a
cd ../bin && cp Makefile_gfortran Makefile.local
# Makefile.local: FFLAGS/FFLOPT += -std=legacy -w -fallow-argument-mismatch -fallow-invalid-boz ; PLTLIB =
nice make -f Makefile.local xfoil
```
Worked example (NACA 4412, Re 500,000, viscous, alpha 6 deg), script `runs_test/in.txt` fed on stdin:
```
PLOP / G F          (turn graphics off)
NACA 4412 / OPER / VISC 500000 / ITER 100 / ALFA 5 / PACC / polar.txt / (blank) / ALFA 6 / (blank) / QUIT
```
Result: CL 1.112, CD 0.01025, Cm -0.0971, transition at 43% on the top side; polar row written to `polar.txt`. Not built: `pplot`, `pxplot` (X11 programs).

## How our code will call them (external check)
- **QPROP:** the adapter writes a propeller file (blade radius, station chord/twist table, airfoil constants) and a motor file, then runs `qprop <prop> <motor> V rpm volts` in a temp folder and parses the stdout table. Static case: V = 0. Good for open-rotor power-thrust comparisons with the referee and optimiser. Its airfoil model is a simple polar (cl0, cl_a, cd0...), so we feed it XFOIL-derived constants.
- **XROTOR:** adapter writes a `.prop` file (format in `runs/ducted/duct.prop`), pipes a command script (`load`, `oper`, set thrust or rpm, `quit`) to `xrotor` and parses the printed block (thrust, power, torque, efficiency). This is the only external tool with a ducted formulation.
- **XFOIL:** adapter pipes a command script (as above), reads the polar file for cl, cd, cm versus alpha for a given Re. Feeds polars to the referee and QPROP constants.
- All three: no network, run in a temp folder, wrapped with a timeout (macOS has no `timeout`; I used `perl -e 'alarm N; exec @ARGV'`), results logged with `evaluator = 'external'` and the tool version string.

## Known limits
- No plotting in any tool. Interactive XROTOR/XFOIL commands that need a window do nothing.
- XROTOR example is tiny (R = 0.1 m); scale to 1 m radius is untested here.
- Compiler flags `-std=legacy -w -fallow-argument-mismatch` silence old-Fortran warnings; results looked sane but formal validation (plan section 4) comes later.
