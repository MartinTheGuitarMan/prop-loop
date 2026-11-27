# Duct data and references (kept for the duct test; not used in the first loops)

The duct is fixed off until the trigger in `proposals/01-model-plan.md` section 9 fires and Martin approves a duct test (Martin, 2026-11-27: "duct off at first. We go with evidence").

Already downloaded (see `docs/sources-manifest.md`, hashes there), files under `data/raw/`:
- 06 `umi-umd-5771.pdf`: Pereira 2008, shrouded rotors hover and wind tunnel (UMD thesis). Micro-scale ducted rotors, hover and edgewise gusts: also the only crosswind data we have for ducts.
- 07 `20020052231.pdf`: Abrego and Bulaga, performance study of a ducted fan (NASA Ames).
- 08 `20020052417.pdf`: same fan, CFD predictions.
- 02 XROTOR 7.55: ducted formulation, example `runs/ducted/duct.prop` (built, see `docs/build-notes.md`).

Other UMD DRUM items seen in the search, not downloaded (would need a fresh yes): "Experimental Investigation of Shrouded Rotor Micro Air Vehicle in Hover and in Edgewise Gusts" (handle 1903/12351), "Design and Performance of a Ducted Coaxial Rotor in Hover and Forward Flight" (1903/11300).

Theory to apply when the time comes: ideal duct power = ideal open power / sqrt(2) at equal exit area (a diffuser enlarges the exit area and improves this further, at the cost of length and separation risk); with the duct counted inside 2.0 m the rotor disc is smaller than 2 m, so the real gain is smaller than the ideal 29%. Duct variables and bounds are parked in `spec/design-variables.draft.md`.
