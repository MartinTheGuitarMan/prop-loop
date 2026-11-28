#!/bin/bash
# Daily prop-loop pass, run by the system LaunchDaemon se.proploop.daily on the Mini (no Claude session, works with the Air off).
# Fires at 09:00, 11:00, 13:00 and 15:00; the first time preflight passes (pause flag, 08:00-16:00 window, hash lock, SkyLink idle) it runs
# the loop once and writes the report; later fires that day do nothing. A refused preflight does not use up the day.
# Never pushes, never commits, never touches the lock, the spec, the referee or skylink-station. Status: runs/daily-status.txt, log: runs/daily.log
set -u
cd "$(dirname "$0")/.."
export PATH=/opt/homebrew/bin:/usr/bin:/bin:/usr/sbin:/sbin PYTHONPATH=src
PY=${PROPLOOP_PYTHON:-python3.14}
mkdir -p runs
LOG=runs/daily.log; TODAY=$(date +%F)
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
if [ -f runs/last-run-date ] && [ "$(cat runs/last-run-date)" = "$TODAY" ]; then say "already ran today, nothing done"; exit 0; fi
$PY -m proploop.cli preflight >> "$LOG" 2>&1; rc=$?
case $rc in
  0) ;;
  10) why="paused (~/PAUSE_PROPLOOP)";; 11) why="hash lock mismatch or missing";; 12) why="SkyLink busy";; 13) why="outside the 08:00-16:00 window";; *) why="preflight error";;
esac
if [ $rc -ne 0 ]; then say "preflight refused (exit $rc): $why"; echo "$TODAY refused (exit $rc): $why" > runs/daily-status.txt; exit 0; fi
echo "$TODAY" > runs/last-run-date
say "preflight ok, starting the loop"
nice -n 15 $PY -m proploop.cli loop >> "$LOG" 2>&1; lrc=$?
$PY -m proploop.cli report >> "$LOG" 2>&1; rrc=$?
{ echo "$TODAY loop exit $lrc, report exit $rrc"; sed -n 1,12p "reports/loop-$TODAY.md" 2>/dev/null; } > runs/daily-status.txt
say "done: loop exit $lrc, report exit $rrc (see reports/loop-$TODAY.md)"
