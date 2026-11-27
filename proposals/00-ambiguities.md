# 00 Ambiguities and gaps in BRIEF.md (draft 1)

Status: **APPROVED by Martin, 2026-11-27** (relayed by the Hub session; his decisions below). Nothing here changes sections 3 or 7.

## Approved decisions (2026-11-27)
- **A1, A3, A4, A5, A6, A7, A8, A9, A11, A12: yes**, defaults as written. A8 addition: electronics are negligible weight and stay out of R4.
- **A2 CHANGED: assume NO duct.** The loop must find out whether a duct helps. The duct is an architecture option the search can switch on, not an assumption; R2's 2.0 m also covers an optional duct. The "~1.8 m disc, likely infeasible" reasoning in item 2 applies only if the duct is switched on.
- **A2 refined (Martin, 2026-11-27): "duct off at first. We go with evidence. If indicators suggests it we test it".** First loops are open rotor only, duct fixed off, duct dimensions not search variables. The duct is tested only when the pre-registered trigger in `01-model-plan.md` section 9 is met and Martin says yes.
- **A4 addition:** crosswind variation (speed and direction) is modelled later, in the robustness stage, not in the first loops.
- **A10 yes, but CHECK WITH MARTIN:** he sees the referee design before it is used. In addition (C5) he wants an **external check** of the referee by something outside this agent; options are listed in `01-model-plan.md`.
- **A13 go:** the 08:00-16:00 window is a ceiling; run only when `proploop preflight` says idle.
- **B go** with the recommended SkyLink rule, read-only; implemented in `proploop preflight` (real labels found on the Mini: see `docs/skylink-detection.md`).
- **C1-C4 yes.** C4: Martin runs `sudo scripts/install-lock.sh` himself; the agent never does.
- **Plan shape:** first loops (cheap, quick, coarse), then a deeper evaluation (higher fidelity) of the survivors.

Original proposal follows (defaults were adopted as approved above).

## A. Ambiguities

| # | Item | Why it matters | Recommended default |
|---|------|----------------|---------------------|
| 1 | **R3 boundary:** "electrical input at drive input" does not say whether the drive electronics (excluded from R4 mass) are inside the power figure. | Inverter loss is 2-4% of 12 kW. | DC bus into the inverter. Assume inverter 97% efficient, state it, vary it in robustness runs. |
| 2 | **(CHANGED, no duct by default)** **R2 vs ideal power:** the duct counts in the 2.0 m, so the disc is smaller than 2 m. Ideal duct power (8.1 kW) assumes disc = 2 m. | With a ~1.8 m disc the ideal duct needs about 9 kW, leaving ~75% overall efficiency for blade, motor, inverter and gearing at 12 kW. Infeasible is a real outcome. | Treat "infeasible, R1+R2+R3 bind" as a likely result and plan the relaxation curve (thrust vs power vs diameter). |
| 3 | **R1 "static thrust":** total thrust of the whole assembly (rotor plus duct)? Free air, no ground or stand interference? | Duct contributes a large share of thrust. | Total axial force on the assembly, free air, no ground effect, stand excluded. |
| 4 | **R10/R11 crosswind:** wind direction relative to the axis (90 degrees?), and whether "thrust" is axial or total vector. R11 says R5/R6 hold to 8 m/s but not which loads. | Defines the inflow-angle model; ducts suffer most. | Wind 90 degrees to the axis; axial component counts; 8 m/s case includes the side-force load on duct and struts. |
| 5 | **R5 excitations:** which orders (1P to what?), which modes (blade flap/torsion, duct ring, struts, drivetrain)? "80-110% speed" of what rated speed? | Without a list the check cannot be coded. | Rated speed = speed that gives 1,000 N. Excitations: 1P..8P, blade passing and harmonics, strut passing, motor slot/pole frequency. All modes up to 2x blade passing. Agent proposes list at Document gate. |
| 6 | **R6 knock-downs "stated":** who states them? | Strength result is arbitrary otherwise. | Agent proposes per-material knock-downs with source at Document gate; Martin approves. |
| 7 | **R7 evidence:** what counts, given no purchasing allowed (section 8)? | Cannot verify stock availability offline. | Datasheet or catalogue page URL plus snapshot in `docs/evidence/` per item; no contact with vendors. |
| 8 | **R4 scope:** bearings, hub fittings, pitch mechanism, fasteners, cabling inside the envelope: in or out? | Several kg. | In (everything mechanical in the load path). Out: electronics, supply, stand (as written). |
| 9 | **"Uncertainty margins" (section 4):** no number. | Feasibility verdict undefined. | R1 and R3 pass if P(met) >= 90% under the robustness variation; other requirements pass at the nominal value with the stated margin. Report both. |
| 10 | **Referee independence (section 7, stop at 15% gap):** I write both optimiser and referee. | A referee written by the same agent shares its blind spots. | Referee = a different method (e.g. full BEMT with different closures vs a fast surrogate for the optimiser), tied to published data, never edited after lock. Martin may want an outside check at the Control gate. |
| 11 | **Limits not given:** "turn limit" per agent session; what is a "run day" for the 5-day stop rule. | Runaway guard and stop rule are untestable. | 60 turns per session. A run day = a day the daily run started and finished; paused or skipped days do not count. |
| 12 | **Hub handoff (section 10):** who copies the short report into the Hub doc? | Hub doc rules say Martin or the hub session. | Generator prints a two-line short version; the hub session pastes it on "refresh hub status". Nothing is sent from this repo. |
| 13 | **Which machine and window:** "Mac Mini daytime 08:00-16:00" collides with SkyLink data rescue happening now. | Section 0 priority. | Window is a ceiling, not a promise: run only if the SkyLink check (below) says idle. |

