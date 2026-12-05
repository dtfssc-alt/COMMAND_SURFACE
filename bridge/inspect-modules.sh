#!/bin/bash
# Read-only discovery. No network, no edits, no privilege escalation.
set -eu
app="${1:-/Applications/Logic Pro.app}"
if [ ! -d "$app/Contents" ]; then
  printf 'Logic Pro not found: %s\nPass the app path as the first argument.\n' "$app" >&2
  exit 1
fi
printf 'COMMAND SURFACE — local module inventory\n'
/usr/libexec/PlistBuddy -c 'Print :CFBundleShortVersionString' "$app/Contents/Info.plist" 2>/dev/null || true
/usr/bin/find "$app/Contents" -type d \( -iname '*Logic*Remote*.bundle' -o -iname '*TouchOSC*.bundle' -o -iname '*Mackie*.bundle' \) -print0 |
while IFS= read -r -d '' bundle; do
  printf '\nMODULE: %s\n' "${bundle#"$app/"}"
  plist="$bundle/Contents/Info.plist"
  if [ ! -f "$plist" ]; then continue; fi
  exe=$(/usr/libexec/PlistBuddy -c 'Print :CFBundleExecutable' "$plist" 2>/dev/null || true)
  case "$exe" in ''|*/*|..|.) continue;; esac
  bin="$bundle/Contents/MacOS/$exe"
  if [ ! -f "$bin" ]; then continue; fi
  printf 'Candidate public-facing command strings (not protocol specification):\n'
  LC_ALL=C /usr/bin/strings -a "$bin" | LC_ALL=C /usr/bin/grep -E '^/cs/[A-Za-z0-9_/.-]+$' | /usr/bin/sort -u | /usr/bin/grep -Ei 'transport|key.?command|marker|navigation|cycle|click' || true
done
prefs="$HOME/Library/Preferences/com.apple.logic.pro.cs"
if [ -f "$prefs" ]; then
  printf '\nController preference file exists (contents not read).\n'
  /usr/bin/file -b "$prefs"
else
  printf '\nLegacy controller preference path not found.\n'
fi
printf '\nNo files changed. Strings do not establish executable commands.\n'
