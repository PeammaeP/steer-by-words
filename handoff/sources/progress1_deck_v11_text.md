## Slide 1: cover
Progress report 1 · I665E
Steer by Words: Do Part Names Help an AI Place Sketch Edits?
Peam
Master’s program in Information Science, JAIST
I665E Human–AI Interaction Exercise II · Theme: AI for Drawing
9 November 2026

**Speaker notes:** Progress 1. The milestone asks for a working interaction, a demo and a pilot plan. Since the 4 Nov feedback there is no app: the working interaction is the offline harness that sends a sketch and a spatial request to a model and scores the edit. The talk has four parts, marked at the top of every slide: the problem, the method, the current results (all from mock models), and the next experiments. No real model has been run yet, so there are no model results in this deck.

## Slide 2: overview
Summary
Progress 1 at a Glance
1 · Problem
Asked to “add a flower left of the door”, an AI co-sketcher can draw it by the window. Does a scene graph (part names + relations) make it place edits right?
2 · Method
Same sketch and request, four inputs: no names (C0), names (C1), names + relations (C2), shuffled names (C3). Study 1: 360 edits on 60 SPG houses.
3 · Result so far
The offline harness works on mock models: 13 checks pass, 6 of 6 planted faults caught. It found two problems: the scoring rule passes 22.5% of random marks, and 9 of 360 edits cannot be scored cleanly. No real model has been run yet.
4 · Next step
Freeze the scoring rule and the house screen, run C0 on 50 edits with a real model (go/no-go), then Studies 1–3.
Steer by Words · Progress 1 · I665E
2

**Speaker notes:** The whole talk on one slide. The problem and method are unchanged from the 4 Nov proposal; what is new is a working harness and what checking it revealed. Be clear on row 3: every result so far comes from mock models, which test the measurement, not the research question. The next step is the first real-model run, the feasibility check that was planned for 4 Nov.

## Slide 3: problem
1 Problem · 2 Method · 3 Results · 4 Next steps
The Problem: An AI Can Put an Edit by the Wrong Part
Request: “add a flower left of the door”
AI result
intended
Illustration, not model output.
Question: does a scene graph sent with the request (part names as nodes, relations as edges) make the AI place edits where the user meant, most of all when a name is ambiguous?
| Question | Hypothesis
| RQ1 Grounding | H1: names raise edit success, mainly through fewer wrong-part errors
| RQ2 Relations | H2: relations add value where edits need them
| RQ3 Ambiguity | H3: relations help more when a name fits two objects
| RQ4 Real requests | H4: the effects hold for requests people write
Latest update (4 Nov feedback): no app. Graphs come from datasets (SPG houses, SketchyScene scenes); people only type requests in an online form.
Steer by Words · Progress 1 · I665E
3

**Speaker notes:** The problem from the proposal: when the AI puts an edit by the wrong part, the user has to undo and rephrase. The research questions are unchanged from the 4 Nov proposal. Every hypothesis can fail, and a null result is a finding. A further check, shuffled names, tests whether the model uses the names at all. The latest update is the professor’s 4 Nov feedback: no app; datasets supply the scene graphs. Today’s progress concerns Study 1, which answers RQ1 and RQ2 on SPG houses.

## Slide 4: method
1 Problem · 2 Method · 3 Results · 4 Next steps
Method: Same Sketch, Same Request, Four Inputs
Inputs (only the tags differ)
| Input | What the AI receives | Tests
| C0 Baseline | Grid image + strokes as grid points, neutral tags (“stroke 1”) | Today’s input
| C1 Part names | C0 + each stroke tagged with its part name | H1
| C2 Names + relations | C1 + a list of relations between named parts | H2
| C3 Shuffled names | C1 with the names moved to other parts | Names used?
Data
120 SPG houses with one door and one window: 50 for the feasibility check, 60 test, 10 spare
Edits
6 per test house, 360 in all: left of, right of, above, below or inside the door or window, plus “between the door and the window”
Score
Success if the added strokes’ box lies past the anchor’s centre and close to it; else wrong part, wrong direction or no output
Test
Paired exact McNemar: C1 vs C0 (H1), C2 vs C1 (H2), Holm-corrected; C1 vs C3 checks the names are used
Each edit is run under all four inputs, so a difference in success comes from the names or relations, not from the sketch or the request.
Steer by Words · Progress 1 · I665E · design as in the 4 Nov proposal (Study 1)
4

