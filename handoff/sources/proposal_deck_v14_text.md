# Steer by Words — Final Proposal (I665E)
## Slide 1: cover
Final research proposal · I665E
Steer by Words: Do Names and Scene Graphs Help an AI Co-Sketcher Follow Spatial Edits?
Peam
Master’s program in Information Science, JAIST
I665E Human–AI Interaction Exercise II · Theme: AI for Drawing
November 2026
roof
window
door
body

**Speaker notes:** 

## Slide 2: outline
Final proposal
Outline
1
Background and motivation
2
Related work and research gap
3
Research questions and hypotheses
4
Proposed approach and framework
5
Study 1: offline controlled experiment
6
Studies 2–3: scene graphs and a user study
7
Implementation details
8
Evaluation plan, feasibility check and schedule
9
Risks, limitations and contributions
Steer by Words · Final proposal · I665E
2

**Speaker notes:** 

## Slide 3: background
1 · Background
Background: AI Co-Sketchers Take Spatial Instructions
LLM agents now sketch stroke by stroke from language. SketchAgent [1] needs no training: it draws on a 50 × 50 grid and writes each stroke as grid points with a short part tag. CoSketcher [2] also gives its model part IDs and layout boxes.
People steer these agents with spatial requests such as “add a flower left of the door”, and users of co-creative tools want to stay in the lead [16].
The agent sees only an image of the canvas and the stroke coordinates. To follow the request it must solve two sub-problems, shown on the right.
This proposal tests whether part names help step 1, whether relations between parts help step 2, and records which step fails.
Request
“add a flower left of the door”
Step 1 · Grounding
Which strokes are “the door”?
Step 2 · Placement
Where is “left of” the door on this canvas?
Output
New strokes added to the canvas
Steer by Words · Final proposal · I665E
3

**Speaker notes:** 

## Slide 4: motivation
1 · Motivation
Motivation: Wrong-Part Edits Cost the User an Undo
Request: “add a flower left of the door”
AI result
intended
Illustration, not model output: the flower lands beside the window, so the user must undo and rephrase.
92%
SketchAgent’s chat-editing success, measured on only 54 edited sketches of 9 objects, with no stated rule for judging success [1, §5.4].
56% vs 99%
BLIP vs people on basic spatial relations; all 18 vision-language models tested performed poorly [10].
+25 / −11 points
Adding boxes raised GPT-4V on spatial questions (56.30 → 81.67) but lowered Gemini on multi-step ones (49.02 → 38.00) [9].
Open: does explicit structure (names, relations) help a co-sketcher place edits, and does it help most when a name is ambiguous?
Steer by Words · Final proposal · I665E
4

**Speaker notes:** 

## Slide 5: grounding
1 · Theoretical basis
Shared Names and Relations Ground Reference
Conceptual pacts
Conversation partners agree on names for things and keep reusing them [13].
References get shorter
Over six rounds of describing the same figures, references fell from about 41 to about 8 words [12].
Pointing beats describing
“Put that there” resolved references by pointing [14]. Selecting objects inside an LLM prompt made users 50% faster, with 50% fewer and 72% shorter prompts [15].
Our analogue: a small scene graph of named parts and their relations, sent with every request. In this study the names come from dataset labels.
roof
body
window
door
above
inside
inside
left of
Names are the nodes (what). Relations are the edges (where), computed from the parts’ boxes.
Steer by Words · Final proposal · I665E
5

**Speaker notes:** 

## Slide 6: rw-sketch
2 · Related work
Related Work: Co-Sketching and Sketch-Based Control
| Work | What it shows | What it leaves open
| SketchAgent · Vinker et al., CVPR 2025 [1] | Training-free sequential sketching on a 50 × 50 grid; strokes carry short part tags; chat editing 92% on 54 sketches | How edit success was judged; messy user sketches; why edits fail
| CoSketcher · Mei et al., Pacific Graphics 2025 [2] | Gives its model part IDs and layout boxes | Ablations remove components; no matched comparison with a baseline input
| collabdraw · Fan et al., C&C 2019 [3] | Turn-taking human–AI sketching, scored by how recognisable the result is | Whether the agent follows the user’s parts and positions
| SketchFlex · Lin et al., CHI 2025 [4] | Region sketches plus inferred semantic prompts for image generation; 12-person study: better match to intent and lower cognitive load than a region-to-image baseline | Generates images from regions; does not edit a freehand line drawing
| SPG dataset · Li et al., IEEE TIP 2019 [5] | 25 categories × 800 freehand sketches with a part label on every stroke | Our test bed: its labels stand in for user naming offline
Takeaway: no study we found isolates whether part labels make edits land where people mean.
Steer by Words · Final proposal · I665E
6

