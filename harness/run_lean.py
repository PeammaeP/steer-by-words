"""Stage 4 entry point (22 Nov 2026; handoff/17_prereg_leangraph.md).

    python3 -I harness/run_lean.py config/stage4_lean/<experiment>.json

Runs run_scenes.main with the lean-graph conditions added (in memory only; run_scenes.py and scenes.py are not
edited). Same fixed run contract, config keys, gate and row format as Study 2.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lean        # noqa: E402
import run_scenes  # noqa: E402
import scenes      # noqa: E402

if __name__ == '__main__':
    if len(sys.argv) != 2:
        raise SystemExit('usage: python3 -I harness/run_lean.py config/stage4_lean/<experiment>.json')
    scenes.CONDS = tuple(scenes.CONDS) + lean.CONDS
    scenes.build_input = lean.build_input
    run_scenes.main(sys.argv[1])