**Speaker notes:** This is Study 1 as proposed on 4 Nov; nothing in the design has changed. The four inputs change one thing at a time: names (C1 vs C0), relations (C2 vs C1), and whether the names are used at all (C1 vs C3, the manipulation check). The scoring rule’s margin and closeness factor are set later with two raters; Result 2 shows why the rule itself needs one more condition. Studies 2 and 3 use the same four inputs on SketchyScene scenes and on people’s own requests; they are on the next-experiments slide. Two limits to state if asked: API models can vary even at temperature 0, so results are reported as paired differences with confidence intervals; and C2 also makes the prompt longer, so a C2 gain mixes relation content with extra text. The design has no shuffled-relations control that would separate the two.

## Slide 5: demo
1 Problem · 2 Method · 3 Results · 4 Next steps
What the Model Receives: Test Edit on House #574
The image sent with every request (same in C0–C3).
<s2>
<points>'x19y21', 'x20y16', 'x15y16', 'x14y21', 'x19y22'</points>
<t_values>0.00,0.25,0.50,0.75,1.00</t_values>
<id>stroke 2</id>
</s2>
| Input | Only this changes
| C0 | <id>stroke 2</id>
| C1 | <id>window</id>
| C2 | C1 plus <relations>roof above body; … window left of door</relations>
| C3 | <id>body</id> (names moved to other parts)
Request: “Please add a star left of the window to the existing sketch of house.”
Steer by Words · Progress 1 · I665E · format and prompts from SketchAgent (MIT)
5

**Speaker notes:** This is real harness output, not a mock-up: house #574 is in the test set, and its first edit is “a star left of the window”. The image is the exact JPEG the harness sends. The message follows SketchAgent’s chat edit: its system prompt and first sketch prompt, the existing sketch as the assistant’s earlier turn, then the image and the request. A check on 60 test edits confirms that across C0–C3 the points, image and request are byte-identical; only the id tags and the relations block differ. The C3 names are a derangement fixed per house, so every part carries another part’s name. If asked why the points differ from the proposal deck’s example: that example was sampled by hand; these are the harness’s actual points.

## Slide 6: pipeline
1 Problem · 2 Method · 3 Results · 4 Next steps
The Harness: From an SPG Sketch to a Scored Edit
1 · Load and select
Decode strokes and part labels; keep houses with one door and one window
2 · Grid
50 × 50 cells, y flipped; longer side spans 40 cells
3 · Scene graph
One relation per pair of parts, from their boxes
4 · Edits
Fixed seed: 360 test edits, 50 check edits
5 · Inputs C0–C3
SketchAgent’s prompts; only tags and relations differ
6 · Model
Anthropic API, pinned ID, temperature 0, top-k 1, cached; or a mock
7 · Parse and score
Success, wrong part, wrong direction or no output
8 · Log
Every input hash, raw output and class; file hashes per run
Same as SketchAgent’s chat edit, except three deliberate choices
Same prompts, message order, canvas, 7 px strokes, JPEG, temperature 0 and top-k 1. Different, and the same in C0–C3: the image shows the original SPG lines · stroke points are simplified (Douglas–Peucker, at most 16) · one sentence asks for only the new strokes.
Steer by Words · Progress 1 · I665E
6