**Speaker notes:** 

## Slide 7: rw-grounding
2 · Related work
Related Work: Grounding and Spatial Relations in VLMs
| Work | What it shows | What it leaves open
| Set-of-Mark · Yang et al., 2023, preprint [6] | Marks on segmented regions; zero-shot GPT-4V with marks beats a fully fine-tuned model on RefCOCOg | Photos with automatic segments; no drawing or editing
| Scene graphs to images · Johnson et al., CVPR 2018 [7] | Objects as nodes and relations as edges drive image generation | Pre-LLM; generation, not interactive edits
| LayoutGPT · Feng et al., NeurIPS 2023 [8] | LLMs plan layouts in a style-sheet format; 20–40% better numerical and spatial correctness than text-to-image systems | Layouts from text; no user canvas
| Shiri et al. · EMNLP 2024 [9] | Boxes help GPT-4V and hurt Gemini on spatial questions | Question answering, not editing
| What’s “up” · Kamath et al., EMNLP 2023 [10] | 18 VLMs perform poorly on basic spatial relations; BLIP 56% vs people 99% | Photos; no structured input tested
| GenEval · Ghosh et al., NeurIPS 2023 [11] | A centre-and-margin position rule agrees with people 82.3% of the time | Generated images, not sketches
Takeaway: structure can help grounding, but its effect depends on the model.
Steer by Words · Final proposal · I665E
7

**Speaker notes:** 

## Slide 8: rw-closest
2 · Related work
Related Work: The Two Closest Recent Systems
|  | AutoSketch · SIGGRAPH Asia 2025 [18] | Du et al. · 2026 preprint [19] | This proposal
| Task and data | Complete a partial sketch in its style; 10 evaluation sketches | Draw part by part; trained on synthetic sketches | Edits relative to a named part or object; 60 houses, 100 scenes
| Who places new strokes | An image model and optimisation; GPT-4o only adjusts style | A fine-tuned VLM (SFT, then RL) | An off-the-shelf VLM, no training
| Structure given to the model | Input strokes drawn blue, new ones black | Descriptions of earlier parts with their strokes | None, names, names + relations, or shuffled names
| Structure tested? | No | No: no run without part labels | Yes: the manipulated variable
| Placement scored? | No: prompt match (VQAScore) and preference | No: text match (Long-CLIP) and preference | Yes: geometric rule checked against raters
Takeaway: both give the model structure; neither tests whether it puts new strokes where people mean.
Du et al. call SketchAgent’s spatial grounding “low” without measuring it [19]; Study 1’s baseline (C0) measures it for edits.
Steer by Words · Final proposal · I665E
8

**Speaker notes:** AutoSketch completes a partial sketch from a scene prompt in the user's own style. An image model and stroke optimisation decide where the new strokes go; GPT-4o only describes and adjusts the style. It draws the user's strokes in blue so the model leaves them alone, but it never tests whether that cue helps, and it never scores placement: content is judged by VQAScore and by preference, and the authors say their metrics do not capture how well content is preserved. Du et al. train a VLM to draw one part at a time and give it descriptions of the earlier parts with their strokes, which is close to our C1, but they never run it without the part labels and never score placement. Our study is the controlled test both leave out: the same untrained model with and without names, a placement rule checked against raters, and real freehand sketches.

