#!/usr/bin/env bash
# Every model run of the study, in the order it was run, with the same gates (about 74 h of model time on one
# NVIDIA GB10). Needs the datasets (data/README.md) and a running Ollama server (scripts/serve_ollama.sh).
# Each step runs a committed config; never edit a config after it has produced outputs.
#   scripts/run_experiments.sh [study1|stage1|study2|stage3|stage4|all]
set -u
cd "$(dirname "$0")/.."
R="uv run --locked python -I"
SPG="$(pwd)/data/SketchX-PRIS-Dataset/Perceptual Grouping/house.ndjson"
ts() { date -u +%FT%TZ; }
step() { echo "== $* $(ts)"; "$@"; rc=$?; echo "   exit=$rc"; return $rc; }
one() { local f; shopt -s nullglob; f=("$1"/*.jsonl); shopt -u nullglob; [ ${#f[@]} -eq 1 ] || { echo "STOP: expected exactly one .jsonl in $1, found ${#f[@]}" >&2; exit 3; }; echo "${f[0]}"; }
probe_ok() {  # $1 = calls log, $2 = expected calls: thinking must be off and prompts within the context window
  python3 - "$1" "$2" <<'PY'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
print('probe calls', len(rows), [(r['cond'], r['done_reason'], r['prompt_eval_count'], r['thinking_chars']) for r in rows])
sys.exit(1 if len(rows) != int(sys.argv[2]) or any(r['thinking_chars'] > 0 or r['prompt_eval_count'] >= 0.9 * 16384 for r in rows) else 0)
PY
}
decision() { python3 -c "import json,sys; print(json.load(open(sys.argv[1]))['decision'])" "$1"; }

study1() {  # Study 1 (houses): probes, determinism check, pilot gate, then 8-bit (primary) and 4-bit runs
  for p in q8_0 q4_K_M; do step $R harness/run_config.py config/rtx5080/00_probe_$p.json || exit 1; done
  for p in q8_0 q4_K_M; do for k in 1 2; do step $R harness/run_config.py config/rtx5080/01_determinism_$p.json; done
    step $R tools/compare_runs.py $(ls runs/rtx5080/determinism/$p/*.jsonl | tail -2); done   # exit 2 = a noise floor, recorded
  step $R harness/run_config.py config/rtx5080/02_pilot_q8_0.json || exit 1
  J=$(one runs/rtx5080/pilot/q8_0) || exit 3
  step $R tools/pilot_decision.py --spg "$SPG" --out runs/rtx5080/pilot/pilot_decision.json "$J"
  step $R harness/run_config.py config/rtx5080/03_pilot_q4_K_M.json
  [ "$(decision runs/rtx5080/pilot/pilot_decision.json)" = GO ] || { echo "STOP: pilot decision is not GO (a finding, not an error)"; exit 0; }
  step $R harness/run_config.py config/rtx5080/04_study1_q8_0.json
  step $R harness/run_config.py config/rtx5080/05_study1_q4_K_M.json
}
stage1() {  # JSON scene graph on the same 360 house edits
  step $R harness/run_graph.py config/stage1_graph/01_probe_q8_0.json || exit 1
  step $R harness/run_graph.py config/stage1_graph/02_graphcheck_q8_0.json
}
study2() {  # SketchyScene scenes: probe, pilot gate, then 400 edits x 5 inputs
  step $R harness/run_scenes.py config/study2/02_probe_q8_0.json || exit 1
  probe_ok runs/study2/probe/cache_ollama/calls_log.jsonl 5 || { echo "STOP: probe check failed"; exit 1; }
  step $R harness/run_scenes.py config/study2/03_pilot_q8_0.json || exit 1
  J=$(one runs/study2/pilot) || exit 3
  step $R tools/pilot_decision_scenes.py --out runs/study2/pilot/pilot_decision.json "$J"
  [ "$(decision runs/study2/pilot/pilot_decision.json)" = GO ] || { echo "STOP: pilot decision is not GO (a finding, not an error)"; exit 0; }
  step $R harness/run_scenes.py config/study2/04_study2_q8_0.json
}
stage3() {  # the scene graph drawn on the canvas, same 360 house edits
  step $R harness/run_visual.py config/stage3_visual/01_probe_q8_0.json || exit 1
  probe_ok runs/stage3_visual/probe/cache_ollama/calls_log.jsonl 3 || { echo "STOP: probe check failed"; exit 1; }
  step $R harness/run_visual.py config/stage3_visual/02_visual_q8_0.json
}
stage4() {  # compact graph and length-matched filler, same 400 scene edits
  step $R harness/run_lean.py config/stage4_lean/01_probe_q8_0.json || exit 1
  probe_ok runs/stage4_lean/probe/cache_ollama/calls_log.jsonl 4 || { echo "STOP: probe check failed"; exit 1; }
  step $R harness/run_lean.py config/stage4_lean/02_lean_q8_0.json
}
case "${1:-all}" in
  study1|stage1|study2|stage3|stage4) "$1" ;;
  all) study1; stage1; study2; stage3; stage4 ;;
  *) echo "usage: $0 [study1|stage1|study2|stage3|stage4|all]"; exit 2 ;;
esac
echo "== done $(ts)"