**Speaker notes:** Seven Python files: spg.py (step 1), build.py and sketchagent_prompts.py (2 to 5), models.py (6), score.py (7), run.py (8), validate.py (the checks on the next slides). The real model client is written but has not been called: there is no key in this workspace. On 8 Nov a second check against SketchAgent’s code found that the harness’s canvas differed (interior grid lines, 3 px strokes, PNG) and that top-k 1 was missing; these now match. No number in this deck changed, because the mock models do not read the image. The three remaining differences are deliberate and are the same in all four inputs, so they cannot explain a difference between inputs; they may still change the absolute level of C0 compared with SketchAgent’s own runs.

## Slide 7: controls
1 Problem · 2 Method · 3 Results · 4 Next steps
Result 1: The Harness Passes Every Mock-Model Check
| Mock model | What it does | C0 | C1 | C2 | C3
| Oracle | Draws at the true target (cheats) | 97.5 | 97.5 | 97.5 | 97.5
| Name follower | Reads the <id> names in the prompt | 27.8 | 98.3 | 98.3 | 27.8
| Random | Draws anywhere on the sketch | 22.5 | 25.6 | 23.6 | 25.3
| Other part | Right relation, wrong part | 24.2 | 24.2 | 24.2 | 24.2
| Opposite | Far side of the sketch | 0 | 0 | 0 | 0
| Garbage | No strokes in the answer | 0 | 0 | 0 | 0
Success (%) on the 360 test edits under the proposal’s scoring rule. Opposite: 100% wrong direction. Garbage: 100% no output. Breaking the harness on purpose makes the checks fail: 6 of 6 planted faults caught (backup).
A model that uses names gains 70.6 points from C1; with shuffled names (C3) it drops back to its C0 level. So the names reach the model in C1 and C2, and C3 really moves them.
Steer by Words · Progress 1 · I665E · mock outputs only: these are not model results
7

**Speaker notes:** These numbers are about the harness, not about any AI model. Each mock has an expected result; the validation script fails if it is not met. The name follower is the key control: if C0 leaked names, or C3 failed to move them, its C0 or C3 score would rise to the C1 level and the check would fail. Two rows are surprising, though: random and other-part succeed about a quarter of the time. That is the next slide.

## Slide 8: finding-rule
1 Problem · 2 Method · 3 Results · 4 Next steps
Result 2: The Proposal’s Scoring Rule Is Too Lenient
The rule checks one axis only. “Left of the door” accepts anything left of the door’s centre, at any height.
| Success (%) | Proposal rule | Stricter rule
| Random (chance) | 22.5 | 7.8
| Other part (leak) | 24.2 | 2.8
| Oracle (ceiling) | 97.5 | 97.5
C0, 360 test edits. “Chance” = a mock drawing 3-cell marks uniformly over the sketch; per direction 18–20 of 60 succeed, inside and between 2 of 60.
Why it matters
An edit drawn next to the wrong part passes one time in four, which can hide the very error names should fix (H1).
Candidate fix
Also require overlap with the anchor on the other axis. Decide before the real run; confirm with the raters.
Steer by Words · Progress 1 · I665E · mock outputs only; m = 0, k = 1 until calibrated
8

**Speaker notes:** This is the most useful result so far, and it came from a mock that should have failed. Under the proposal’s rule a random scribble succeeds 22.5% of the time and a correct edit next to the wrong part succeeds 24.2% of the time. With the stricter rule those fall to 7.8% and 2.8%, and the oracle stays at 97.5%, so the stricter rule loses nothing on correct edits. It also matters for the 80% stop line: the line should be read against chance. The margin m and closeness factor k are still provisional; the raters may change them, but they cannot fix a missing axis. I would like to adopt the stricter rule now, before any model output exists, so the change cannot be tuned to results.

## Slide 9: finding-houses
1 Problem · 2 Method · 3 Results · 4 Next steps
Result 3: Even the Oracle Fails on 9 of 360 Edits
#55 · the “window” is a large shape filling the body
#566 · the window is a dash under 2 cells long
#161 · a mark inside the door is labelled window
#8 · the window touches the door: no gap for “between”
The 9 failures fall on 7 test houses with tiny, mislabelled or touching parts; some are edits no whole-cell drawing can satisfy. Before the real run: screen all 120 houses by eye, write the exclusion rule down, and replace excluded houses from the 10 spares.
Steer by Words · Progress 1 · I665E · blue = labelled window, orange = labelled door
9

