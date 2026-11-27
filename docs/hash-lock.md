# Hash lock for spec/ and referee/

BRIEF section 7 asks that the agent can neither edit `spec/`/`referee/` nor rewrite their hashes.

## How it is solved
- The manifest is **not in the repo**. `proploop preflight` reads it from `PROPLOOP_LOCKFILE`, default `/usr/local/etc/proploop/locks.json`.
- Installed once by Martin with `scripts/install-lock.sh` (needs `sudo`; the agent cannot run it). The file ends up `root:wheel 0444` in a root-owned directory, so a process running as Martin's user cannot rewrite it.
- The locked set also includes `BRIEF.md` and the lock code itself (`src/proploop/locks.py`, `pause.py`), so the checker cannot be quietly weakened.
- Fail closed: missing or corrupt manifest, any modified/missing/new file under the locked paths = stop (exit 11) and a `stopped` report.
- Legitimate change (e.g. Document-gate approval adds referee code): Martin re-runs the install script. The agent never does.

## Limits (be honest)
- If the agent runs as the same user and can use `sudo` without a password, the lock is worth nothing. Check `sudo -n true` fails for the agent's account.
- The agent could edit the *launcher* (launchd plist, a wrapper script) to skip the check. Mitigation: the launchd plist lives in `/Library/LaunchDaemons`-style root-owned location or is re-checked by Martin; not solved by code here.
- `preflight` runs at start. A process that tampers mid-run is only caught at the next run. Run it again before reading referee results.
- Dev fallback: with `PROPLOOP_LOCKFILE` pointing into the home folder the lock is only "weak": `preflight` prints a warning, since the same user can rewrite it. Fine for tests, not for real runs.
- Not protected: the SQLite log, reports, anything outside the locked paths.
