# I665E research proposals: presenter script (28 Oct 2026)

Deck: `I665E_Research_Proposals_2026-10-28_v4.pptx` (this script is in its speaker notes, with an "IF ASKED" note per slide). Updated 27 Oct 2026: every method step is now explicit (what the AI receives, test sets, scoring rules, go/no-go thresholds, pilot procedures).

Deep dive: [Steering an AI Co-Sketcher: Three HAI Research Proposals (Deep Dive, v2)](https://claude.ai/artifact/KaHqTLjdofeGQcD6zHJ2As).

## Timing

- Full script: 1,056 words, about 9.0 min at 125 words per minute with 4 s per slide change; 9.8 min at 115 wpm; 8.4 min at 135 wpm.
- Short version (skip every sentence in {curly braces}, 102 words): about 8.2 min at 125 wpm; 8.9 min at 115 wpm.
- Times below assume 125 wpm, full version. Checkpoints: end of slide 3 by about 2:58, slide 5 by 5:23, slide 7 by 7:21. If you are late at a checkpoint, skip the {…} sentences from there on.
- *[Square brackets]* are stage directions, not speech.

## Script

**1 · Theme** (0:00–0:59)

Good afternoon. I'm Peam, and I'm presenting on my own.

The course asks: how can users steer AI? My setting is an AI co-sketcher, an LLM agent that draws with you.

*[Point to the three lanes.]* Your intent reaches the AI through three channels, and each one can fail.

A, words: you say "add a flower left of the door", and the AI must work out which strokes are the door.

B, strokes: your drawing itself steers the AI, but it may redraw the usual version of the object instead of yours.

C, timing: the AI decides when to step in, today by a fixed rule.

{So I have one proposal per channel, all about people steering the AI.}

**2 · A: steer by words** (0:59–2:03)

Proposal A: steer by words.

People steer drawing agents with requests like this one. On a messy freehand sketch, the AI first has to find the door, but it only sees pixels and coordinates. SketchAgent reports 92% success, but on just 54 edited sketches.

*[Point to the left panel.]* In this illustration, the flower lands next to the window: the AI picked the wrong part, so you must undo and ask again.

My idea: the user taps each part's strokes once and picks its name, and every request carries those names. Nothing else is typed; positions are already in the strokes.

I compare today's input, the same plus part names, and a control with shuffled names. Only the names differ: if shuffling does not hurt, the AI is not using them.

**3 · A: feasibility and evaluation** (2:03–2:58)

A runs offline on public house sketches with one door and one window, so "the door" is never ambiguous. On 4 November I test the baseline on 50: at 80% success or more, A stops. Then 300 edits by 13 November, and a pilot with 6 to 8 people on 18 November.

The main measure is edit success: is the new object's centre on the requested side of the named part? Two raters check the rule. {I also record why edits fail: the wrong part, or the wrong direction.}

If naming fixes wrong-part errors, it is worth building. If not, the bottleneck is spatial reasoning.

**4 · B: steer by drawing** (2:58–4:15)

Proposal B: steer by drawing. Does the AI follow your version?

People draw the same object in different, valid ways. In the public sketch set, I counted that 39% of ducks and 42% of pigs face right, not left. An AI that pulls every drawing toward the most common version quietly overrides the user.

*[Point to the pig.]* The problem: your pig faces right, and you ask for its tail. If the AI trusts its prior over your drawing, the tail lands on the head.

The idea is a follow test. I remove the tail from real pig drawings and make a mirror copy, so each drawing faces both ways. Then I ask the AI to add the tail: at the back, it followed you; at the head, it followed its prior.

Each drawing is its own control, because the mirror copy changes only the direction. {Today's recognisability score would miss a tail on the wrong end.}

**5 · B: feasibility and evaluation** (4:15–5:23)

The data already exist: 171 public pig drawings with labelled parts. On 4 November I check the easy case on 30 left-facing pigs outside the test set: does the tail go at the back? {If fewer than 21 do, I change the model.} By 13 November, the full test plus a live demo; on 18 November, a pilot where people draw their own animals and rate whether the AI followed.

The main measure is the follow rate: the share of tails on the side away from the head, per direction. People set the right answer: in 168 of the 171 drawings, the tail is opposite the head.

If the follow rate drops for right-facing pigs, the AI's default overrides the drawing. If not, it handles this case, and I test stronger variations next.

**6 · C: steer the timing** (5:23–6:27)

Proposal C: steer the timing. Is a pause an invitation?

AI partners increasingly offer help unasked, so timing matters: help mid-stroke breaks concentration; help when you are stuck unblocks you. Today a fixed rule decides: SketchAgent takes a turn after every stroke; a coding assistant waits 5 seconds of idle time. In a writing study, pause-triggered ideas were ignored most.

*[Point to the timeline.]* A pause can mean "stuck" or "thinking", and a fixed rule treats both the same.

My idea: an idea card appears only when a pause outlasts 75% of that person's own gaps between strokes. They use or dismiss it and rate the moment.

The control shows cards from the same idea generator at random pen-lifts, with the same number of cards, so only the moment changes.

**7 · C: feasibility and evaluation** (6:27–7:21)

{C needs a small web app: canvas, stroke log, pause detector and idea card.} The first check, on 4 November, is speed: an idea must be ready for at least 90% of pauses.

The main measure is the good-moment rate. Two raters also score each idea later, without knowing when it appeared, to separate the idea from its timing.

Two views compete. Interruption research says help works best at natural breaks, so a pause should be a good moment; the writing study suggests a pause is thinking time. The honest limit: the course pilot gives estimates only; a real answer needs about 16 people.

**8 · Comparison** (7:21–8:01)

These scores are my judgments, not measurements. {Novelty is similar across the three.}

The real differences are feasibility and HAI value. B is the easiest to evaluate in time. C has the most HAI value but needs about 16 participants. A has the same HAI value as B but is harder to test, because its baseline may already be near 90%. So B dominates A, and the real choice is between B and C.

**9 · Direction and questions** (8:01–9:03)

My lean is to start with B and keep C as the user-study option. {B is simple, it is grounded in a variation people really draw, and it links what the AI does to whether people feel in control.} If you want a user study as the core result, I will switch to C. {A comes back only if its baseline leaves room to improve.}

I would value your view on four questions. Is B enough HAI for this course? Is facing direction a convincing first test, or should I start from participants' own unusual drawings? Does a small pilot need ethics review if I publish later? And may I use a current commercial model plus one open model?

Thank you.

**10 · References** (from 9:03)

*[Leave this slide up during questions. No speech.]*

## If asked (per slide; also in the speaker notes)

**Slide 1 · Theme.** Sketches on the slides are real public SPG sketches (Li et al., IEEE TIP 2019); AI marks drawn on them are illustrations, not model output.

**Slide 2 · A: steer by words.** SketchAgent's 92% comes from 54 edited sketches of 9 objects: 94% on stated relations, 88% on inferred ones; the paper does not say who judged success or by what rule. Input in all three conditions: the canvas image with SketchAgent's 50×50 grid plus the user's strokes as grid cells; the proposed condition adds a part name to each stroke, and the control moves the names between parts. Boxes are computed only to score edits. CoSketcher [4] gives its model part boxes but does not test them against a no-box baseline.

**Slide 3 · A: feasibility and evaluation.** Test set: 60 SPG houses with one door and one window (120 exist; 50 others for the go/no-go), 5 relations each (left of, right of, above, below, inside), anchored on the door in 30 houses and on the window in 30. Each edit is phrased 'Add a [object] [relation] the [part].' and applied to the original sketch, independently of the others. Rule: the box centre of the added strokes must lie beyond the named part's box centre by a margin m (inside: within the part's box). Two raters judge the 50 go/no-go edits; their verdict decides go/no-go and sets m, which is then frozen. Only houses whose window strokes form one overlapping group count as one-window houses, and each house used is checked by eye. Wrong part = the relation holds for another part; wrong direction = it holds for none. 300 paired edits give 76–93% power for a 10-point gain: a planning simulation, not a result.

**Slide 4 · B: steer by drawing.** Counts (SPG train split, 800 sketches per category, head and body labelled): 100 of 236 side-view pigs and 300 of 773 side-view ducks face right. Vision-language models can answer from memorised knowledge instead of the image [7, preprint]. Users of co-creative tools want to lead [6]. Direction replaced the earlier upside-down test because it is a variation people actually draw.

**Slide 5 · B: feasibility and evaluation.** The go/no-go uses 30 of the 35 left-facing pigs drawn without a tail, so it never touches the test set. As drawn, the 171 test pigs face left in 101 and right in 70, so mirroring is not tied to one direction. Prompt: 'This is a pig. Add its tail.' Back = the box centre of the added strokes is on the side away from the head. 3 raters, blind to direction, check 100 outputs. 171 paired drawings give 81% power for a 15-point drop (simulation).

**Slide 6 · C: steer the timing.** The 5-second rule comes from a proactive coding assistant (Chen et al., CHI 2025 [3]), set from a 4-person pilot. The writing study [8] is a preprint and did not control how often or what was suggested. Here, cards alternate between arms in randomly ordered pairs, so both arms show the same number, and ideas come from the same generator. Every card shows the idea from the latest pen-lift; a random card appears once that idea is ready, so neither arm shows a staler idea. Fixed rules are context only, not tested.

**Slide 7 · C: feasibility and evaluation.** Breakpoint evidence: Lumière treated a pause as a cue [9]; Iqbal and Bailey found breakpoint delivery less frustrating [10]; Kuo et al. found boundary suggestions engaged more [11]. Gap = time from pen-up to the next pen-down; the threshold comes from a 3-minute warm-up without AI. About 16 people × 12 cards per arm give 77–86% power for a 15-point difference (simulation). Check ethics review before collecting data that may be published.

**Slide 8 · Comparison.** Each novelty gap means "not found in my searches", not "proven absent". Bubble size is complexity: A needs 900 offline AI calls, B 342, C about 16 participants.

**Slide 9 · Direction and questions.** SketchAgent needs no training or fine-tuning and was built on Claude 3.5 Sonnet, which Anthropic retired on 28 Oct 2025, so the baseline must be re-measured with a current model. One open-weights model checks that a result is not specific to one vendor.

**Slide 10 · References.** Items 7 and 8 are arXiv preprints. Pig and duck direction counts are my own counts on the SPG train split (800 sketches per category). Venues and years were checked during the literature review, 20–27 Oct 2026.

## Sources behind the spoken claims

- Vinker et al., *SketchAgent: Language-Driven Sequential Sketch Generation*, CVPR 2025: backbone Claude 3.5 Sonnet; "requires no training or fine-tuning"; 50 × 50 canvas grid; editing test of 54 sketches, 92% overall (94% stated, 88% inferred relations); turn-taking one stroke at a time. https://openaccess.thecvf.com/content/CVPR2025/papers/Vinker_SketchAgent_Language-Driven_Sequential_Sketch_Generation_CVPR_2025_paper.pdf
- Anthropic model deprecations: Claude Sonnet 3.5 models retired 28 Oct 2025. https://platform.claude.com/docs/en/about-claude/model-deprecations
- Facing-direction counts: own count on the SPG train split (Li et al., IEEE TIP 2019), 800 sketches per category; pigs 136 left / 100 right, ducks 473 left / 300 right; tail opposite the head in 168 of 171 side-view pigs.
- Method counts (own count, same split): 120 houses with one door group and exactly one window group (strokes merged when their boxes overlap); the 171 test pigs face 101 left / 70 right as drawn; 65 side-view pigs have no tail label (35 left, 30 right), outside the test set.
- Planned design values (margin m, go if 21 of 30, ideas ready in 90% of triggers, 30 s between cards, 15 s card timeout, 10% unclear zone) are design choices, to be confirmed at the 4 Nov checks.
- Every other number is on the slides, with its source in the slide 10 references.
