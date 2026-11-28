#!/usr/bin/env bash
# Recompute every analysis from the complete run logs in runs/ and compare it with the stored results/.
# No GPU needed; needs runs/ (from scripts/run_experiments.sh, or the logs obtained from the author).
#   scripts/reanalyze.sh [output dir, default runs/reanalysis]
set -euo pipefail
cd "$(dirname "$0")/.."
OUT="${1:-runs/reanalysis}"
R="uv run --locked python -I"
one() { local f; shopt -s nullglob; f=("$1"/*.jsonl); shopt -u nullglob; [ ${#f[@]} -eq 1 ] || { echo "expected exactly one .jsonl in $1, found ${#f[@]}" >&2; exit 3; }; echo "${f[0]}"; }
[ -d runs/rtx5080/study1 ] || { echo "runs/ has no run logs: run scripts/run_experiments.sh first, or obtain the logs from the author." >&2; exit 2; }
F1=$(one runs/rtx5080/study1/q8_0); F1b=$(one runs/rtx5080/study1/q4_K_M); F2=$(one runs/stage1_graph/q8_0)
F3=$(one runs/study2/test); F4=$(one runs/stage3_visual/q8_0); F5=$(one runs/stage4_lean/test)
$R tools/analyze_study1.py --primary q8_0 --out "$OUT/study1" "$F1" "$F1b" > /dev/null
$R tools/analyze_graphcheck.py --out "$OUT/stage1" "$F2" > /dev/null
$R tools/analyze_study2.py --out "$OUT/study2" "$F3" > /dev/null
$R tools/analyze_visualgraph.py --out "$OUT/stage3" "$F4" > /dev/null
$R tools/analyze_lean.py "$F5" --study2 "$F3" --out "$OUT/stage4" > /dev/null
$R tools/report_extras.py --out "$OUT/extras.json" > /dev/null
$R tools/compare_results.py results "$OUT"
