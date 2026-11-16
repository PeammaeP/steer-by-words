# AutoSketch vs Proposal A ("Steer by Words") — reading note, 4 Nov 2026

Written by Claude, an AI assistant, as an in-project reading. It is not an outside review.

## Verdict
- **AutoSketch** (Chin, Shen, Chiu, Shamir, Chen; SIGGRAPH Asia 2025; DOI 10.1145/3757377.3763828) does not pre-empt Proposal A and does not test H1 or H2.
  - It completes a partial sketch from a scene prompt while matching the user's stroke style.
  - A ControlNet guidance image plus stroke optimisation decides where new content goes.
  - The VLM (GPT-4o) only describes the style and writes code to adjust it.
- **Net effect on Proposal A:** a mild lift.
- **Real prior-work risk:** the paper that cites AutoSketch, Du, Xu, Yunis, Vinker, Shakhnarovich, "Teaching an Agent to Sketch One Part at a Time" (arXiv 2603.19500, March 2026). It is now cited in the deck.

## AutoSketch: what it shows (read in full: attached PDF, arXiv v3)
- **Evaluation set:** 10 sketches.
  - Metrics: DreamSim and DINO (input vs output) and VQAScore (prompt alignment).
  - Table 1: AutoSketch 0.290 / 0.591 / 0.788; DiffSketcher VQA 0.816; Gemini Co-Drawing VQA 0.804; first stage alone VQA 0.332.
- **User evaluation:** 20 pairwise comparisons, stated as rated by 25 participants each.
  - Table 2, style preferred: 94.29% vs SketchDreamer, 92.14% vs DiffSketcher.
  - Table 2, content preferred: 86.43% vs SketchDreamer, 55.71% vs DiffSketcher.
- **Manual completion:** 2 amateurs completed 2 sketches; content preference 50.00 vs 44.64.
- **Authors' own admission:** the visual and text metrics "do not accurately reflect the preservation of the content and style" (Sec. 6.2).
- **Structure given to the VLM:** input strokes are rendered blue and new strokes black, with the instruction "Do not modify blue line". This cue is never ablated.
- **Direct SVG editing by the VLM loses strokes:** VQA 0.331, against 0.788 when the VLM writes adjustment code instead (Table 3, Fig. 13).
- **Swapping the VLM:** GPT-4o, Gemini and Qwen3 give similar results (Table 1, Qwen3: 0.305 / 0.578 / 0.781).
- **Inputs:** CLIPasso outputs, traced sketches and OpenSketch designer sketches. None are amateur freehand drawings.
- **Speed and code:** about 8 min per completion on an RTX 4080; the authors list "non-interactive" as a limitation. The project page lists no code.
- **Our checks** (reasoning, not stated by the authors):
  - The Table 2 percentages fit 28 ratings per pair (N = 280 per baseline row, 56 for the manual row), not 25. Checked by script, with a control.
  - The text says "three comparative pairs" but lists two.
  - The first stage scores VQA 0.332 although the text says it "adequately represent[s] the content". So VQAScore seems sensitive to stroke style.
- **Citation:** the PDF's ACM block is a template placeholder (TOG 38(4), 2021). Cite as SIGGRAPH Asia 2025.

## Du et al. 2026 (full text read through Undermind's PDF reader; arXiv preprint)
- **Agent input each turn (§4):** the canvas render, a caption, the next part's description, and descriptions of earlier parts with their vector paths. This is close to our C1.
- **No ablation removes the part labels or the part structure.** The only ablations concern the RL setup (Table 1, Long-CLIP 0.281 / 0.286 / 0.298).
- **No placement or relation metric.** Editing is shown only qualitatively (Figs 1 and 9).
- **Unmeasured claim (§2.1):** "It also exhibits low spatial grounding accuracy", about SketchAgent.
- **User study (Prolific, 142 and 146 participants):** ours preferred over SketchAgent in 70% of step comparisons and 77.5% of final comparisons.
- **Data:** the source set ControlSketch has 35,000 sketches generated with SDXL and SDS, in 15 categories, with 2–5 parts each. These are synthetic, not human freehand. The final count of the part-annotated set is not stated.
- **Model:** Qwen3-VL-30B-A3B, fine-tuned with LoRA (SFT, then RL).
- **Stated limitations:** misplaced parts remain, it fails on unseen categories, and coordinate prediction is imprecise.
- **Implication for us:** the gap narrows. Part-structured agents exist, but none isolates whether part labels make edits land where people mean, training-free, on human freehand sketches.

## Supporting preprints (abstracts only, not read in full; not in the deck)
- **Sattigeri 2026** (arXiv 2609.13225): naming the target part raised VLM affordance accuracy by 0.32–0.63 for all 8 models.
- **Kaesberg et al. 2026** (arXiv 2608.21170): input-side scaffolds raised VLM spatial-planning accuracy by up to 34.0 points, through fewer grounding errors.
- **Wang et al. 2026** (arXiv 2606.08081): MLLM agents do not form partner-specific conventions in repeated reference games.

## Deck changes applied (4 Nov 2026, deck version 12, now 28 slides)
- **New slide 8, "Related Work: The Two Closest Recent Systems".** It compares AutoSketch [19], Du et al. [20] and this proposal on:
  - task and data;
  - who places new strokes;
  - the structure given to the model;
  - whether that structure is tested;
  - whether placement is scored.

  It adds a takeaway and a note on Du et al.'s unmeasured claim. Speaker notes hold a one-minute explanation.
- **Gap slide (9):** "Partly studied" gains "Recent systems never test the structure they add [19, 20]."
- **Changes slide (13):** new row, "Related work: added AutoSketch [19] and Du et al. [20]".
- **References:** [19] and [20] added. Footer numbers on slides 9–28 shifted by one.
- **Checks passed**, each shown to catch a planted fault:
  - render of all 28 slides;
  - CSS subset;
  - numbers and citations (20 references, all cited);
  - published files match the local files.

## Still to do (not slides)
- **Q&A prep:**
  - why not use AutoSketch;
  - why not train a part-aware agent;
  - why name parts rather than draw where;
  - why simple houses.
- **Future work:** a names-plus-code placement output, in the spirit of AutoSketch's code-based edits, if Study 1 shows that names fix grounding but not placement.
- **Docs:** the English and Thai proposal docs do not yet include these references.

## Search log
- **Searches run:**
  - Undermind semantic searches (2, papers from 2024 on);
  - the Undermind citation search on AutoSketch (4 citing records);
  - a web search for AutoSketch's venue.
- **Opened:** AutoSketch (full), Du et al. (full), and the abstracts of Kaesberg, Sattigeri, Wang and Shi.
- **Not checked:**
  - Google Scholar "cited by";
  - the ACM DL page;
  - CHI and UIST 2026 proceedings directly.

  The citation index is probably incomplete.
