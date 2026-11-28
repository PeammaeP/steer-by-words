# Steer by Words

**Do semantic labels and spatial relations help a vision–language model place sketch edits?**
Course project for JAIST I665E Human–AI Interaction Exercise II (2026), by THABUA Mahannop.

A user asks an AI co-sketcher to *"add a cloud right of the window"*. The model (Qwen3-VL-8B-Instruct, run locally with
Ollama, zero-shot, greedy decoding) answers with new strokes on SketchAgent's 50 × 50 grid (Vinker et al., CVPR 2025).
An automatic rule checks whether the new strokes are where the request says. This repository holds the system that
builds the model's input, calls the model, scores the answer and analyses the results, together with the run configs,
the pre-registered plans and the stored results.

The question is whether giving the model more explicit structure helps: part or object **names**, **bounding boxes**,
and **relations** between objects (a text list, a JSON scene graph, a graph drawn on the canvas, or a compact graph).
Within each comparison only the input changes. Corrupted controls (shuffled names, inverted relations, a
length-matched filler) test whether the *content* of the added information matters.

## Results

Five pre-registered experiments, 8,640 scored model calls, two datasets: 60 SPG house sketches (360 edits) and 100
SketchyScene scenes (400 edits). Metric: strict placement accuracy (correct direction, close enough, and overlapping the
target on the perpendicular axis). Differences are in percentage points with 95% cluster-bootstrap intervals; p values
are Holm-adjusted within each experiment unless marked.

| Comparison (same edits, only the input changes) | Difference, pp [95% CI] | p |
|---|---|---|
| H1 names vs neutral ids, houses | +10.8 [5.0, 16.4] | <.001 |
| H1s names vs neutral ids, scenes | +15.5 [10.0, 20.8] | <.001 |
| names vs shuffled names, houses (check) | +12.2 [7.2, 17.2] | <.001 (uncorrected) |
| names vs shuffled names, scenes (check) | +17.0 [12.0, 22.0] | <.001 (uncorrected) |
| H2 + text relations vs names, houses | −2.8 [−8.3, 2.8] | .34 |
| G-A + JSON graph vs names + boxes, houses | −6.9 [−11.7, −2.2] | .019 |
| H2s + JSON graph vs names, scenes | −8.0 [−13.2, −2.8] | .009 |
| V-A + drawn arrows vs drawn boxes, houses | +0.8 [−5.8, 7.5] | .85 |
| H-L1 + compact graph vs names, repeated targets | +4.0 [−3.0, 11.0] | .68 |
| G-B true vs inverted JSON, houses | +2.5 [−1.7, 6.7] | .35 |
| true vs inverted JSON, scenes (check) | −3.0 [−7.2, 1.2] | .26 (uncorrected) |
| V-B true vs inverted arrows, houses | −3.6 [−9.2, 1.9] | .47 |
| H-L2 true vs inverted compact graph, repeated | +2.5 [−4.0, 9.0] | .68 |
| H-L3 length-matched filler vs names, scenes | −4.8 [−9.8, 0.2] | .25 |
| H3 repeated − unique targets, scenes | −2.0 [−12.5, 8.5] | .78 (permutation) |

**Reading.** Correct names helped in both datasets, and shuffling them removed the gain. The relations we tested gave no
reliable additional gain, and full JSON scene graphs lowered accuracy; the cause of that decrease is not established.
True and inverted relations scored alike, which is no reliable evidence that their content improved placement; it is
not evidence of equivalence. Scope: one model, zero-shot, placement only, no user study. Identical inputs run twice
changed success on 21% of edits (aggregate 43.8% vs 41.8%), so single outputs vary. Full numbers: `results/`.

## Repository map

