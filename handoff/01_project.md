# Project: Steer by Words — design, history and decisions so far

Sources: `sources/proposal_deck_v14_text.md` (final proposal, 29 slides, 4 Nov), `sources/progress1_deck_v11_text.md`
(Progress 1, 15 slides, prepared for 9 Nov), `sources/I665E_ProposalA_redesign_2026-11-04.md`,
`sources/I665E_AutoSketch_review_2026-11-04.md`, `sources/I665E_proposals_script_2026-10-28.md`, `harness/README.md`.
Claim IDs in brackets refer to `02_evidence_ledger.md`.

## 1. Context

- **Course:** JAIST I665E Human–AI Interaction Exercise II, theme "AI for Drawing", Prof. Xie [P1]. The course asked how users can steer AI. Course milestones on the 4 Nov schedule: proposal plus check (4 Nov), working system (13 Nov), pilot results (18 Nov), final talk (25 Nov), report (2 Dec, TBC). Progress 1 later moved to 9 Nov [P5]; the other dates are UNKNOWN [U2].
- **Owner's goal:** a course project that can lead to a publication and fits the owner's theme: when does explicit relational structure improve a model's behaviour? [P6]. The owner's main research is graph ML and relational deep learning. This project is the HCI-side test of that theme.
- **Owner's working style** (from the project instructions in `sources/project_instructions.md`): evidence first; label verified facts, inferences, hypotheses and speculation; prefer diagnostic findings over new architectures; null results are findings; no fabricated citations; strong baselines; pre-registered analyses.

## 2. History (dated)

| Date (2026) | What happened | Source |
|---|---|---|
| 20 Oct | List of 19 drawing-assistance papers supplied | `sources/drawing_research_papers.md` |
| 21 Oct | Three-paper comparison presented: SketchAgent (CVPR 2025), SketchFlex (CHI 2025), GapFill (CHI 2026) | memory (STATED) |
| 28 Oct | Three proposals presented: A "steer by words", B "steer by drawing" (pig and duck facing direction), C "steer the timing" (pause-triggered help) | proposals script |
| early Nov | Proposal A chosen as the final proposal, for its focus on semantic relationships [P2] | memory (STATED) |
| 3–4 Nov | AutoSketch and Du et al. 2026 read; the closest-work slide added | AutoSketch review |
| 4 Nov | Professor's feedback: no app, use datasets [P3]. Redesign: Study 2 on SketchyScene, Study 3 as an online request form [P4]. Final proposal deck v14 | redesign doc |
| 7–8 Nov | Study 1 harness built and validated with mock models. 8 Nov: canvas, stroke width, JPEG and top_k aligned with SketchAgent's chat edit | `harness/README.md` |
| 8–9 Nov | Progress 1 deck v11 for the 9 Nov talk; numbers checked by `harness/checks/numcheck_progress.py` | Progress 1 deck |
| 13 Nov | Harness re-run (identical logs); this handoff; Ollama backend added (mock-tested) | this package |
| 13 Nov | Owner's decisions: professor approved the proposal; Qwen3-VL-8B Instruct only (no commercial model, budget); precision ablation added; dataset-based studies continue; Study 3 waits for volunteers; no exclusion rule or raters yet | `DECISIONS.md` [P8] |
| 14 Nov | Owner's decisions: perp is the primary rule; Progress 2 on 18 Nov; the precision design and the floor rule delegated to Claude; the GB10 servers are not available yet. Two-phase plan (RTX 5080 now, GB10 later), floor rule, gate and analysis tools added | `DECISIONS.md` [P9]; `08_plan_to_18Nov.md` |

## 3. Research questions and hypotheses (unchanged since 4 Nov)

| ID | Question | Hypothesis (can fail; a null result is reported as a finding) |
|---|---|---|
| RQ1 Grounding | Do names on parts and objects raise spatial-edit success? | H1: names beat the baseline, mainly through fewer wrong-part errors |
| RQ2 Relations | Does a scene graph (names + relations) add value beyond names? | H2: relations help on edits that need them (two-part edits; ambiguous anchors) |
| RQ3 Ambiguity | Does the value of relations grow when a name fits several objects? | H3: larger C2−C1 gain for repeated anchors (two trees) than unique ones |
| RQ4 Real requests | Do the effects hold for requests people write? | H4: names and relations still help, scored against the person's ghost target |
| Check | Are the names used? | Shuffled names (C3) score below correct names (C1) |

## 4. The four inputs (only the tags change)

