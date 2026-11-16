# Proposal A redesign after the professor's 4 Nov feedback

Decision record written by Claude, an AI assistant. Deck: "Steer by Words — Final Proposal (I665E)", version 14, 29 slides.

## Feedback (4 Nov, as relayed by Peam)
- Build no real-time app or pilot application. The feature work is heavy and does not answer the core question.
- Use datasets instead: SPG plus a scene-graph dataset.
- Pointer given: Chang et al., "A Comprehensive Survey of Scene Graphs: Generation and Application" (arXiv 2104.01111; IEEE TPAMI, DOI 10.1109/TPAMI.2021.3137605). The survey covers photo datasets only (e.g. Visual Genome).

## Decisions (chosen by Peam, 4 Nov)
- **Scene data:** SketchyScene (Zou et al., ECCV 2018).
  - 29,056 scenes from 7,264 templates.
  - 45 categories, about 16 objects per template.
  - Exact instance masks.
  - Raster images with clip-art components.
  - The paper states no licence; check it before use.
- **User study:** an online request study (Study 3) with no app.
- **Deck:** rebuilt on 4 Nov.

## Design now
- **RQ1 (names):** C1 vs C0.
- **RQ2 (relations):** C2 vs C1.
- **RQ3 (new, ambiguity):** is the C2 − C1 gain larger when the anchor's category repeats in the scene (two trees) than when it is unique?
- **RQ4 (real requests):** do the effects hold for requests people write themselves?
- **Naming cost** (the old RQ3) moves to future work.
- **Study 1 (unchanged):** 60 SPG houses, 360 edits, C0–C3, two models, 2,880 calls.
- **Study 2 (SketchyScene):**
  - 100 test scenes with 4–12 objects. This is a selection rule; the count is not checked yet.
  - 4 edits per scene: 2 with a unique anchor, 2 with a repeated anchor. 400 edits in total.
  - Nodes are object categories. Edges are left of / right of / above / below / inside, computed from boxes. Johnson et al. 2018 built COCO scene graphs the same way, with six geometric relations computed from 2D coordinates.
  - Objects are given as boxes, because the scenes are raster.
  - 1,600 calls per model.
  - Go/no-go on 50 scene edits first.
- **Study 3 (online form):**
  - 16 people × 20 cards (10 houses, 10 scenes, each with a ghost target).
  - Free-text requests, about 15 minutes.
  - 320 requests replayed under C0–C3: 1,280 calls.
  - Success means the new object's centre lies in the ghost's box, enlarged by k.
- **Total:** 7,360 calls; 760 template edits.

## Planning power (power_A2.py; seeded simulation and exact McNemar; estimates under stated assumptions, not results)
- **Study 2, all 400 edits, α = .025:**
  - +10 points: 81–96%.
  - +8 points: 59–82%.
- **Study 2, 200 repeated-anchor edits, +15 points, α = .05:** 91–97%.
- **RQ3 gain gap, 200 vs 200 edits, α = .05:**
  - 15 points: 67–79%.
  - 20 points: 90–96%.
- **Study 3** (20 requests per person, baseline 60%, α = .05):
  - 12 people: 67% for +10, 96% for +15.
  - 16 people: 82% for +10, 99% for +15.
  - 24 people: 95% for +10, 100% for +15.

## References added to the deck
- [20] SketchyScene.
- [21] Tang et al., SIGGRAPH 2025: instance segmentation of scene sketches (InkLayer / InkScenes).
- [22] Chang et al. scene-graph survey.
- [17] NASA-TLX was dropped because it is no longer cited; later references moved down one number.

## Open items
- Count the SketchyScene scenes that meet the selection rule, and check the licence.
- Confirm with the professor whether a pipeline demo is acceptable for the 13 Nov "working interaction, demo" milestone.
- Check whether JAIST needs an ethics review for the online form.
- The English and Thai proposal docs from 28 Oct are out of sync with this design.
