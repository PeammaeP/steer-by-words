#!/usr/bin/env bash
# Checks that need no GPU and no model: unit tests, the harness self-check with planted faults, and dry runs of
# every experiment queue against mock models. Steps that need a dataset are skipped, with a note, when it is absent.
# Mock outputs test the plumbing only; never report them as results.
set -euo pipefail
cd "$(dirname "$0")/.."
R="uv run --locked python -I"
SPG="$(pwd)/data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson"
SCR="$(mktemp -d)"
uv sync --locked
echo "== unit tests"; $R -m unittest discover -s harness/tests
if [ -f "$SPG" ]; then
  echo "== harness self-check (2 clean runs must pass, 6 planted faults must be caught)"
  uv run --locked ./harness/validate_all.sh "$SPG"
  if git diff --quiet -- harness/logs; then echo "PASS harness/logs reproduced byte for byte"; else echo "NOTE harness/logs differ from the committed copy (git diff harness/logs)"; fi
  echo "== dry run, Study 1 queue (mock Ollama servers)"; $R tools/dryrun_queue.py config/rtx5080 "$SCR/rtx5080"
  echo "== dry run, Stage 1"; $R harness/run_graph.py config/stage1_graph/00_dryrun_mock.json
  echo "== dry run, Stage 3"; $R harness/run_visual.py config/stage3_visual/00_dryrun_mock.json
else
  echo "SKIP: SPG dataset not present (see data/README.md)"
fi
if [ -d data/SketchyScene/derived ] && [ -d data/SketchyScene/SketchyScene-7k ]; then
  echo "== dry runs, Study 2 and Stage 4"
  $R harness/run_scenes.py config/study2/00_dryrun_oracle.json
  $R harness/run_scenes.py config/study2/01_dryrun_namefollower.json
  $R harness/run_lean.py config/stage4_lean/00_dryrun_oracle.json
else
  echo "SKIP: SketchyScene not present (see data/README.md)"
fi
echo "== offline checks finished"
