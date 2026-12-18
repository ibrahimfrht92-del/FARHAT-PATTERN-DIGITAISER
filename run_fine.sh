#!/bin/sh
# Run from the repo root in the pinned environment. The before logs are bundled.
set -eu
mkdir -p evidence/v111
for suite in small sensor fill direct cut; do
    dest="evidence/v111/after-$suite.jsonl"
    python fine_trials.py "$suite" > "$dest.tmp"
    mv "$dest.tmp" "$dest"
done
python fine_report.py > evidence/v111/metrics.md
