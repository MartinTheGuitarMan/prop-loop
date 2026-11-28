# Duct referee, step E1: built, but it does not pass its own momentum identity

TLDR: I built an independent ducted-rotor model (vortex rings for the wake, a thick vortex-ring panel body for the duct, blade elements for the rotor) in `staging/referee_duct/`, and its parts check out against exact answers, but the whole model fails the cylindrical-duct momentum test I set for it (rotor-to-total thrust 1.4 to 1.5 instead of 2.0), so I stopped before E2 and did not touch the NASA data, because a referee that fails its own identity cannot judge anything; the likely cause is that the jet leaves the duct without being allowed to contract, which is a further piece of modelling, not a bug fix.

2026-11-29. Approved by Martin ("Yes, amend and build", proposal 11). Code: `staging/referee_duct/duct_vortex.py`, `geometry.py` (unlocked, not in `referee/`, not used by the loop); tests: `tests/test_duct_referee.py` (8 pass, 1 expected fail). No validation case (E2) was run, no NASA number was used to adjust anything, nothing locked was touched. The short solves ran on the Air (seconds each, a few minutes in total), not on the Mini as the compute rule says; no loop or SkyLink job was running.

## What was built
- Rotor: blade elements with bound circulation, trailed vorticity as ring tubes at the element boundaries (strength B (G[j-1]-G[j]) Omega / 2 pi per unit time), convected along streamtubes that follow the duct; swirl at the disc half the far-wake value, in the direction of rotation.
- Duct: the real section from NASA TN D-3122 Table II (both surfaces, 25 + 25 panels), constant-strength vortex-ring panels, metal at rest on the inside (surface strength equals surface speed), Kutta condition at the trailing edge including the rotor's total-head rise (u_in^2 - u_out^2 = 2 c_tip), solved in least squares; duct force from surface pressure.
- Geometry: shroud and centerbody radii from Table II (net exit area comes out at 14.83 ft2 against the report's 14.9). Seven-foot duct is an approximation (the 4-foot shape rescaled to its Table I numbers).

## What checks out (all in the tests)
- Ring induction against the closed form on the axis and the elliptic-integral values.
- The thick-body panel method against the exact sphere: surface speed within 0.9% at 20 panels, 0.4% at 40, 0.2% at 80 (error halves per doubling).
- D'Alembert: a closed duct section alone in an axial stream has axial force 3.5 to 13% of q times the bore area at 32 to 128 panels and falling with refinement (slowly).
- Blade thrust per area equals rho (c - v_theta^2 / 2) with the swirl sign as above (I had it the wrong way round at first; fixed before any comparison).
- Total thrust against the jet momentum flux: 0.91 to 0.96 at 128 panels.

## What fails
Pre-registered E1 test: a long cylindrical duct, lightly loaded, no hub: total thrust must be 2 x rotor thrust and equal the momentum flux, each within 5%.
- Total thrust over rotor thrust: 1.42 (64 panels) and 1.53 (128 panels); needed 2.00 +/- 0.10.
- Total thrust over momentum flux: 0.91 and 0.94 to 0.96; needed 1.00 +/- 0.05 (just inside at 128 panels in one variant, outside in the other).
- Insensitive to wake ring spacing, core size, hub size, duct length and swirl on or off. It moves slowly with panel count, in the right direction but not fast enough to trust.

## Why (diagnosed, not proven)
At the disc the model's axial velocity is 6% (tip) to 15% (mid-span) below what the rotor's own head rise gives through Bernoulli with ambient pressure at the exit. Same tip streamline and trailing-edge condition are right (u_in at the trailing edge 29.0 against 28.8 from the head), so the wall streamline is consistent and the inner streamlines are not: after the trailing edge the jet is kept at the exit radius, so its pressure there is not ambient, and the duct's share of the thrust (which comes from the inlet lip suction and depends on the bore speed) is too small. That is the "no free contraction" simplification I wrote into proposal 11. A fix is a free jet beyond the exit, with its radius set by pressure equality (wake alignment), plus a properly resolved near-wall tip layer: new modelling with a relaxation shape to fix in advance, on top of an already slow panel convergence. I estimate another one to two agent-days with no guarantee, and the build would then still have to pass E2 against measured data where the optimiser and XROTOR already bracket the answer.

## Dead ends, so nobody repeats them
- Thin shell on the inside contour (vortex lattice): ill-conditioned, the circulation of the shell is not determined; noise grew with panel count.
- Closed body with only a no-penetration condition: the circulation around the section is left free, the Kutta condition alone fixed the wrong value (outer surface flow 65 m/s where about 0 is right).
- Tip tube as a free tube in the 0.03 in gap: the wall cannot be resolved against rings less than a millimetre away.
- Tip tube absorbed into the wall (what is used): consistent, but it loses the explicit start of the head rise at the rotor plane.

## Decision for Martin
Proposal 11 lists the cylindrical-duct identity as an E1 unit test and forbids adding a constant to rescue a fit, so a model that fails it does not go to E2; that is where this stands, and it is a result. Options: (1) park the duct referee and keep the duct line as it is (unjudged ranking with the 0.81 cap, bracket from the optimiser and XROTOR, measured 0.75 to 0.82); (2) one more time-boxed step (free jet and wake alignment, at most two agent-days, stop on the first failed identity). Recommended: (1), because even a pass would give a model that matches one measured fan, which the 0.81 cap already approximates.