## Slide 9: gap
2 · Research gap
Research Gap
Known
VLMs are weak at basic spatial relations [10].
Region marks help GPT-4V ground references in photos [6].
Added structure helps some models and hurts others [9].
Partly studied
Co-sketchers accept part labels and boxes [2], but without a matched baseline.
SketchAgent’s editing test is small and its success rule unstated [1].
Recent systems never test the structure they add [18, 19].
Unresolved
1. Do part names help on real freehand sketches?
2. Do relations add value beyond names?
3. Do relations matter more when a name fits several objects?
This proposal
A matched test of four inputs on 760 edits: house parts and scene objects.
A failure taxonomy: wrong part vs wrong direction.
A user study of how people word edits.
“Not found” means not found in our searches (October–November 2026), not proof that no such work exists.
Steer by Words · Final proposal · I665E
9

**Speaker notes:** 

## Slide 10: rqs
3 · Research questions
Research Questions and Hypotheses
| ID | Question | Hypothesis
| RQ1 Grounding | Do names on parts and objects raise the success of spatial edits? | H1 Names beat the baseline, mainly through fewer wrong-part errors.
| RQ2 Relations | Does a scene graph (names + relations) add value beyond names? | H2 Relations help on edits that need them: two-part edits in houses, ambiguous anchors in scenes.
| RQ3 Ambiguity | Does the value of relations grow when a name fits several objects? | H3 The gain from relations is larger when the anchor’s category repeats (two trees) than when it is unique.
| RQ4 Real requests | Do the effects hold for requests people write themselves? | H4 Names and relations still help on people’s own wording, scored against where they meant.
| Check | Are the names actually used? | Shuffled names score below correct names.
RQ1–RQ3 are answered offline on SPG houses and SketchyScene scenes (Studies 1–2); RQ4 needs people (Study 3). Every hypothesis can fail, and a null result is reported as a finding.
Steer by Words · Final proposal · I665E
10

**Speaker notes:** 

## Slide 11: proposal
4 · Proposed approach
Proposed Approach: Send a Scene Graph With Each Request
1
Take the labels
SPG part labels or SketchyScene object masks name each part or object.
2
Compute relations
Left of, right of, above, below or inside, from the boxes, as in [7].
3
Ask in words
Each request carries the graph: names as nodes, relations as edges.
No interface is built: the labels come from the datasets. In a product, users or automatic segmentation [21] could supply them.
roof
window
door
body
Nodes: strokes → names
stroke 1 → body
strokes 2–4 → window
strokes 5–6 → door
stroke 7 → roof
Edges: computed relations
roof above body
roof above window
roof above door
window inside body
door inside body
window left of door
Steer by Words · Final proposal · I665E
11

**Speaker notes:** 

## Slide 12: framework
4 · Framework
Research Pipeline: One Edit, End to End
1 · Labels
roof
body
window
door
Dataset labels name each part, so no app is needed.
2 · Scene graph
roof
body
window
door
above
inside
inside
left of
Nodes are names; edges are relations from the boxes.
3 · Four inputs
“Add a flower left of the door.”
C0
<id>stroke 5</id>
C1
<id>door</id>
C2
<id>door</id> + edges
C3
<id>roof</id>
Strokes 5–6 are the door. Only this tag changes across C0–C3.
4 · Draw and score
success
anchor
added
Illustration. Scored by side and distance to the anchor.
Where each study enters
Study 1 · SPG houses
Template requests; parts are strokes.
Study 2 · SketchyScene
Objects as boxes; unique or repeated anchors.
Study 3 · Own words
Typed online; scored against their ghost target.
Then · Compare
C1 vs C0 names; C2 vs C1 relations; C1 vs C3 check.
Steer by Words · Final proposal · I665E
12

**Speaker notes:** One edit, end to end. Step 1: the sketch comes from a dataset with its part labels, so nobody has to build or use an app. Step 2: the labels become a scene graph: names are the nodes, and relations computed from the parts' boxes are the edges. Step 3: the same request is sent four times; only the tags change, from neutral stroke numbers to names, names plus relations, and shuffled names. Step 4: the agent draws, and the rule checks whether the new strokes landed on the requested side of the anchor and close to it. The flower here is an illustration, not model output. Study 1 runs this on houses, Study 2 on SketchyScene scenes, and Study 3 swaps our template requests for people's own wording. Then we compare the four inputs on the same edits.

