#!/usr/bin/env bash
# Rebuild data/*.csv from the public PhonePe Pulse repo with the unchanged flatten_pulse.py.
# Pulse has since published 2026 Q3; the analysis window is the snapshot 2018 Q1 - 2026 Q2,
# so rows after 2026 Q2 are dropped (set LAST_Y / LAST_Q to move the window).
set -euo pipefail
cd "$(dirname "$0")/.."
LAST_Y=${LAST_Y:-2026}; LAST_Q=${LAST_Q:-2}
[ -d /tmp/pulse ] || git clone --depth 1 https://github.com/PhonePe/pulse.git /tmp/pulse
rm -rf /tmp/pulse_full; rm -f data/*.csv; mkdir -p data
python3 scripts/flatten_pulse.py /tmp/pulse/data /tmp/pulse_full
for f in /tmp/pulse_full/*.csv; do
  awk -F, -v y="$LAST_Y" -v q="$LAST_Q" 'NR==1 || ($2+0 < y) || ($2+0 == y && $3+0 <= q)' "$f" > "data/$(basename "$f")"
done
wc -l data/*.csv