| Path | Content |
|---|---|
| `harness/` | The system: input builders for houses (`build.py`) and scenes (`scenes.py`), graph inputs (`graph_inputs.py`, `visual_graph.py`, `lean.py`), SketchAgent's prompts (`sketchagent_prompts.py`, MIT), the Ollama client (`ollama_backend.py`), the scoring rule (`score.py`), run entry points (`run_config.py`, `run_graph.py`, `run_scenes.py`, `run_visual.py`, `run_lean.py`), tests |
| `config/` | One committed JSON per run; a run is fully defined by its config (model digest, decoding, inputs, output folder, gate) |
| `tools/` | Pilot gates, the pre-registered analyses (`analyze_*.py`), `report_extras.py`, `compare_results.py`, dry-run and diagnosis tools |
| `scripts/` | `check_offline.sh` (no GPU), `serve_ollama.sh`, `run_experiments.sh` (all model runs), `reanalyze.sh` (recompute and compare) |
| `results/` | Stored analysis outputs (aggregates only) |
| `handoff/` | Pre-registrations (`07`, `10`, `11`, `13`, `17`), results reports (`09`, `12`, `14`, `15`, `18`), decisions and changelog |
| `report/` | LaTeX source of the final report; its figures and tables are generated from `results/` |
| `data/README.md` | How to fetch the two datasets (not included) |

## Reproduce

Requirements: Linux, Python ≥ 3.12 and [uv](https://docs.astral.sh/uv/); for model runs, Ollama 0.40.16 and an NVIDIA
GPU (the study used one NVIDIA GB10; the 8-bit model file is about 10 GB, and every run used a 16,384-token context).

1. **Install.** `uv sync --locked`
2. **Data.** Fetch SPG and SketchyScene-7k as in `data/README.md` and check the sha256 sums. Neither dataset may be
   redistributed here: SPG states no licence, and SketchyScene is CC BY-NC-SA 3.0.
3. **Checks without a GPU** (minutes): `scripts/check_offline.sh` runs the unit tests, the harness self-check with six
   planted faults, and dry runs of every experiment against mock models. Mock outputs test the plumbing only.
4. **Model runs** (about 74 h of model time in total; the study's runs took 6–25 h each):
   ```
   scripts/serve_ollama.sh                      # in one terminal
   ollama pull qwen3-vl:8b-instruct-q8_0        # and -q4_K_M for Study 1's 4-bit run
   scripts/run_experiments.sh all               # or study1 | stage1 | study2 | stage3 | stage4
   ```
   Every config pins the model digest (`cc61569a6185` for 8 bit); a run refuses to start if the pulled model differs,
   and Study 1 and Study 2 refuse to start without a GO from their pilot gates. Use only `qwen3-vl:8b-instruct-*` tags:
   the plain `qwen3-vl:8b` tag is the Thinking model.
5. **Analysis.** `scripts/reanalyze.sh` recomputes every analysis from the run logs and compares the result with
   `results/`. The seeds are fixed, so the numbers match exactly.
6. **Report figures and tables.** `uv run --no-project --with matplotlib --with numpy python report/figs/report/make_report_figures.py`
   rebuilds them from `results/` (see `report/README.md`).

Expect run-to-run variation even with greedy decoding (21% of single outcomes changed in our re-run of identical
inputs); aggregate rates and the confirmatory conclusions are what a reproduction should be compared on.

## Pre-registration

Each experiment's plan was committed to this repository before its first model call: Study 1 (plan dated 14 Nov,
committed 16 Nov 2026), Stage 1 and Study 2 (19 Nov), Stage 3 (19 Nov UTC), Stage 4 (22 Nov); see `git log` and
`handoff/`. This is an internal record, not an external registry; later plans were written knowing earlier results.
Deviations are logged in `handoff/DECISIONS.md` (for example, the GB10 server instead of an RTX 5080, and the output
limit raised from 3,000 to 4,096 tokens after Study 1).

## Use of AI tools

The code, the runs, the analyses and the documents were produced with AI coding agents (Claude, Anthropic; in a
Claude workspace and in OpenResearch) working under the author's direction. The author set the questions, made the
design and scope decisions recorded in `handoff/DECISIONS.md`, and reviewed the results.

## Credits

SketchAgent prompts and canvas format: Vinker et al., CVPR 2025 (MIT licence; notice in `harness/sketchagent_prompts.py`).
Data: SPG (Li et al., IEEE TIP 2019) and SketchyScene (Zou et al., ECCV 2018). Model: Qwen3-VL (Bai et al., 2025).