## Slide 13: changes
4 · Updates
Changes Since 28 Oct and the 4 Nov Feedback
| Change | Why
| Added input C2: part names + relations | Measures whether relations add value beyond names (RQ2)
| Added 60 two-part edits (“between the door and the window”) | Gives relations a fair test: one-part edits barely need them
| Scoring adds a closeness term (gap ≤ k × anchor size) | Without it, a flower far to the left of the door would still count as “left of the door”
| App and pilot replaced by Study 2: scene graphs on SketchyScene [20] | 4 Nov feedback: building the app was work that did not answer the core question
| New RQ3 on ambiguous names; naming cost moves to future work | Naming cost needs an interface; ambiguity can be tested offline
| User study (Study 3): people type requests in an online form | Real wording without an app; requests are replayed offline
| Related work: added AutoSketch [18] and Du et al. [19] | The closest recent systems; neither tests its structure or scores placement
| Kept: names-only input, shuffled-names control, 4 Nov go/no-go | The core comparison presented on 28 Oct is unchanged
Each comparison still changes one thing: names (C1 vs C0), relations (C2 vs C1), or whether names are used at all (C1 vs C3).
Steer by Words · Final proposal · I665E
13

**Speaker notes:** 

## Slide 14: s1-design
5 · Study 1
Study 1: Offline Controlled Experiment
120
SPG houses with exactly one door and one window (our count)
360
edits on 60 test houses (6 per house)
4
inputs per edit, within-edit comparison
1,440
model calls per model (360 × 4)
Edits
5 one-part edits per house: left of, right of, above, below, inside; anchored on the door in 30 houses and on the window in 30
1 two-part edit per house: “between the door and the window”
Wording “Add a [object] [relation] the [part].”, object drawn at random from flower, star, ball, cloud, bird
Each edit starts from the original sketch; houses: 50 for the 4 Nov check, 60 for the test, 10 spare
One current commercial VLM (temperature 0, one output per request); one open-weights VLM as replication
Inputs (only the tags differ)
| Input | What the AI receives | Tests
| C0 Baseline | Grid image + strokes as grid points, neutral tags (“stroke 1”) | Today’s input
| C1 Part names | C0 + each stroke tagged with its part name | H1
| C2 Names + relations | C1 + a list of relations between named parts | H2
| C3 Shuffled names | C1 with the names moved to other parts | Names used?
Steer by Words · Final proposal · I665E
14

**Speaker notes:** 

## Slide 15: s1-inputs
5 · Study 1
Study 1: What the AI Receives in Each Condition
C0 · stroke 2 of SPG house #574 on the 50 × 50 grid
<s2>
<points>'x19y21', 'x19y18', 'x20y15',
'x13y19', 'x16y21', 'x18y21'</points>
<t_values>0.00,0.20,0.40,0.60,0.80,1.00</t_values>
<id>stroke 2</id>
</s2>
C1 · same stroke, part name in the tag
<id>window</id>
C3 · shuffled: another part’s name
<id>roof</id>
C2 · C1 plus one block of relations
<relations>roof above body; roof above window; roof above door; window inside body; door inside body; window left of door</relations>
Only the tags change
Model, prompt, sketch, stroke points and request are identical across C0–C3.
Relations are computed
One relation per pair of parts: inside when one box holds the other’s centre, else the dominant direction.
Request (same in all)
Add a flower left of the door.
Stroke format from SketchAgent’s prompts [1]; points sampled from SPG house #574 [5].
Steer by Words · Final proposal · I665E
15

**Speaker notes:** 

## Slide 16: s1-scoring
5 · Study 1
Study 1: Scoring Rule and Failure Types
door
added strokes
m
gap ≤ k·w
w
“Add a flower left of the door”: success. The added strokes’ box centre lies past the door’s centre by more than m, and the gap is at most k × the door’s width w.
Edit success (primary measure)
One-part edit: the box centre of the added strokes lies beyond the anchor’s box centre by margin m in the requested direction, and close to it (gap ≤ k × anchor width or height). Inside: centre within the anchor’s box.
Two-part edit: centre in the gap between the two parts’ facing edges, within their combined height.
Calibration: m and k are set on the 50 feasibility edits to agree best with two raters, then frozen. The raters, blind to input, also judge 160 test outputs (40 per input): Cohen’s κ.
Failure types (diagnostic)
| Wrong part | The requested relation holds for another named part, not the anchor
| Wrong direction | It holds for no named part
| No output | Nothing drawn, or the output cannot be parsed
Steer by Words · Final proposal · I665E
16

