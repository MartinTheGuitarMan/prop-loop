#!/bin/sh
# HUMAN ONLY. Writes the hash manifest to a root-owned location. Needs sudo.
# Usage: scripts/install-lock.sh   (review `git status` clean first; locks what is on disk now)
set -eu
cd "$(dirname "$0")/.."
DEST="${PROPLOOP_LOCKFILE:-/usr/local/etc/proploop/locks.json}"
TMP="$(mktemp)"
uv run proploop lock --to "$TMP"
sudo mkdir -p "$(dirname "$DEST")"
sudo install -o root -g wheel -m 0444 "$TMP" "$DEST"
rm -f "$TMP"
echo "installed $DEST"; ls -l "$DEST"
