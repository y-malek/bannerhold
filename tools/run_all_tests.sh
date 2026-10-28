#!/bin/bash
# Run the full test series on the Godot core, one step at a time (each uses every CPU core).
# About 3.5 hours on 4 cores. Results: results/ and results/experiments/; then run tools/report.py.
set -e
cd "$(dirname "$0")/.."
step() { echo "=== $(date +%H:%M:%S) $*"; "$@"; }
step python3 tools/validate_data.py --quiet
step godot --headless --path . --script res://tests/run_tests.gd
step python3 tools/experiments.py baseline --tick 50 --runs 100
step python3 tools/experiments.py contracts --tick 50
step python3 tools/batch.py table --runs 100 --tick 100 --mode full --elites --json results/godot_full_elites_10hz.json
step python3 tools/timeline.py --runs 60 --tick 100 --json results/timeline.json
step python3 tools/experiments.py arena --n 120
step python3 tools/experiments.py retreat --n 300
step python3 tools/experiments.py boons --n 300
step python3 tools/experiments.py classes --n 300 --seed0 95000
step python3 tools/experiments.py levels --n 250
step python3 tools/experiments.py career
step python3 tools/experiments.py edicts --n 300
step python3 tools/experiments.py legends --n 250
step python3 tools/experiments.py match_items --n 250
step python3 tools/experiments.py match_items2 --n 250
step python3 tools/experiments.py conclave --runs 20
step python3 tools/report.py
echo "=== $(date +%H:%M:%S) done"