**Speaker notes:** 

## Slide 17: s1-analysis
5 · Study 1
Study 1: Analysis Plan and Power
Primary tests
Exact McNemar on paired edits: H1 compares C1 with C0, H2 compares C2 with C1. Holm correction across the two.
Manipulation check
C1 vs C3: if shuffling the names does not hurt, the model is not using them.
Mechanism (exploratory)
Wrong-part rate, C1 vs C0. Relations × edit type in a logistic mixed model with a random intercept per house.
Reporting
Paired differences with 95% CIs for all four inputs and both models. No sketch, edit or run is dropped after seeing results.
Power (planning calculation)
| Edits | Gain | α | Power
| 360, all | +10 points | .025 | 76–94%
| 360, all | +8 points | .025 | 53–77%
| 60, two-part | +20 points | .05 | 64–89%
| 60, two-part | +15 points | .05 | 37–58%
Exact McNemar power; each range assumes 25–40% of edits change outcome between two inputs. α = .025 is the first Holm step. The 28 Oct figure (300 edits, +10 points, α = .05: 76–93%) reproduces.
The two-part subset alone is underpowered for small gains, so the relations × edit-type interaction is reported as exploratory.
Steer by Words · Final proposal · I665E
17

**Speaker notes:** 

## Slide 18: s2-design
6 · Study 2
Study 2: Scene Graphs on SketchyScene
7,264
scene templates, 45 categories, exact object masks [20]
100
test scenes with 4–12 objects (selection rule)
400
edits: 200 unique and 200 repeated anchors
1,600
model calls per model (400 × 4)
Scene graph and edits
Nodes: every labelled object, named by its category; boxes from the masks
Edges: left of, right of, above, below, inside, from the boxes, as in [7]
Unique anchor: “Add a bird above the house.” (one house in the scene)
Repeated anchor: “Add a bird above the tree left of the house.” (two trees)
Inputs C0–C3 as in Study 1, but objects are boxes, not strokes, because the scenes are raster images
Added object: one of five, never a category already in the scene
A scene graph: objects and relations [22]
sun
house
tree 1
tree 2
left of
right of
above
Schematic, not a dataset image. Only the relation says which tree “the tree left of the house” means.
Steer by Words · Final proposal · I665E
18

**Speaker notes:** Study 2 follows the professor's suggestion: instead of building an app where people draw the graph, we take the graph from a dataset. SketchyScene gives an exact mask for every object, so each object becomes a node named by its category, and the relations between their boxes become edges, the same kind of rule Johnson et al. used to build scene graphs for COCO. The new part is the repeated anchor: when a scene has two trees, the name "tree" is not enough, and only a relation such as "left of the house" picks out the right one. That is where we expect the scene graph to matter most.

## Slide 19: s2-analysis
6 · Study 2
Study 2: Analysis Plan and Power
Primary tests
Exact McNemar on paired edits, as in Study 1: H1 (C1 vs C0) and H2 (C2 vs C1), with Holm correction across the two.
Ambiguity (RQ3)
Is the gain from relations larger for repeated anchors? Welch t on per-edit differences, plus a logistic mixed model with input × anchor type and a random intercept per scene.
Scoring and raters
The Study 1 rule, using the anchor object’s box. Failures: wrong object, wrong direction, no output. Two raters check 160 outputs (40 per input).
Go/no-go
C0 runs first on 50 other scene edits. At 80% or more, Study 2 moves to scenes with more objects.
Power (planning calculation)
| Test | Edits | Gain | α | Power
| C1 vs C0; C2 vs C1 | 400 | +10 points | .025 | 81–96%
| C1 vs C0; C2 vs C1 | 400 | +8 points | .025 | 59–82%
| C2 vs C1, repeated only | 200 | +15 points | .05 | 91–97%
| Gap, repeated vs unique | 2 × 200 | 15 points | .05 | 67–79%
| Gap, repeated vs unique | 2 × 200 | 20 points | .05 | 90–96%
Rows 1–3: exact McNemar; rows 4–5: simulated Welch t. Ranges assume 25–40% (rows 1–2) or 30–40% of edits flip between inputs.
400 edits detect a 10-point gain; the ambiguity effect needs a gap near 20 points.
Steer by Words · Final proposal · I665E
19

