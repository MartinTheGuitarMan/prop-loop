# SkyLink detection (read-only)

Implemented in `src/proploop/idle.py`, called by `proploop preflight` (exit 12 = busy, 13 = outside 08:00-16:00). Approved by Martin 2026-11-27.

Busy if any of:
1. a launchd job labelled `se.skylink.*` has a PID (`launchctl list`);
2. a process matching `skylink`, `colima`, `limactl`, `_lima/`, `influxd` or the macOS VM helper runs above 20% CPU (VM/disk-copy processes like the datadisk rescue count from 1% CPU);
3. load1 above half the cores;
4. swap in use above 2 GB, or free memory under 20% (`memory_pressure -Q`);
5. `~/RUNNING_SKYLINK` exists (only if SkyLink ever writes it; not requested yet).
The pause flag `~/PAUSE_PROPLOOP` stays the manual override and is checked first.

## What the Mini showed (2026-11-27, read-only over ssh)
- Labels in `~/Library/LaunchAgents`: `se.skylink.nightly.plist.disabled` and `se.skylink.fc-nightly-export.plist.off` (both not loaded now), plus unrelated `se.martin-board`, `se.mini.thin-snapshots`.
- `launchctl list` had no `se.skylink.*` entry, so signal 1 is silent while they are off and fires when they are re-enabled.
- The current rescue shows up as a `colima start` (profile `colima`, not `skylink`) and a `cp` of `~/.colima/_lima/_disks/colima/datadisk`; signal 2 catches both.
- Load 1.2 on 8 cores, swap 0. Nothing was installed or changed.
