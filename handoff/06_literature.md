# Literature: what each source supports, and how well it was checked

Check levels: **read 13 Nov** (primary source opened in this session), **read earlier** (in a dated project
document, not re-opened 13 Nov), **cited only** (in the deck's reference list; venue and year checked during the
20 Oct–4 Nov reviews according to those documents, not re-checked here). "Not found" in any search means not found
in those searches. It is not proof of absence.

## Core to the design

| Source | What it supports here | Check |
|---|---|---|
| Vinker et al., SketchAgent, CVPR 2025 (arXiv 2411.17673) | The format, prompts, canvas and controlled sampling the harness copies [L4]. Chat editing at 92% on 54 sketches, with no stated judging rule (motivation) [L4]. **Backbone dependence:** Claude 3.5 Sonnet was best [L1]. Llama-3.2-11B-Vision failed and copied the house example [L2]. Prompts were tuned on Claude [L3] | read 13 Nov (main text and supplementary) |
| SketchAgent code, github.com/yael-vinker/SketchAgent, commit 14c4043 (28 May 2025), MIT | Default model `claude-3-5-sonnet-20240620`; README to-do: "Add support of other backbone models (GPT4o, LLama3)" | read 13 Nov (local clone) |
| Du, Xu, Yunis, Vinker, Shakhnarovich, "Teaching an Agent to Sketch One Part at a Time", arXiv 2603.19500v2 (preprint) | Closest recent system, C1-like input. Fine-tunes Qwen3-VL-30B-A3B. No ablation without part labels; no placement metric. Notes LLMs' imprecise coordinates. Its SketchAgent baseline used Claude Sonnet 4.5 [L5] | read 13 Nov (targeted pages); full text read 4 Nov |
| Chin et al., AutoSketch, SIGGRAPH Asia 2025 | Does not pre-empt the study; never ablates its structure cue; does not score placement [L6] | read earlier (4 Nov, full PDF) |
| Li et al., SPG / SketchX-PRIS dataset, IEEE TIP 2019 | Study 1 data: part label on every stroke | dataset repo read 13 Nov; licence not stated |
| Zou et al., SketchyScene, ECCV 2018 | Study 2 data | cited only; licence and scene count not checked [U4] |
| Qwen3-VL README and model card; Qwen3-VL Technical Report (arXiv 2511.21631) | Recommended sampling [E12]; 256K context; Apache-2.0 [E13]. The technical report was **not** read | README and model card read 13 Nov |

## Quantization and structure-use (added 13 Nov for the precision ablation; read 13 Nov)

| Source | What it supports here | Check |
|---|---|---|
| Liu et al., "Quantization Hurts Reasoning?", COLM 2025 (arXiv 2504.04823); re-read 14 Nov: Table 5 (Qwen3-8B), §3.2, §4.1 (output length) | 8-bit and 4-bit weight-only near lossless on text reasoning; 3-bit sharp drops; harder tasks and smaller models degrade more [L9] | read 13 Nov (main text and appendix tables) |
| Sun et al., "Does Acceleration Cause Hidden Instability in Vision Language Models?" (arXiv 2503.06794v4) | Small aggregate drops hide many per-instance flips; W4 flips more than int8 on Qwen2.5-VL [L8]. Use flip metrics (DR/NDR), not only accuracy | read 13 Nov; venue not established, so treat as a preprint |
| Yang et al., Set-of-Mark (arXiv 2310.11441) | Weaker open LMMs "can hardly interpret the marks" (hypothesis HP2b) [L10] | read 13 Nov (§2.1, §6) |

| He et al., "Defeating Nondeterminism in LLM Inference", Thinking Machines Lab blog, 10 Sep 2025 (not peer reviewed) | Batch-size-dependent numerics make outputs vary with server load; motivates one request at a time [L11] | read 14 Nov |

Transfer limits: these used AWQ/GPTQ/int8 (not GGUF k-quants), text reasoning or VQA (not coordinate drawing), and
visual marks (not text tags). Use them to motivate hypotheses, not to predict effect sizes. The expected findings
built on them are in `07_precision_ablation.md` §6.

## Grounding and spatial reasoning (motivation; cited only)

Set-of-Mark (Yang et al., 2023 preprint); Johnson et al., scene graphs to images (CVPR 2018); LayoutGPT (Feng et al.,
NeurIPS 2023); Shiri et al., spatial reasoning of LMMs (EMNLP 2024): boxes raised GPT-4V 56.30 → 81.67 and lowered
Gemini 49.02 → 38.00 on multi-step questions; Kamath et al., What's "up" (EMNLP 2023): 18 VLMs poor on basic
relations, BLIP 56% vs people 99%; GenEval (Ghosh et al., NeurIPS 2023): a centre-and-margin rule agreed with people
82.3%. Co-sketching: CoSketcher (Mei et al., Pacific Graphics 2025); collabdraw (Fan et al., C&C 2019); SketchFlex
(Lin et al., CHI 2025). Reference and pointing: Clark & Wilkes-Gibbs 1986; Brennan & Clark 1996; Bolt 1980;
DirectGPT (Masson et al., CHI 2024); Oh et al., CHI 2018. Segmentation for real use: Tang et al., SIGGRAPH 2025.
Scene-graph survey: Chang et al., IEEE TPAMI 2021 (the professor's pointer). Full list:
`sources/proposal_deck_v14_text.md`, slides 28–29.

## Supporting preprints (abstracts only, 4 Nov; not in the deck)

Sattigeri 2026 (arXiv 2609.13225): naming the target part raised VLM affordance accuracy for 8 models. Kaesberg et
al. 2026 (arXiv 2608.21170): input-side scaffolds raised VLM spatial-planning accuracy, through fewer grounding
errors. Wang et al. 2026 (arXiv 2606.08081): MLLM agents do not form partner-specific conventions. **Read the full
texts before citing any of these.**

## What the literature implies for the migration (INFERENCE)

1. The study's C0 level depends strongly on the backbone [L1–L3]. A result with Qwen3-VL-8B describes that model.
   It must not be compared with SketchAgent's Claude numbers as if they were the same condition.
2. A small open backbone can fail at the format itself or copy the in-context example [L2]. The pilot must measure
   parse rate and copying before H1 can be tested (D5, D6).
3. Du et al. fine-tune a 30B Qwen3-VL to sketch at all and still report imprecise coordinates [L5]. Expect weaker
   placement from an untrained 8B model; this is a hypothesis, not a measurement.

## Literature tasks left

- Read the Qwen3-VL technical report's grounding and coordinate sections before interpreting Qwen errors.
- Search for zero-shot open-VLM results on SketchAgent-style drawing published after Nov 2025 (none checked).
- Check the SketchyScene licence (U4).