**Speaker notes:** 

## Slide 20: s3-requests
6 · Study 3 · User study
Study 3: Requests in People’s Own Words
Task
Each person sees 20 sketches (10 SPG houses, 10 SketchyScene scenes), each with a ghost object where something should go, and types the request they would give an AI. Online form, about 15 minutes, no app.
Participants
16 JAIST students; no drawing skill needed; anonymous typed text only.
Replay
Every request runs offline under C0–C3 with the commercial VLM: 320 requests × 4 = 1,280 calls.
Scoring
Success if the new object’s centre falls inside the ghost’s box, enlarged by the closeness factor k. Raters check a sample.
Measures
Edit success by input (primary); words per request; how often people name a part or object, use a relation, or write a request that raters judge ambiguous.
Power for edit success
| People | +10 points | +15 points
| 12 | 67% | 96%
| 16 | 82% | 99%
| 24 | 95% | 100%
Simulation: 20 requests per person, baseline 60%, person and request variation, paired t on per-person differences, α = .05.
16 people suffice for a 10-point gain, and the form fits the 13–18 Nov pilot window.
Steer by Words · Final proposal · I665E
20

**Speaker notes:** This is the user study, without an app. People see a sketch with a faint ghost object showing where something should go, and type what they would ask an AI to do. We then send each of their requests through the same four inputs offline. This tells us two things the templates cannot: whether names and relations still help with real wording, and how people naturally refer to parts and places, for example whether they name the door at all.

## Slide 21: impl
7 · Implementation
Implementation Details
Agent and prompts
Built on SketchAgent’s open-source code [1]: Python, Anthropic API
50 × 50 grid canvas; each stroke written as <points>, <t_values> and <id>
Our change: strokes or object boxes carry names in <id> (C1), plus a <relations> block (C2) or permuted names (C3)
Its default model, claude-3-5-sonnet-20240620, was retired on 28 Oct 2025 [17]: we use a current model with a pinned ID at temperature 0, plus one open-weights VLM
Offline harness (Studies 1–2)
SPG and SketchyScene loaders → grid converter
Scene-graph builder: boxes → relations
Seeded edit generator → four input builders
Runner with a response cache and retries
Output parser → scorer → failure classifier
Logs every prompt, response, model ID and date
Request study (Study 3)
Online form: 20 target cards per person, free-text requests
Each card stores its sketch ID and the ghost’s box for scoring
Requests replayed through the same harness
Statistics: exact McNemar, Holm, mixed models, cluster bootstrap, Cohen’s κ
No interactive app is built (4 Nov feedback). The model choice is one of the questions for discussion at the end.
Steer by Words · Final proposal · I665E
21

**Speaker notes:** 

## Slide 22: eval
8 · Evaluation plan
Evaluation Plan
| Question | Measure | Analysis | Counts as support
| RQ1 Names | Edit success (rule) | Exact McNemar, C1 vs C0, Holm | Gain above 0 (95% CI), p < .05
| Why? | Failure type | Wrong-part or wrong-object rate | Those errors fall
| Are names used? | Edit success | C1 vs C3 | Shuffled names score lower
| RQ2 Relations | Edit success by edit type | Exact McNemar, C2 vs C1, Holm | Gains on two-part and repeated-anchor edits
| RQ3 Ambiguity | Relation gain by anchor type | Welch t; mixed model (input × anchor type) | Larger gain for repeated anchors
| RQ4 Real requests | Success against the person’s target | Mixed model (person, sketch); bootstrap CIs | C1 and C2 above C0
| Is the rule valid? | Agreement on 160 outputs per study | Cohen’s κ, rule vs raters | κ ≥ 0.6 (planned)
Confirmatory tests are fixed before the runs; every outcome is reported, including null results.
Steer by Words · Final proposal · I665E
22

