#!/bin/sh
set -eu
cd "$(dirname "$0")"
PY="${1:-.venv/bin/python}"
OUT="${2:-evidence/recheck}"
mkdir -p "$OUT"
"$PY" environment.py > "$OUT/environment.txt"
"$PY" -m unittest -v > "$OUT/tests.txt" 2>&1
"$PY" stress.py > "$OUT/stress.txt"
"$PY" acceptance.py > "$OUT/accuracy.jsonl"
"$PY" benchmark.py > "$OUT/benchmark.txt"
mkdir -p .wheels
for n in 3000 6000; do
    "$PY" large_benchmark.py .wheels/"$n".jpg --generate "$n"
    "$PY" large_benchmark.py .wheels/"$n".jpg > "$OUT/perf-$n.txt"
done
