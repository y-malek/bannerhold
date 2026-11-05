#!/bin/bash
# Run the full test series on the Godot core, one step at a time (each uses every CPU core).
# About 3.5 hours on 4 cores. Results: results/ and results/experiments/; then run tools/report.py.
set -e
cd "$(dirname "$0")/.."
# GODOT and PYTHON override the commands (Windows has no python3 in Git Bash by default).
GODOT="${GODOT:-godot}"
PY="${PYTHON:-$(command -v python3 || command -v python)}"
export GODOT
step() { echo "=== $(date +%H:%M:%S) $*"; "$@"; }
step "$PY" tools/validate_data.py --quiet
step "$PY" tests/art_tools/test_art_tools.py
step "$GODOT" --headless --path . --script res://tests/run_tests.gd
step "$PY" tools/experiments.py baseline --tick 50 --runs 300
step "$PY" tools/experiments.py contracts --tick 50
step "$PY" tools/experiments.py economy --only base --n 100
step "$PY" tools/batch.py table --runs 100 --tick 100 --mode full --elites --json results/godot_full_elites_10hz.json
step "$PY" tools/batch.py table --runs 100 --tick 100 --mode full --json results/godot_full_10hz.json
step "$PY" tools/experiments.py elites --tick 50 --runs 300 --seed0 600000
step "$PY" tools/timeline.py --runs 60 --tick 100 --json results/timeline.json
step "$PY" tools/experiments.py arena --n 120
step "$PY" tools/experiments.py retreat --n 300
step "$PY" tools/experiments.py boons --n 300
step "$PY" tools/experiments.py classes --n 300 --seed0 95000
step "$PY" tools/experiments.py levels --n 250
step "$PY" tools/experiments.py career
step "$PY" tools/experiments.py edicts --n 300
step "$PY" tools/experiments.py legends --n 250
step "$PY" tools/experiments.py match_items --n 250
step "$PY" tools/experiments.py match_items2 --n 250
step "$PY" tools/experiments.py conclave --runs 20
step "$PY" tools/report.py
echo "=== $(date +%H:%M:%S) done"