**Speaker notes:** 

## Slide 23: feasibility
8 · Feasibility check
Feasibility Check on 4 Nov: Go/No-Go
1 · Run
Today’s input (C0) on 50 other one-door, one-window houses: one edit each, with relation, anchor and object drawn at random.
2 · Judge
Two raters judge every edit; disagreements are settled by discussion. Their verdicts set the margin m and the closeness factor k.
3 · Decide
80% or more succeed: stop A, since names have no room to help, and move to harder sketches. Below 80%: run Study 1.
The same run also checks
Parse rate: the share of outputs that are valid stroke XML, for both models
Time and cost per call, to budget all 7,360 calls (Studies 1–3)
A first rater agreement (κ) on the 50 edits, before the rule is frozen
80%
is the stop line: at or above it, today’s input leaves too little room to help. Study 2 repeats this check on 50 scene edits.
Steer by Words · Final proposal · I665E
23

**Speaker notes:** 

## Slide 24: schedule
8 · Schedule
Schedule: 3 November to 2 December
Week of
3 Nov
10 Nov
17 Nov
24 Nov
1 Dec
Milestones
4 Nov
Proposal + check
13 Nov
Working system
18 Nov
Pilot results
25 Nov
Final talk
2 Dec
Report (TBC)
Feasibility check + harness
Study 1 runs + rating
SketchyScene graphs + edits
Study 2 runs + rating
Request study (16 people)
Analysis + final talk
Report
Blue: Study 1. Orange: Study 2. Green: Study 3, the user study. Grey: analysis and writing. Course milestones from the I665E schedule; the report date is to be confirmed.
Steer by Words · Final proposal · I665E
24

**Speaker notes:** 

## Slide 25: risks
9 · Risks
Risks and Limitations
| Risk | Consequence | Mitigation
| Ceiling | Baseline at 80% or more leaves little room | 4 Nov go/no-go, repeated on 50 scene edits
| Perfect labels | Dataset labels make every gain a best case | Study 3 tests real wording; label errors later
| Clip-art scenes | Scene objects are clip-art, not freehand | Study 1 keeps freehand houses
| Boxes, not strokes | Raster scenes reach the AI as boxes | Same boxes in all four inputs
| Shared labels | SPG labels all windows alike: one-window only | Stated as a limit on generality
| Model drift | Original model retired; results vary by model | Pinned IDs; open-weights replication
| Rater bias | Raters could favour a condition | Raters blind to input and condition
The ceiling is checked first; because the labels are perfect, every gain is a best case.
Steer by Words · Final proposal · I665E
25

**Speaker notes:** 

## Slide 26: contributions
9 · Contributions
Expected Contributions
1 · Evidence
A matched test of names and scene-graph relations on 760 edits: parts of freehand houses and objects in scenes.
2 · Diagnosis
A failure taxonomy that separates grounding errors (wrong part or object) from placement errors (wrong direction).
3 · Principle
When relations help: whether their value grows when a name fits several objects.
4 · Design guidance
Whether co-sketchers should keep a scene graph, and how people actually word edits (Study 3).
Either outcome is informative. If scene graphs help, co-sketchers should build one, from users or from segmentation [21]. If not, the bottleneck is spatial reasoning, not grounding.
Link to my research: when does explicit relational structure improve a model’s behaviour?
Steer by Words · Final proposal · I665E
26

**Speaker notes:** 

## Slide 27: closing
Summary
Summary and Questions for Discussion
Spatial edits need grounding (which part) and placement (where). We test whether names and scene graphs help an AI co-sketcher with each.
Study 1: 360 edits on freehand houses. Study 2: 400 edits on SketchyScene scenes, where names can be ambiguous. Study 3: people’s own requests, from an online form.
No app is built; the 4 Nov check decides whether the baseline leaves room to improve.
Questions for discussion
1. Is SketchyScene’s clip-art style acceptable, or should truly freehand scenes be annotated later?
2. Does the online request study need JAIST ethics review?
3. Is one commercial plus one open-weights model acceptable?
Thank you