**Speaker notes:** The oracle places a small object exactly where the rule wants it, so its failures are edits that cannot be satisfied on the integer grid or labels that do not mean what they say. Six of the 9 are “between” edits, three are on house #566. A rough automatic screen with arbitrary thresholds flags many more houses (up to 43 of 120), so the thresholds need care; with only 10 spares a strict rule would shrink the test set. That trade-off is one of the decisions at the end.

## Slide 10: pilot
1 Problem · 2 Method · 3 Results · 4 Next steps
Next Step: The Feasibility Check With a Real Model
1
Fix the model
One commercial VLM with a pinned ID at temperature 0; API key in place
2
Freeze rule and screen
Scoring rule (Result 2) and house exclusion rule (Result 3), written down first
3
Run C0 on 50 edits
50 calls; parse rate, seconds and cost per call
4
Two raters judge
Fit m and k to their verdicts; Cohen’s κ of at least 0.6
5
Go or no-go
80% or more: stop Study 1. Below 80%: Study 1, 1,440 calls per model
Steer by Words · Progress 1 · I665E
10

**Speaker notes:** The plan is the proposal’s feasibility check, moved into the pilot window, with one new step: freezing the scoring rule and the exclusion rule before the first real output. Step 3 is only 50 calls once the model and key are fixed; step 4 needs two raters’ time. Step 5 decides whether Study 1 runs at all. The dates for Progress 2 and the final talk need confirming after the timetable change.

## Slide 11: next-experiments
1 Problem · 2 Method · 3 Results · 4 Next steps
Next Experiments: The Feasibility Check, Then Studies 1–3
| Experiment | Answers | Size | Model calls | Needed before it runs
| Feasibility check | Go/no-go: is C0 below the 80% stop line? | 50 SPG edits, C0 only | 50 | Model and API key; frozen rule and screen
| Study 1 SPG houses | RQ1 names (C1 vs C0), RQ2 relations (C2 vs C1), names used (C1 vs C3) | 360 edits on 60 houses | 1,440 per model | A “go” from the feasibility check
| Study 2 SketchyScene | RQ1–RQ2 on scenes; RQ3 ambiguity: repeated vs unique anchors | 400 edits on 100 scenes | 1,600 per model | Scene count and licence; its own check on 50 scene edits
| Study 3 Online form | RQ4: people’s own wording, scored against the ghost target | 320 requests from 16 people | 1,280, one model | The form; JAIST ethics status
The feasibility check comes first because it decides whether Study 1 runs at all. Studies 2 and 3 keep the four inputs but need harness extensions: a SketchyScene loader with box inputs, and scoring against the ghost target.
Steer by Words · Progress 1 · I665E · sizes as in the 4 Nov proposal
11

**Speaker notes:** All sizes are the ones proposed on 4 Nov. The feasibility check is the only step that can run as soon as a model and key are fixed. Study 1 runs only if C0 succeeds on fewer than 80% of the 50 check edits; at 80% or more there is no room for names to help on these houses. Study 2’s 100 scenes are a selection rule whose count has not been checked yet, and its licence must be checked before use. Study 3 needs the online form and an answer on whether JAIST requires an ethics review. Dates for Progress 2 and the final talk are to be confirmed after the timetable change.

## Slide 12: decisions
1 Problem · 2 Method · 3 Results · 4 Next steps
Five Decisions Needed Before the Real Run
1 · Which model, and whose key
SketchAgent’s default model is retired; a current pinned model is needed
2 · Adopt the stricter rule now?
Chance falls from 22.5% to 7.8%, the oracle stays at 97.5%
3 · How strict an exclusion screen?
Stricter screens lose houses; only 10 spares
4 · Schedule
The feasibility check moved from 4 Nov to after this talk; Study 1 may move past Progress 2
5 · Studies 2 and 3
SketchyScene licence and scene count; ethics for the online form
Steer by Words · Progress 1 · I665E
12

