#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-only
# The family's sprite sheets (Content/Items/avionics_{olive,navy,black}.png): render_sheets.py writes each sheet's page on
# black and on white, headless Firefox renders them (the fonts come from Google Fonts), render_sheets.py packs them.
#   tools/sprites/family/make_sheets.sh
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cd "$here"
size="$(python3 render_sheets.py html "$work")"
for page in "$work"/sheet_*_[bw].html; do
  prof="$(mktemp -d -p "$work")"
  timeout 150 nice -n 19 firefox --headless --no-remote --profile "$prof" --screenshot "${page%.html}.png" --window-size="${size/x/,}" "file://$page" >/dev/null 2>&1
  rm -rf "$prof"
done
python3 render_sheets.py pack "$work"
cp "$work"/avionics_*.png "$here/../../../Content/Items/"
ls "$here/../../../Content/Items/"avionics_*.png
