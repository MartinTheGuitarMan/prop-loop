# 04 Referee: inboard wake descent from momentum theory

Status: **APPLIED to the staged copy `staging/referee_v2/vortex.py` only**, after Martin's yes to the calibration pass. Written BEFORE the change. The locked `referee/vortex.py` is untouched until Martin has read this page and re-run `scripts/install-lock.sh` with the staged file moved in (see the end).

## What changes
In the referee's prescribed wake, only the inboard filaments (all except the tip filament). Today they copy the tip vortex descent (Kocurek-Tangler-style constants). New rule:
- Near wake, until the next blade passes (age up to 2 pi / B): the same slow descent as today (k1 = 0.25 CT / sigma, in R per rad).
- After that: the filament descends at **twice the local disc-plane induced velocity** at the radius where it leaves the blade (Rankine-Froude / Betz result that the fully developed wake velocity is twice the disc velocity, e.g. Leishman, *Principles of Helicopter Aerodynamics*, ch. 2). The local velocity comes from the previous outer iteration of the same solution (the first iteration uses the momentum mean).
- The tip filament keeps the Kocurek-Tangler descent and contraction unchanged.

## Why
Report 1: the referee slightly breaks the momentum limit (FM 1.008) and over-predicts Caradonna-Tung thrust the most. The tip rule is applied to inboard filaments where it does not belong (the K-T tip rule is a tip-vortex fit; inboard sheet vorticity convects with the local flow).

## Basis and honesty
Basis: momentum theory for the far-wake velocity (textbook), K-T for the tip (as before). **I could not retrieve the original Kocurek-Tangler paper, so I cannot cite its own inboard-sheet rule.** A NASA report describing the K-T and Landgrebe wake options in the HOVER code exists (NTRS 19970011616, `19970011616.pdf`, 1,164,783 bytes, from https://ntrs.nasa.gov/api/citations/19970011616/downloads/19970011616.pdf); downloading it needs Martin's separate yes. Not fitted to any target; no constants added (the "twice" factor is the momentum-theory result).

## What it must not do
Break the momentum limit: FM must stay <= 1 on the 60 random designs (V1). Not use any held-out number. If V1 fails or the open-set errors get worse, I report that and keep the old rule.

## Locked file consequence
Applying this for real replaces `referee/vortex.py` (locked). I will not touch it. After Martin approves, one step: copy `staging/referee_v2/vortex.py` over `referee/vortex.py`, then Martin re-runs `scripts/install-lock.sh`. Until then the new version is evaluated from the staged copy, and its fingerprint is computed as if the staged file were in place.

### Result (staged v2, 2026-11-27)
- V1: figure of merit now at most **0.9975** on the 60 random designs (was 1.008): the momentum limit holds.
- Open V3: thrust median 14.5% and power 11.4% (before: 13.6%, 13.0%): power slightly better, thrust slightly worse; still fails 10%. Open C-T 8 deg: +37%, +39% (before +54%, +56%): better, still fails.
- Held-out (read once for this version): thrust 12.6% and power 28.1% (4 props), C-T 12 deg +33%, +31%: fails; power under-prediction grows with propeller size (see report 2).
- Verdict: keeps the momentum limit and improves C-T by 15 points, does not reach the tolerances. Recommended to adopt (it fixes the V1 failure) but it is not a validated referee.
- Locked file consequence unchanged: `referee/vortex.py` must be replaced by `staging/referee_v2/vortex.py` and re-locked by Martin.
