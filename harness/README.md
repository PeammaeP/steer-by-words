# Steer by Words — Study 1 baseline harness (C0–C3 on SPG houses)

Status, 8 Nov 2026: runs end to end with mock models. **No real model has been called** (no API key in the build workspace). Every number produced so far is from mock models and describes the harness, not any AI model.

## Files

| File | Does |
|---|---|
| `spg.py` | Loads SPG `house.ndjson`, decodes strokes and part labels, part boxes, door/window clustering, the qualifying-house rule (120 houses) |
| `build.py` | 50×50 grid (y flipped, longer side = 40 cells), scene-graph relations, seeded split and edits, the four inputs C0–C3, grid image |
| `sketchagent_prompts.py` | SketchAgent's `system_prompt`, `sketch_first_prompt`, `gt_example`, copied verbatim (MIT licence inside) |
| `models.py` | Mock backends (oracle, name_follower, random, opposite, other_part, garbage) and an Anthropic Messages API client (HTTPS, temperature 0, disk cache, retries) |
| `score.py` | Parser, edit-success rule, failure classes; `PERP` switches on the stricter rule |
| `run.py` | Runs a set of edits under chosen inputs; writes `<run>.jsonl` (one line per call) and `<run>.config.json` (seed, rule, m, k, file hashes, dataset hash) |
| `validate.py`, `validate_all.sh` | 13 checks with mock models; planted faults that must make a check fail |

## Run

```bash
SPG="<path>/Perceptual Grouping/house.ndjson"
python3 -I run.py --spg "$SPG" --set test --conds C0,C1,C2,C3 --model mock:oracle --out runs/
python3 -I validate.py "$SPG" --rule deck          # exit 0 = all checks pass
./validate_all.sh "$SPG"                            # clean runs + every planted fault
# real model (not yet run):
export ANTHROPIC_API_KEY=...
python3 -I run.py --spg "$SPG" --set feasibility --conds C0 --model anthropic --model-id <pinned model id> --rule perp --out runs/
```

## Choices to know about

- Qualifying rule: all four parts present; door strokes and window strokes each form one cluster (boxes overlap or touch). Count 120; with growth 1/2/5/10% of sketch size: 127/129/146/177. The original script was lost; touching boxes reproduce the proposal's 120 and were chosen before any model output existed.
- Split (seed 20261104): 50 feasibility, 60 test, 10 spare. Test: 30 door-anchored, 30 window-anchored houses; 6 edits each (left of, right of, above, below, inside, between the door and the window).
- Message layout follows SketchAgent's edit mode: system prompt; user = `sketch_first_prompt` (concept house, its house example); assistant = the SPG sketch as stroke XML; user = grid image + "Please add {object} {relation} the {part} to the existing sketch of house." plus one added sentence asking for only the new strokes.
- Matches SketchAgent's chat edit (`chat_interface.py`, `edit_sketch_in_chat_add`, deterministic mode): message layout, system prompt and first prompt, the canvas (`create_grid_image` layout with no interior grid lines, stroke width 7, JPEG at PIL's default quality), temperature 0 and top_k 1 (`--top-k 0` omits top_k if a model rejects it).
- Deliberate differences, identical across C0–C3: (1) the image shows the original SPG polylines, where SketchAgent would draw Bezier fits of the stroke points; (2) stroke points are simplified (Douglas–Peucker, at most 16 per stroke, rounded to cells); (3) one added sentence asks for only the new strokes.
- The API client retries only transient errors (408, 429, 5xx, 529, network) and stops at once on any other HTTP error, printing the API's message.
- Scoring: added strokes' box from their control points. m = 0, k = 1 are provisional until fitted to raters.

## What the mock checks found (see the Progress 1 deck)

1. Under the proposal's rule a random placement succeeds 22.5% and a correct edit next to the wrong part 24.2% (360 test edits, C0). With `PERP` on: 7.8% and 2.8%; oracle 97.5% either way.
2. The oracle fails 9 of 360 test edits, on 7 houses with tiny, mislabelled or touching door/window parts (e.g. #55, #161, #566, #8).

## Change log

- 8 Nov 2026: canvas, stroke width, JPEG encoding and top_k brought in line with SketchAgent's chat edit (the 7 Nov version drew light interior grid lines, 3 px strokes and sent PNG); API client stops on non-transient errors; `--rule` and `--top-k` flags; run config logs sampling and rule. Mock results unchanged (mocks do not read the image).