**Speaker notes:** Close by asking for decisions 1 to 3, since they block the pilot. Decision 4 is information for the instructor. Decision 5 can wait until after Progress 2.

## Slide 13: houses
Backup · data selection
The 120-House Count, Reproduced
Rule
All four parts present (roof, body, window, door), and the door strokes and the window strokes each form one cluster: strokes join when their boxes overlap or touch.
Split (fixed seed)
50 houses for the feasibility check, 60 for the test, 10 spare.
Orientation check
The roof is above the body in 114 of 120 houses on the grid, so the y flip is right.
| Boxes grown by | Houses
| 0 (touch) | 120
| 1% of sketch size | 127
| 2% | 129
| 5% | 146
| 10% | 177
Of 800 SPG houses, 209 have all four parts.
The original script was lost. I first fixed a 2% tolerance (129); touching boxes give exactly 120, so that rule is used, chosen before any model output. Same count, but whether it is the same 120 houses cannot be confirmed.
Steer by Words · Progress 1 · I665E · SPG: SketchX-PRIS dataset, house category
13

**Speaker notes:** Integrity note: the count depends on the tolerance, from 120 to 177. I report the whole curve. The rule that reproduces 120 was picked because it matches the published selection, and it was picked before any model had run, so it cannot have been tuned to results. All SPG strokes carry a single part label (no mixed strokes), so tagging a stroke by its label is exact.

## Slide 14: faults
Backup · planted faults
Every Planted Fault Is Caught
| Planted fault | Checks failed | Caught by, for example
| Scorer swaps left and right | 4 | Oracle drops below 95%
| Grid not flipped (y down) | 1 | Roof above body in under 90% of houses
| C3 leaves names in place | 3 | Name follower’s C3 rises to its C1 level
| C0 leaks part names | 2 | Name follower’s C0 rises to its C1 level
| C3 shifts stroke points by one cell | 1 | Inputs differ in more than the tags
| Wrong part scored as success | 4 | Random rises above the 35% chance bound
13 checks. The clean harness passes all 13 under both the proposal rule and the stricter rule; each fault makes at least one fail.
Two faults are caught by a single check each (the grid flip and the point shift), so those checks stay in every run.
Steer by Words · Progress 1 · I665E · validate.py, validate_all.sh
14

**Speaker notes:** A check that cannot fail is not a check, so each check was tested by breaking the harness on purpose. All six faults were caught. The grid flip and the point shift are each caught by a single check, which is why those two checks must stay. The pass thresholds were set after a first clean run, so their value comes from the planted faults failing them, not from the clean pass. These checks show the harness measures what it claims; they say nothing yet about how any real model behaves.

## Slide 15: results-tbd
Backup · template to fill for Progress 2
Pilot Results: C0 on 50 Feasibility Edits
| Measure | Value
| Model ID and run date | [__]
| Parse rate | [__ / 50]
| Success, frozen rule | [__ / 50]
| Wrong part | [__ / 50]
| Wrong direction | [__ / 50]
| No output | [__ / 50]
| Rater agreement (κ) | [__]
| Seconds and cost per call | [__]
Read against
Chance: 22.5% (proposal rule) or 7.8% (stricter rule); oracle ceiling 97.5%. Both from mocks on the test edits.
Decision
[Go / no-go], with the 95% interval for the success rate
Steer by Words · Progress 1 · I665E · no model has been run yet; every value here is blank
15

**Speaker notes:** This slide is a template for Progress 2. Every bracket is empty because no model has been called. With 50 edits a success rate near 80% has a 95% interval of roughly plus or minus 11 points, so a result between about 70% and 90% will not settle the go/no-go by itself; say so when the number comes in.

