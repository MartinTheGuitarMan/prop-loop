#!/bin/sh
# HUMAN ONLY, run on the Mini. Installs the daily prop-loop pass as a system LaunchDaemon (runs as the owner, survives a reboot with nobody
# logged in; a user LaunchAgent does not). Needs sudo.
#   scripts/install-daily.sh            (install and load)      scripts/install-daily.sh --remove
set -eu
cd "$(dirname "$0")/.."
LABEL=se.proploop.daily; DEST=/Library/LaunchDaemons/$LABEL.plist; ME=$(id -un); HERE=$(pwd)
if [ "${1:-}" = --remove ]; then sudo launchctl bootout system/$LABEL 2>/dev/null || true; sudo rm -f "$DEST"; echo removed; exit 0; fi
mkdir -p "$HERE/runs"
TMP=$(mktemp)
cat > "$TMP" <<PL
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>UserName</key><string>$ME</string>
  <key>WorkingDirectory</key><string>$HERE</string>
  <key>ProgramArguments</key><array><string>/bin/bash</string><string>$HERE/scripts/daily-run.sh</string></array>
  <key>StartCalendarInterval</key><array>
    <dict><key>Hour</key><integer>9</integer><key>Minute</key><integer>0</integer></dict>
    <dict><key>Hour</key><integer>11</integer><key>Minute</key><integer>0</integer></dict>
    <dict><key>Hour</key><integer>13</integer><key>Minute</key><integer>0</integer></dict>
    <dict><key>Hour</key><integer>15</integer><key>Minute</key><integer>0</integer></dict>
  </array>
  <key>StandardOutPath</key><string>$HERE/runs/daily-launchd.out</string>
  <key>StandardErrorPath</key><string>$HERE/runs/daily-launchd.out</string>
  <key>RunAtLoad</key><false/>
</dict></plist>
PL
sudo install -o root -g wheel -m 0644 "$TMP" "$DEST"; rm -f "$TMP"
sudo launchctl bootout system/$LABEL 2>/dev/null || true
sudo launchctl bootstrap system "$DEST"
echo "installed $DEST (09:00, 11:00, 13:00, 15:00 daily as $ME)"; ls -l "$DEST"
