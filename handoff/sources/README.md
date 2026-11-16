# Sources included in this handoff

| File | What it is | Status |
|---|---|---|
| `progress1_deck_v11_text.md` | Text and speaker notes of the Progress 1 deck (15 slides, dated 9 Nov 2026) | current; extracted 13 Nov from `progress1_deck_v11/` |
| `progress1_deck_v11/` | Deck sources (`deck.json`, `slides/*.html`) as published | identical to the published version 11 checked on 8 Nov |
| `proposal_deck_v14_text.md` | Text of the final proposal deck "Steer by Words — Final Proposal (I665E)" (29 slides, 4 Nov) | current design reference |
| `proposal_deck_v14/` | Its sources (`deck.json`, `slides/*.html`) | `deck.json` and 14 of the 29 slides compared with the live artifact on 13 Nov: identical; the other 15 not compared |
| `I665E_ProposalA_redesign_2026-11-04.md` | Decision record after the professor's 4 Nov feedback | current |
| `I665E_AutoSketch_review_2026-11-04.md` | Reading note: AutoSketch and Du et al. versus this study | current |
| `I665E_baseline_harness_2026-11-07.md` | Same text as `harness/README.md` (project copy) | current |
| `I665E_proposals_script_2026-10-28.md` | Presenter script for the three 28 Oct proposals (A words, B drawing, C timing) | history; superseded by the 4 Nov design |
| `I665E_presenter_guide_2026-10-21.md` | Presenter guide for the 21 Oct three-paper comparison (SketchAgent, SketchFlex, GapFill) | history |
| `drawing_research_papers.md` | The 19-paper drawing list supplied on 20 Oct (links not verified) | history |
| `project_instructions.md` | The owner's standing instructions for a research assistant (verbatim from the claude.ai project) | current; follow them |
| `rerun_2026-11-13/` | Logs and summary JSONs of the 13 Nov `validate_all.sh` re-run | evidence for H10–H18 |
| `../figures/h574_input.jpg` | The exact canvas JPEG sent for house #574 | evidence for H22 |
| `../figures/edge_cases_v2.png` | Houses #55, #566, #161, #8 (oracle failures; blue = labelled window, orange = labelled door) | Progress 1 slide 9 figure |
| `../figures/proposalA_slide_2026-10-28.png` | The 28 Oct Proposal A slide (earlier RQ, which included naming effort) | history |

## Course facts kept in Claude memory (stated by Peam; copied here because the next agent will not have them)

- Taking I665E Human–AI Interaction Exercise II at JAIST (theme "AI for Drawing"), with Prof. Xie; presenting paper comparisons and proposals.
- For the three-paper comparison (presented 21 Oct 2026): SketchAgent (CVPR 2025), SketchFlex (CHI 2025), GapFill (CHI 2026).
- Selected Proposal A, "Steer by Words: do named parts help?", as the final proposal, for its focus on semantic relationships. Earlier direction: "When Is a Pause an Invitation for AI Assistance?".
- Wants the course project to lead to a further publication and to fit the main research theme.
- After the 4 Nov feedback, Proposal A builds no real-time app or pilot. It runs on datasets (SPG houses plus SketchyScene for scene graphs), with an online request study as its user study.

## Online versions (Peam's claude.ai account; private links)

- Progress 1 deck: https://claude.ai/artifact/Js6Z3v7cVP3fgoCvoKs4Q6
- Final proposal deck: https://claude.ai/artifact/MhwrFK85TXHJDKujeA5YVM
- 28 Oct deep dive "Steering an AI Co-Sketcher: Three HAI Research Proposals (v2)": https://claude.ai/artifact/KaHqTLjdofeGQcD6zHJ2As

## Not included

- The 28 Oct PowerPoint/PDF decks (`I665E_Research_Proposals_2026-10-28_v1–v4`) and the 21 Oct paper-comparison PPTX are superseded binaries; ask Peam if needed.
- The SketchAgent repository (MIT; fetch github.com/yael-vinker/SketchAgent at commit 14c4043 if needed). Its prompts are already in `harness/sketchagent_prompts.py`.
- The SPG dataset (see `data/README.md`).
- A separate workstream from the same Claude session, a SciNex-QA question-generation pipeline using OpenRouter, is **not part of this project** and was left unfinished (14 of its 16 tests passing at the last run on 13 Nov). It is not in this package.