**Speaker notes:** 

## Slide 28: refs1
References
References (1/2)
[1] Y. Vinker, T. Rott Shaham, K. Zheng, A. Zhao, J. E. Fan, A. Torralba. SketchAgent: Language-Driven Sequential Sketch Generation. CVPR 2025.
[2] Mei et al. CoSketcher: Collaborative and Iterative Sketch Generation with LLMs under Linguistic and Spatial Control. Pacific Graphics 2025.
[3] J. E. Fan, M. Dinculescu, D. Ha. collabdraw: An Environment for Collaborative Sketching with an Artificial Agent. Creativity and Cognition 2019.
[4] H. Lin, Y. Ye, J. Xia, W. Zeng. SketchFlex: Facilitating Spatial-Semantic Coherence in Text-to-Image Generation with Region-Based Sketches. CHI 2025.
[5] K. Li et al. Toward Deep Universal Sketch Perceptual Grouper (SPG dataset). IEEE Transactions on Image Processing, 2019.
[6] J. Yang, H. Zhang, F. Li, X. Zou, C. Li, J. Gao. Set-of-Mark Prompting Unleashes Extraordinary Visual Grounding in GPT-4V. arXiv:2310.11441, 2023 (preprint).
[7] J. Johnson, A. Gupta, L. Fei-Fei. Image Generation from Scene Graphs. CVPR 2018.
[8] W. Feng et al. LayoutGPT: Compositional Visual Planning and Generation with Large Language Models. NeurIPS 2023.
[9] Shiri et al. An Empirical Analysis on Spatial Reasoning Capabilities of Large Multimodal Models. EMNLP 2024.
[10] A. Kamath, J. Hessel, K.-W. Chang. What’s “Up” with Vision-Language Models? Investigating Their Struggle with Spatial Reasoning. EMNLP 2023.
[11] D. Ghosh, H. Hajishirzi, L. Schmidt. GenEval: An Object-Focused Framework for Evaluating Text-to-Image Alignment. NeurIPS 2023.
[12] H. H. Clark, D. Wilkes-Gibbs. Referring as a Collaborative Process. Cognition 22, 1–39, 1986.
Steer by Words · Final proposal · I665E
28

**Speaker notes:** 

## Slide 29: refs2
References
References (2/2)
[13] S. E. Brennan, H. H. Clark. Conceptual Pacts and Lexical Choice in Conversation. J. Exp. Psychology: Learning, Memory, and Cognition 22, 1482–1493, 1996.
[14] R. A. Bolt. “Put-That-There”: Voice and Gesture at the Graphics Interface. SIGGRAPH 1980, 262–270.
[15] D. Masson, S. Malacria, G. Casiez, D. Vogel. DirectGPT: A Direct Manipulation Interface to Interact with Large Language Models. CHI 2024.
[16] C. Oh et al. I Lead, You Help but Only with Enough Details: Understanding the User Experience of Co-Creation with Artificial Intelligence. CHI 2018.
[17] Anthropic. Model deprecations: Claude Sonnet 3.5 models retired on 28 October 2025. Documentation page, checked 27 October 2026.
[18] H.-Y. Chin, I.-C. Shen, Y.-T. Chiu, A. Shamir, B.-Y. Chen. AutoSketch: VLM-assisted Style-Aware Vector Sketch Completion. SIGGRAPH Asia 2025.
[19] X. Du, R. Xu, D. Yunis, Y. Vinker, G. Shakhnarovich. Teaching an Agent to Sketch One Part at a Time. arXiv:2603.19500, 2026 (preprint).
[20] C. Zou et al. SketchyScene: Richly-Annotated Scene Sketches. ECCV 2018.
[21] M. Tang et al. Instance Segmentation of Scene Sketches Using Natural Image Priors. SIGGRAPH 2025 Conference Papers.
[22] X. Chang, P. Ren, P. Xu, Z. Li, X. Chen, A. Hauptmann. A Comprehensive Survey of Scene Graphs: Generation and Application. IEEE TPAMI, 2021.
Steer by Words · Final proposal · I665E
29

**Speaker notes:** 