## B. Automatic SkyLink detection on the Mini (proposal, read-only, nothing installed)

Goal: `proploop preflight` answers "is SkyLink using the machine?" and refuses to start if yes. Only read-only commands. Signals, strongest first:

1. **launchd jobs:** `launchctl list | grep se.skylink` shows a PID for a running job (e.g. `se.skylink.nightly`). Any PID = busy.
2. **Colima/Docker profile:** `colima list` or `pgrep -fl "colima.*skylink"`. Caveat: the VM may be up all day just to serve InfluxDB. If so this signal means only "SkyLink stack exists" and I should use it with a CPU test (3).
3. **Load:** `sysctl -n vm.loadavg` and per-process CPU of anything whose command line contains `/Code/skylink-station` (`ps -axo pcpu,command`). Busy if load1 above half the cores, or any such process above 20% CPU.
4. **Memory and swap:** `memory_pressure` / `sysctl vm.swapusage`. Busy if pressure is not "normal" or swap use is growing. Protects the Mini during the rescue.
5. **Disk:** free space on the data volume below the 100 GB SkyLink wants for the void-seed rerun: do not write anything big. (`df -k`.)
6. **Heartbeat file (needs SkyLink's cooperation):** SkyLink drops `~/RUNNING_SKYLINK` while it works. Cleanest signal, but touching SkyLink's repo is Martin's call; I will not do it unasked.
7. **Time:** SkyLink heavy runs sit in 23:00-06:00, our window ends 16:00, so no overlap by design, except in exceptions like the current rescue.

Recommended rule: **busy if (1) or (3) or (4) or the pause flag; also busy while the Mini's rescue is on** (Martin sets that with `~/PAUSE_PROPLOOP`, which stays the manual override). Check again every few minutes during a run and checkpoint-and-exit when it flips. Signals 2, 5 and 6 are optional. Need from Martin: confirm which launchd label(s) mean "SkyLink busy" and whether the VM is always up.

## C. Decisions needed from Martin (max 5)
1. Approve defaults 1, 3, 4, 8 (they change what the model computes) or correct them.
2. Approve the "likely infeasible" framing in item 2, or tell me to assume a feasible-by-design target.
3. Approve the SkyLink detection rule in B (and tell me the launchd labels).
4. OK to run `scripts/install-lock.sh` once yourself (sudo) so the hash lock is truly out of the agent's reach.
5. Referee independence (item 10): accept same-agent but different-method, or want an external check.