| Input | What the model receives |
|---|---|
| C0 Baseline | Canvas image + each stroke as grid points with a neutral tag: `<id>stroke 2</id>` |
| C1 Part names | C0 with each stroke tagged by its part name: `<id>window</id>` |
| C2 Names + relations | C1 plus one block `<relations>roof above body; …; window left of door</relations>` |
| C3 Shuffled names | C1 with names permuted among parts (a per-house derangement, so every part has another part's name) |

The format, prompts and message order come from SketchAgent's chat edit (MIT licence). The messages are the system
prompt; the user turn with SketchAgent's first prompt and its house example; the existing sketch as the assistant's
turn; then the canvas image and "Please add {object} {relation} the {part} to the existing sketch of house." plus one
sentence asking for only the new strokes. Relations are computed from part boxes: "inside" if one box holds the other's
centre, else the dominant direction. The demo on Progress 1 slide 5 is house #574, edit "a star left of the window".

## 5. Study 1 (harness built; no model run yet)

- **Data:** SPG house sketches (Li et al., IEEE TIP 2019), 800 sketches. 120 qualify: all four parts present, with the door strokes and the window strokes each forming one cluster [H2]. Split (seed 20261104): 50 feasibility, 60 test and 10 spare houses [H5].
- **Edits:** 360 test edits [H6]. Each test house gets five one-part edits (left of, right of, above, below, inside), anchored on the door in 30 houses and on the window in 30. Each also gets one two-part edit, "between the door and the window". The object is drawn from flower, star, ball, cloud and bird. Every edit starts from the original sketch. The feasibility set has one random edit per house [H7].
- **Scoring:** computed on the box of the added strokes. In a one-part edit, the box centre must lie beyond the anchor's centre by margin m in the requested direction, and the gap must be at most k × the anchor's width or height. "Inside" means the centre lies within the anchor's box. "Between" means the centre lies in the gap between the two parts' facing edges. m = 0 and k = 1 are provisional until two raters calibrate them. A candidate stricter rule, **perp**, also requires overlap with the anchor on the other axis (D2).
- **Failure classes:** wrong part (the relation holds for another named part); wrong direction (it holds for none); no output (nothing parseable).
- **Analysis (planned):** exact McNemar on paired edits: C1 vs C0 (H1) and C2 vs C1 (H2), Holm-corrected. C1 vs C3 is the manipulation check. Exploratory: wrong-part rate, and relation × edit type in a logistic mixed model with a random intercept per house. Report paired differences with 95% CIs, and drop nothing after seeing results.
- **Planning power (simulation, not results):** with 360 edits and a +10-point gain, power is 76–94% at α = .025. With +8 points it is 53–77%. For the 60 two-part edits: 64–89% at +20 points and 37–58% at +15 (α = .05). The ranges assume 25–40% of edits change outcome. The relation × edit-type analysis is therefore exploratory.
- **Calls:** 1,440 per model and precision (360 × 4). The owner chose one model, Qwen3-VL-8B Instruct; the precision ablation repeats the 1,440 calls per precision level (`07_precision_ablation.md`).
- **Feasibility check (go/no-go):** C0 on the 50 feasibility edits. Two raters judge every edit, and their verdicts fit m and k (planned κ ≥ 0.6). If 80% or more succeed, stop Study 1. **14 Nov:** a floor rule was added and the pilot now runs C0 and C1 at the primary precision, scored with perp; no raters are available (D9 default). See `08_plan_to_18Nov.md` §3.

## 6. Studies 2 and 3 (planned only)

- **Study 2, SketchyScene** (Zou et al., ECCV 2018; 7,264 scene templates, 45 categories, exact masks). The plan uses 100 test scenes with 4–12 objects (a selection rule whose count has not been checked) and 400 edits: 200 with a unique anchor, 200 with a repeated one ("the tree left of the house"). Objects are given as boxes, because the scenes are raster images. That is 1,600 calls per model, after its own check on 50 scene edits. RQ3 is tested with a Welch t-test and a mixed model. Licence not checked [U4].
- **Study 3, online request form:** 16 JAIST students × 20 cards (10 houses, 10 scenes, each showing a ghost target) gives 320 typed requests, about 15 minutes per person. Each request is replayed offline under C0–C3: 1,280 calls, one model. Success means the new object's centre falls inside the ghost box enlarged by k. Simulated power: 82% at +10 points with 16 people. Ethics status UNKNOWN [U5].
- **Total planned calls:** 7,360 across Studies 1–3, with 760 template edits.

## 7. Decisions already made (with who and when)

| Decision | By, date | Reason / note |
|---|---|---|
| Proposal A chosen | Peam, early Nov | focus on semantic relationships [P2] |
| No app; datasets; SketchyScene; online form | Professor 4 Nov (feedback); Peam 4 Nov (choices) | [P3, P4] |
| Naming cost moved to future work; RQ3 ambiguity added | 4 Nov redesign | ambiguity can be tested offline |
| C2 and 60 "between" edits added; closeness term k added to the rule | 28 Oct–4 Nov | give relations a fair test; a far-left flower should not count |
| TOL = 0 (touching boxes) for the qualifying rule | Claude, 7 Nov, before any model output | reproduces the proposal's count of 120; the original script was lost [H4] |
| Three deliberate differences from SketchAgent (SPG polylines in the image; simplified points; one added sentence) | Claude, 7–8 Nov | identical across C0–C3 [H19] |
| Canvas, stroke width, JPEG and top_k aligned with SketchAgent | Claude, 8 Nov | second code check; mock numbers unchanged |
| Proposed: adopt the stricter rule now | stated in the Progress 1 notes for Peam to present | professor's answer UNKNOWN (D2) |
| Model under study: Qwen3-VL-8B Instruct only; no commercial model | Peam, 13 Nov | budget. This replaces "one commercial VLM + one open-weights replication" (proposal slides 14, 21, 27); findings are scoped to this model |
| Add a precision (quantization) ablation | Peam, 13 Nov | design draft in `07_precision_ablation.md`; levels, primary precision and claim strength open (D11) |
| Study 3 waits | Peam, 13 Nov | no volunteers yet; Studies 1–2 continue |

## 8. What the owner may be asked about (from the Progress 1 deck)

There are five open decisions (slide 12): (1) which model, and whose key; (2) adopt the stricter rule now; (3) how
strict the exclusion screen should be; (4) the schedule; (5) the SketchyScene licence, the scene count and ethics.
Their outcomes are UNKNOWN [U1]. They map to D1, D2, D3, D8 and D9 in `03_open_questions.md`.
