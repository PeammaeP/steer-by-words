# Steer by Words

**Do semantic labels and spatial relations help a vision–language model place sketch edits?**

Course project for JAIST I665E Human–AI Interaction Exercise II (2026).

### Overview

Language-driven sketch editing requires vision–language models (VLMs) to translate natural language instructions into geometrically correct drawing actions.

This study investigates whether explicit semantic and spatial structure improves this process. Using Qwen3-VL-8B-Instruct and SketchAgent's stroke-based editing protocol, we evaluate three types of information:

- **Semantic information:** part and object labels.
- **Spatial information:** object bounding boxes.
- **Relational information:** textual relations, JSON scene graphs, visual graphs, and compact graphs.

Controlled comparisons and corrupted-content conditions distinguish the benefits of structured information from the benefits of its correctness. A length-matched filler additionally examines the effect of added context.

The repository provides the evaluation framework, experimental configurations, pre-registered plans, analysis scripts, and stored results.

## Results
We conducted five pre-registered paired experiments across two sketch datasets, comprising 760 distinct editing tasks and 8,640 scored model calls (7,200 primary 8-bit calls and 1,440 exploratory 4-bit calls).

| Dataset | Sketches | Editing tasks |
|---|---:|---:|
| SPG | 60 | 360 |
| SketchyScene | 100 | 400 |
| **Total** | **160** | **760** |

The primary metric is strict spatial placement accuracy, which evaluates direction, proximity, and perpendicular-axis overlap.
All results in the following table are obtained using the 8-bit model.

| Comparison | Dataset | Δ (pp) | 95% CI | p-value |
|---|---|---:|---:|---:|
| **Semantic Grounding** | | | | |
| Correct labels vs. neutral identifiers | SPG | **+10.8** | [5.0, 16.4] | <0.001 |
| Correct labels vs. neutral identifiers | SketchyScene | **+15.5** | [10.0, 20.8] | <0.001 |
| **Relational Grounding** | | | | |
| Textual relations vs. semantic labels | SPG | −2.8 | [−8.3, 2.8] | 0.340 |
| Full JSON graph vs. labels and boxes | SPG | **−6.9** | [−11.7, −2.2] | 0.019 |
| Full JSON graph vs. semantic labels | SketchyScene | **−8.0** | [−13.2, −2.8] | 0.009 |
| Visual relation arrows vs. drawn boxes | SPG | +0.8 | [−5.8, 7.5] | 0.850 |
| Compact graph vs. semantic labels (repeated targets) | SketchyScene | +4.0 | [−3.0, 11.0] | 0.680 |
| **Referential Ambiguity** | | | | |
| Full-graph effect: repeated vs. unique targets | SketchyScene | −2.0 | [−12.5, 8.5] | 0.780‡ |
| **Information Correctness** | | | | |
| Correct vs. shuffled semantic labels | SPG | **+12.2** | [7.2, 17.2] | <0.001† |
| Correct vs. shuffled semantic labels | SketchyScene | **+17.0** | [12.0, 22.0] | <0.001† |
| Correct vs. inverted JSON relations | SPG | +2.5 | [−1.7, 6.7] | 0.350 |
| Correct vs. inverted JSON relations | SketchyScene | −3.0 | [−7.2, 1.2] | 0.260† |
| Correct vs. inverted visual relations | SPG | −3.6 | [−9.2, 1.9] | 0.470 |
| Correct vs. inverted compact relations (repeated targets) | SketchyScene | +2.5 | [−4.0, 9.0] | 0.680 |
| **Additional Context** | | | | |
| Length-matched filler vs. semantic labels | SketchyScene | −4.8 | [−9.8, 0.2] | 0.250 |

**Note:** Δ denotes the paired difference in strict placement accuracy in percentage points (pp). Confidence intervals are estimated using sketch-level cluster bootstrapping (10,000 resamples). Bold values indicate statistically significant differences under the reported tests. All p-values are Holm-adjusted within each experiment unless otherwise indicated.

- † Unadjusted pre-registered manipulation check.
- ‡ Within-scene permutation test.
- Non-significant differences do not establish equivalence.

### Key Findings

- **Semantic labels improve spatial placement.** Correct labels increase accuracy by 10.8 percentage points in SPG and 15.5 percentage points in SketchyScene. Shuffling labels removes these gains.

- **Explicit spatial relations provide no reliable additional benefit.** None of the four relational representations significantly improves placement accuracy over its corresponding control.

- **Full scene graphs can degrade performance.** Full JSON scene graphs reduce accuracy by 6.9 and 8.0 percentage points under the primary analysis.

- **Relational correctness does not reliably improve placement.** Correct relations do not significantly outperform inverted relations across the evaluated formats.

- **Referential ambiguity remains unresolved.** Full scene graphs provide no reliable greater benefit for repeated-object references than for unique references.

- **Inference variability remains substantial.** Repeated evaluations of identical inputs change 21% of individual placement outcomes despite greedy decoding.

## Limitations

- Evaluation is limited to one vision–language model and two sketch datasets.
- The geometric placement metric has not been validated against human judgements.
- Semantic labels and spatial representations are derived from dataset annotations rather than automatically extracted.
- Editing instructions are template-based, and no user study was conducted.
- Non-significant differences do not establish equivalence between representations.
- The cause of performance degradation under full scene graphs remains unresolved.

### Takeaway

The benefits of structured representations in visual understanding do not necessarily transfer to geometric action generation.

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
   `results/`. The analysis scripts deterministically reproduce the reported statistics from the original run logs. The original run logs are not redistributed because they contain       dataset-derived content. New model runs may produce different individual outputs despite fixed seeds and greedy decoding.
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
