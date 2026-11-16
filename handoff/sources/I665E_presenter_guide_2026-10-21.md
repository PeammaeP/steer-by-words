# Steering AI while drawing: presenter guide

Revised 21 October 2026 · Peam

This revision checks every number and critique in the deck against the full texts of the three papers. It also checks how new the proposal is against prior work on human–AI co-drawing, mixed-initiative interaction and pause-triggered help. The research opportunity is now **"When is a pause an invitation for AI assistance?"** Slide numbers refer to the revised 14-slide deck.

## The argument in five steps

The deck makes one argument in five steps, and every slide serves one of them. If you can say these five without the slides, you have the presentation; the rest is evidence.

1. **A shared lens (slides 1–3).** All three papers answer the course question "how can users steer AI while drawing?" Each puts the user's control at a different level: a stroke (SketchAgent), an object region (SketchFlex), or a suggested fill (GapFill).
2. **Each paper's evidence supports less than its headline, for a reason you can name (slides 4–9).**
   - SketchAgent's main metric can't see its main contribution.
   - SketchFlex's study design favours SketchFlex.
   - GapFill's comparison baseline is weak, but its evaluation design is the best of the three.
3. **The results can't be ranked against each other, but the evaluations can (slide 10).** None of the three measures interruptions, and none varies when the AI's help appears.
4. **The timing question is old; the open part is narrow (slide 11).** When to offer help has been studied for decades. Even in sketching, Zhao et al. (CHI 2026) argue that timing matters, comparing help before and after image generation. What I could not find is a test of timing policies inside stroke-by-stroke co-sketching, or a test of what a drawing pause means.
5. **That narrow gap becomes the question and the study (slides 12–13).** RQ1 asks what a pause means; RQ2 compares three timing policies. The design copies each paper's strength and avoids each one's weakness.

## Fact-check log

Every row was checked against the full text of the source. "Was" is the previous deck or guide; "Now" is this revision.

| Slide | Was | Now | Source |
| --- | --- | --- | --- |
| 3, 4 | SketchAgent's problem: "Generators produce whole images" | In the paper's words, current methods "optimize all strokes simultaneously, making the intermediate sketching steps meaningless" | SketchAgent §1, p. 2 |
| 3, 7 | "12 novices" | 12 participants, 9 with under a year of generative-AI use; the paper targets novices | SketchFlex §5.1.1 |
| 5 | Whiskers "±SD as reported" | "± values in Tab. 1; the paper does not name the statistic" | SketchAgent Tab. 1, p. 6 |
| 5 (notes) | Not mentioned | The prompts were optimised for Claude 3.5 Sonnet, so the backbone comparison favours that model | SketchAgent Suppl. p. 18 |
| 7 | Control not mentioned | Controllability was rated: SketchFlex 6.25 (SD 0.43), region-to-image 4.50 (1.26), text-to-image 3.41 (1.25) | SketchFlex §5.4.3 |
| 8 (notes) | "Counterbalanced order" | UI order counterbalanced within Tasks B and C; not stated for Task A, which used near-symmetric half-images instead; task order fixed A → B → C | GapFill §5.1.2–5.1.3 |
| 10 | "Time or effort measured": No for SketchAgent and SketchFlex | SketchAgent reports system latency only; SketchFlex has self-report only (9 of 12 felt prompt suggestions saved time writing prompts) | SketchAgent Suppl. p. 15; SketchFlex §5.4.1 |
| 10 | GapFill "order balanced: yes" | "Partly: Tasks B, C; A not stated" | GapFill §5.1.2 |
| 10 | No rows for control or interruption | New rows: perceived control (SketchAgent no; SketchFlex 7-point rating; GapFill interviews only, since LQ1–7 cover usability) and interruptions (measured by none) | Full texts; GapFill Fig. 13 |
| 10 | "Failures broken down by case" row | Removed to make room; it was not wrong, just less relevant to the new question | — |
| 11–13 | Question: pause-triggered vs every other turn, on recognisability, time and control | RQ1 and RQ2 as specified; three conditions; a new slide separates known, open and proposed | — |
| 13 | "11 Nov" | "13 Nov", the course schedule's date for Progress 1 (one course slide's box says "NOV 11"; its header says 11/13) | I665E lecture 1 slides |
| 13 | n = "6–12" (earlier draft of this revision) | Aim for 12: with 6, no pairwise Wilcoxon test can pass Holm correction | Calculation under slide 13 |
| All | — | The file builder (pptxgenjs) wrote extra paragraph settings inside multi-run paragraphs, which LibreOffice read as "no bullet" and other apps may read differently. The post-processor now removes them, and a check (`check_ppr.py`) fails if any remain. It reported 51 on the unprocessed file and 0 on the delivered one | Deck build |

**Rechecked and unchanged.**

- **SketchAgent:**
  - all Table 1 values; 2AFC 74.90%, 54.68% and 38.9% (p. 6);
  - co-sketch recognition 0.75, agent-only 0.10, user-only 0.13 (Suppl. Tab. 3);
  - 8 concepts chosen for the agent's ability (§5.3);
  - about 20 s per sketch and 8 s per collaborative stroke (Suppl. p. 15).
- **SketchFlex:**
  - all §5.3.1 ratings and SDs;
  - Kruskal–Wallis, then Wilcoxon with Bonferroni;
  - fixed tool order (§5.1.4); learning effects acknowledged (§6.6);
  - same backbone (§5.1.3);
  - 8 of 12 said the image-quality gap was "not substantial" (p. 11).
- **GapFill:**
  - 81.68% (83,345 of 102,041) vs 37.02% (§5.3.2);
  - 14 recruited, 13 analysed (§5.1.1);
  - task times and p-values (§5.2.1);
  - 13 gaps left vs 0;
  - Appendix B confidence intervals;
  - Appendix A: about 90% of small regions have a same-colour large region within 10 px.

## Slides 1–3: the shared lens

These slides set up one question all three papers answer, so the comparison is not three separate summaries.

### 1. Title

- The three glyphs are the argument in miniature: control per stroke, per region, per suggestion. Later slides come back to this.
- "Finer control means more effort and more ownership" is a way to compare the papers, not a finding. Present it that way.
- The talk now ends on a research question rather than a system: when is a pause an invitation for AI help?

### 2. The course question

- Each paper's role is defined by your proposal:
  - SketchAgent is the **closest system**, because your prototype will be built on its code.
  - SketchFlex is the **alternative approach**: it steers by layout instead of drawing together.
  - GapFill is the **useful method or evaluation**, because you copy its evaluation design.
- *If asked "GapFill is colouring, not drawing?":* it fits course direction 02 (suggestions, revision, control), and this role is about method, not topic.

### 3. At a glance

- The "Headline result" row looks like a scoreboard but isn't. Each number uses a different metric on different people and tasks: CLIP recognition, 7-point ratings, accuracy.
- Say this out loud here; slide 10 makes it explicit.
- SketchAgent's problem is now in the authors' own words (§1). For SketchFlex, say "participants, mostly new to generative AI" rather than "novices": 9 of the 12 had under a year of use (§5.1.1).
- The "Code" row matters because the course grades code and run instructions. SketchAgent's default model was retired on 28 Oct 2025 ([model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)), so its exact numbers can't be reproduced any more.

## Slides 4–5: SketchAgent

[SketchAgent](https://arxiv.org/abs/2411.17673v1) contributes a drawing process, but its main metric only scores the finished picture. Its human-likeness test is the evidence that matches its claim.

### 4. The problem

- Its contribution is a *process*: stroke by stroke, no training, on a shared canvas. It is not a better finished picture.
- In the authors' words, current methods "optimize all strokes simultaneously, making the intermediate sketching steps meaningless" (§1, p. 2).
- Hold onto that. Slide 5 shows the main metric only looks at the finished picture.
- "No training" means the LLM learns a sketching language from examples in the prompt. It writes points on a 50×50 grid, which are fitted to Bézier curves (Suppl. p. 15).
- Remember "about 8 s per agent stroke" (Suppl. p. 15). It becomes your main feasibility risk on slide 13.

### 5. The evidence

- **What the main metric measures.** CLIP zero-shot recognition means an image model guesses which concept the sketch shows. Top-1 means it was right on the first guess. It measures recognisability only.
- **Why that's a problem.** SketchAgent scores 0.23, the same as asking the same model to "write an SVG" (Table 1, p. 6). The metric can't see what the paper says is new; the measure doesn't match the claim.
- **The whiskers.** Table 1 prints ± values but doesn't say whether they are standard deviations, standard errors or something else. The chart draws them as printed and says so. Don't call them SDs.
- **The backbone comparison is not neutral.** The authors say the method "was primarily developed using" Claude 3.5 Sonnet and that the prompts "were optimized for" it (Suppl. p. 18). The GPT-4o and Claude 3 Opus bars show how well the prompts transfer, not which model sketches best.
- **The evidence that does match the claim** is the human-likeness test. 150 people saw two sketches and picked the one they thought a human drew (p. 6).
  - SketchAgent's sketch was picked over the plain prompt's 74.90% of the time.
  - Against real human sketches, people picked the human one only 54.68% of the time. Near 50% means they mostly couldn't tell them apart.
  - Give the authors credit for this; it's their strongest result, and fairness makes your critique believable.
- **The co-sketching split** (Suppl. Table 3): full co-sketches score 0.75, agent-only strokes 0.10, user-only strokes 0.13. The authors read this as "both contribute."
  - My reading: removing about half the strokes from *any* sketch makes it harder to recognise.
  - To show the agent's strokes matter, they'd need a control, such as removing a random half of solo sketches.
- **Collaboration didn't improve recognisability.** Co-sketches reached "recognition levels close to those made solely by users" (§5.3), and the study used only 8 concepts chosen for the agent's ability to draw them.
  - So if collaboration helps, the benefit isn't recognisability. It would be experience, effort or sense of control, and nobody measured those.
  - That's why your study measures them.
- *If asked "is 0.23 good?":* compare it with human sketches' 0.27 on the same metric. The paper samples 50 of QuickDraw's 345 categories but doesn't say which label set CLIP chose from, so don't quote a chance level.

## Slides 6–7: SketchFlex

[SketchFlex](https://arxiv.org/abs/2502.07556v1) beats both baselines by 1.7 to 3.0 points on a 7-point scale, but its study design favours it. The direction is plausible; the size is uncertain.

### 6. What differs

- The difference is where the person sits. In SketchAgent, the person draws the final picture together with the agent. In SketchFlex, the person directs and the diffusion model draws.
- They therefore need different measures of success:
  - drawing together: the process and ownership;
  - directing: whether the image matches what the user intended.
- This is why you can't rank them (slide 10).

### 7. The evidence

- **Start with a strength.** All three conditions used the same image model (§5.1.3), so the differences come from the interface, not the model.
- **It is the one paper that rates perceived control.** Controllability: SketchFlex 6.25 (SD 0.43), region-to-image 4.50 (1.26), text-to-image 3.41 (1.25) (§5.4.3). Your RQ2 borrows the idea of rating control, but these ratings carry the same fixed-order and self-rating problems as the rest.
- **Fixed order.** Everyone used text-to-image first, then region-to-image, then SketchFlex (§5.1.4).
  - Because order and condition always go together, practice, fatigue and novelty all end up in SketchFlex's score.
  - The authors had a real reason: to stop SketchFlex's prompt suggestions carrying over into the baselines. They also acknowledge learning effects (§6.6).
  - A fix would be different but equally hard tasks for each condition, or giving each system to a different group.
- **Self-rating.** People rated images they made, using a system they knew belonged to the researchers.
  - Participants are about 2.5× more likely to prefer an artifact they believe the interviewer made, even when it's identical ([Dell et al., CHI 2012](https://doi.org/10.1145/2207676.2208589)).
  - There's evidence inside the paper too. SketchFlex beat text-to-image by 2.4 points on image quality (6.17 vs 3.75), yet 8 of 12 participants said in interviews the quality gap was "not substantial" (p. 11).
  - When ratings and interviews disagree, the ratings may be measuring more than image quality.
- **Statistics.** Their first test (Kruskal–Wallis) assumes separate groups. Here the same 12 people rated all three systems, so the matching test is Friedman. Their follow-up pairwise tests (Wilcoxon signed-rank) are correctly paired.
- **Don't overclaim.** With gaps this large, SketchFlex probably still wins. Say: "the direction is plausible; the size is uncertain."
- *If asked about time:* SketchFlex didn't measure it. 9 of 12 reported that the prompt suggestions cut the time spent writing prompts (feature rating Q1, mean 6.08, §5.4.1).

## Slides 8–9: GapFill

[GapFill](https://doi.org/10.1145/3772318.3790968) tests its model and its tool separately, and finds the tool saves time when checking for gaps but not when colouring.

### 8. The evaluation

- **It tests two layers separately.**
  - First the model, on held-out data from an anime title it never saw in training (§5.3.2).
  - Then the tool, with 13 professional colourists.
  - Separating them tells you whether a failure comes from the model or from the interaction. This is the method you're borrowing.
- **Design features to know:**
  - every participant used both tools, so differences in skill cancel out;
  - within Tasks B and C, the order of subtasks, images and UI conditions was counterbalanced. The paper doesn't say so for Task A, which instead split near-symmetric hair images into matched halves (§5.1.2–5.1.3);
  - tasks had time limits;
  - the hypothesis that GapFill is faster was tested one-sided at α = .01.
- **Results** (§5.2.1):
  - Colouring from scratch (Task A): no difference, p = .212.
  - Finding gaps: faster, p = .003 (B1) and p = .002 (B2).
  - Gaps left unpainted: 13 with the usual tools, 0 with GapFill.
  - So the tool helps with *checking*, not *colouring*. Reporting where a tool doesn't help is a sign of a careful evaluation.
- *If asked about the one-sided test:* doubling the p-values gives .006 and .004 two-sided, still below .01. The conclusion doesn't depend on that choice.
- **Effect sizes** (Appendix B): about 12.5 s faster in B1 (99% CI 3.0–22.1 s) and 14.4 s faster in B2 (99% CI 2.2–26.5 s).
- **No questionnaire item on control.** LQ1–7 rate perceived usability and LQ8–12 rate individual features (Fig. 13); control comes up only in interviews. That is why the matrix marks it "partly".

### 9. The lesson

- Exact-match accuracy treats every wrong colour the same. But a near-colour in hair is invisible, while a wrong colour in a pupil is obvious (§6.1.2). So the authors propose weighting errors by where they occur (§6.1.3).
- The broader lesson for human–AI interaction: judge an AI by what its errors cost the person, not only by how often it errs.
- The bridge to your proposal: a good stroke offered at the wrong moment can be a costly error too.
- **Weak baseline (my inference).** The only comparison is a rule that takes the majority colour of nearby pixels: 37.02%, against the model's 81.68% (§5.3.2).
  - The paper's own Appendix A finds about 90% of small regions have a same-colour large region within 10 px.
  - So a rule that copies the nearest large region might score much higher, and the gap may overstate what the model adds.
- **Other limits:** outliers removed per task, leaving 11–13 people; training and test images can't be shared; the public model was retrained after the paper.

## Slide 10: the evaluation matrix

You can't rank numbers from different tasks, users and metrics, but you can compare how each paper was evaluated. Each paper is strong where another is weak, and the two red rows are empty for all three: that is where the opportunity starts.

| Check | Why it matters | SketchAgent | SketchFlex | GapFill |
| --- | --- | --- | --- | --- |
| Automatic score for the AI's output | Repeatable and free of human bias | Yes: CLIP recognition | No: none as an outcome | Yes: exact-colour accuracy |
| Simple baseline for the AI part | Shows the AI part does real work | Yes: plain SVG prompt | Yes: two generators | Partly: weak pixel rule |
| Output judged by people | Outside judges avoid self-rating bias (slide 7) | Yes: 150 outside raters | Partly: users rate own images | Partly: participants judge model fills |
| User time or effort measured | Shows whether work is actually saved | No: system latency only | No: self-report only | Yes: seconds, gaps left |
| Order of conditions balanced | Avoids learning effects | Yes: randomised | No: fixed order | Partly: Tasks B, C; A not stated |
| Perceived control measured | The outcome your RQ2 needs | No: no questionnaire | Yes: 7-point rating | Partly: interviews only |
| **Interruptions measured** | Help that interrupts can cost more than it saves | **No** | **No** | **No** |
| **When help appears is varied** | Shows whether timing matters | **No: every other stroke** | **No: when asked** | **No: when switched on** |

*If someone challenges a cell:* the "partly" cells are judgement calls. For example, SketchAgent balanced who draws the first stroke, which is close to varying the timing, but it wasn't analysed as a factor.

## Slide 11: what is known, what is open, what this study adds

The point of this slide is to keep the claim honest. When to offer help is an old question; what is open is a specific version of it.

### Established (read in full or in the relevant part)

- **Time help to the user's attention.**
  - [Horvitz (CHI '99)](https://erichorvitz.com/uiact.htm) lists "considering the status of a user's attention in the timing of services" as principle 3 of mixed-initiative interfaces.
  - [Amershi et al. (CHI 2019)](https://doi.org/10.1145/3290605.3300233), guideline G3: "Time services based on context." I read the guideline's wording on Microsoft Research's page; the paper's PDF did not load.
- **When an interruption arrives matters.**
  - [Adamczyk & Bailey (CHI 2004)](https://doi.org/10.1145/985692.985727): interrupting at better moments within a task, at task boundaries, produced less annoyance, frustration and time pressure.
  - [McFarlane (2002)](https://doi.org/10.1207/S15327051HCI1701_2) compared four ways of coordinating interruptions with 36 participants in a dual task:
    - *immediate*: shown at once;
    - *negotiated*: announced, and the user decides when to handle it;
    - *mediated*: held until a workload measure is low;
    - *scheduled*: delivered every 25 s.
  - His conclusion: "Negotiation support is the best overall solution except where small differences in the timeliness of handling interruptions is critical and then immediate is best."
  - My mapping, which is reasoning, not his: fixed turn-taking resembles scheduled, pause-triggered resembles mediated (the system judges the moment from behaviour), and on-demand puts timing entirely with the user, nearest to negotiated.
- **Co-creative systems mostly take turns.**
  - [Rezwana & Maher (ACM TOCHI 2023)](https://doi.org/10.1145/3519026) coded 92 co-creative systems with their COFI framework. 89.1% use turn-taking (10.9% parallel), and initiative timing is planned in 86.8%.
  - So pause-triggered help is a rarer, "spontaneous" initiative.
  - [Winston & Magerko (AIIDE 2017)](https://doi.org/10.1609/aiide.v13i1.12931) found "reduced user experience in the turn-taking version" of a co-creative dance agent, in a preliminary study with 11 participants. Turn-taking is the default, not a proven best.
- **In co-drawing, people want to lead.** [DuetDraw (Oh et al., CHI 2018)](https://doi.org/10.1145/3173574.3174223) varied who leads, with 30 people. Users wanted to lead, and wanted the AI to explain itself only when they asked.
- **Proactive vs on-demand help: the evidence points both ways.**
  - [Chen et al. (CHI 2025)](https://doi.org/10.1145/3706598.3714002), with 65 students programming, offered suggestions when the user had been idle for 5 s, "likely due to planning and brainstorming", at most every 20 s, and when code ran (§4.3). The 5 s came from pilots with 4 participants.
    - Proactive variants raised test cases passed by 12.1% ± 5.1%, 18% ± 5.8% and 11.6% ± 5.0% over a non-proactive chat (§6.1).
    - 90% and 80% preferred the two main variants over the baseline. Only 47% preferred the "Persistent" variant, which waited less between suggestions and showed more of them; some called it "distracting" and "annoying" (§6.2).
    - Note the assumption: they read idle time as planning *and* as a good moment to help. RQ1 tests exactly that assumption in drawing.
  - [Razzaq & Heffernan (ITS 2010)](https://doi.org/10.1007/978-3-642-13388-6_39): students "learned reliably more with hints-on-demand than proactive hints" given after errors, especially those who ask for many hints. There was no significant difference for students who asked for few.
- **The closest prior work already ties timing to sketching.**
  - [Zhao et al. (CHI 2026)](https://doi.org/10.1145/3772318.3791026) compared two techniques with 30 participants: AutoSketch, an on-demand completion before image generation, and BackSketch, editable sketches after generation. They used full counterbalancing and an adapted MICSI questionnaire.
  - They write: "the timing of an AI intervention shapes creative exploration" (§6.1).
  - AutoSketch raised the single agency item ("collaborating as equals") from 4.30 to 4.97, p = .035, with paired t-tests and no correction for multiple comparisons.
  - Their timing is *phase* (before vs after generation) in sketch-to-image. They did not test moments within drawing, turn-taking or pause-triggered help.
- **Proactive prompts in sketching are not always felt as interruptions.** In [SketchDynamics (Li et al., CHI 2026)](https://arxiv.org/abs/2601.20622), with 8 participants, "rather than perceiving them as interruptions, several described them as 'helpful checks'". These were clarification questions about the user's sketch, not strokes offered mid-drawing.
- **A pause can be thinking.** [Roller & Cheng (CogSci 2014)](https://users.sussex.ac.uk/~peterch/papers/RollerCheng-CogSci14-paper353.pdf) treat the pause before a drawing action as reflecting "the amount of cognition required", revealing "boundaries between the processing of successive chunks".
  - This was diagram drawing (AVOW diagrams), with five participants per the abstract (the results section says six). It is indirect evidence for creative sketching.
  - I read this PDF through a fetch tool's summary with verbatim quotes, not page by page.
- **Also relevant:**
  - [Mozannar et al. (AAAI 2024)](https://arxiv.org/abs/2306.04930v3) learn when to show or hide code suggestions (abstract read).
  - [Son et al. (2026 preprint)](https://arxiv.org/html/2603.02050v5) proposed, but did not test, agents that pause in a shared Figma file.
  - [Lin et al. (2023)](https://arxiv.org/abs/2305.07465) found that preference for a full mixed-initiative system differed across expertise groups, in a story-writing study with 185 participants.

### Open (no study found in what I opened)

- A comparison of fixed turn-taking, pause-triggered and on-demand AI strokes in one stroke-level co-sketching task.
- A test of whether a pause while sketching means "help me" or "I'm thinking". Interruption research treats breakpoints as good moments to interrupt; drawing research reads long pauses as planning. Both cannot be the right trigger for help.
- Control and interruption as measured outcomes of co-sketching (slide 10).

### This study adds (planned pilot, not yet run)

- RQ1: pause labels collected by stimulated recall.
- RQ2: a within-subject comparison of three timing policies in which only timing varies.
- Effect sizes with confidence intervals and no confirmatory claims. A negative result (pauses are mostly thinking) is still a finding: it says pause-triggered help is the wrong design.

**How to state the novelty.** "Searches of Crossref, arXiv and the web found no study comparing fixed turn-taking, pause-triggered and on-demand AI strokes in co-sketching. Semantic Scholar and OpenAlex did not load, and some co-drawing papers were seen only as metadata." Don't say "first" or "never studied".

## Slide 12: when is a pause an invitation for AI assistance?

- **RQ1.** Do drawing pauses indicate a need for AI assistance or productive creative reflection?
- **RQ2.** How do fixed turn-taking, pause-triggered, and on-demand assistance affect perceived control, interruptions, and sketching performance?
- **The three strips.**
  - Turn-taking is SketchAgent's collaborative mode: the agent adds a stroke after every user stroke.
  - Pause-triggered offers a stroke when the pen has been idle longer than a threshold.
  - On-demand draws only when the user asks, as AutoSketch does in Zhao et al.
  - The strips are schematic, and the pause threshold and request button are design choices for the pilot.
- **Why RQ1 comes first.** Pause-triggered help assumes a pause is a good moment. Interruption research supports that for task boundaries (Adamczyk & Bailey), but drawing research reads long pauses as planning (Roller & Cheng). If most pauses are reflection, pause-triggered help interrupts thinking, and RQ2's pause condition is testing the wrong signal.
- **Competing predictions.** Stating them makes the study falsifiable:
  - from interruption research: pause-triggered is felt as less interrupting than turn-taking;
  - from DuetDraw, McFarlane and Razzaq: on-demand gives the most perceived control, but people who rarely ask get little help;
  - from Chen et al.: proactive help can raise performance, so pause-triggered may beat on-demand on the sketch itself.
- *If asked "isn't this just Zhao et al.?":* they compare help before vs after image generation in sketch-to-image, against a baseline tool. They don't compare turn-taking, pause-triggered and on-demand strokes, and their output is an image, not a co-drawn sketch.
- *If asked "isn't this just Chen et al.?":* that is programming, not drawing. Their 5 s idle trigger came from a 4-person pilot, and they assumed idle time was "likely due to planning and brainstorming" without asking users what it meant. RQ1 does ask.

## Slide 13: the study design

Each design choice repairs a flaw shown earlier or answers a question from slide 11.

- **Phase 1 (RQ1): what pauses mean.**
  - People sketch alone while every stroke and pause is logged.
  - Right after each sketch, they replay it and label each long pause: "wanted help", "thinking", or "other" (stimulated recall).
  - Report the share of each label by pause length, and choose the Phase 2 pause threshold from these data rather than guessing. Chen et al.'s 5 s is a reference point, not a default.
  - The labels are retrospective and may be rationalised. Label immediately after each sketch, and report this as a limitation.
- **Phase 2 (RQ2): the three policies.**
  - Within-subject, all 6 orders, with concepts counterbalanced across conditions. This repairs SketchFlex's fixed order.
  - Include concepts the agent fails to draw alone. This repairs SketchAgent's 8 easy concepts.
  - The same people do Phase 1 first, so it also serves as practice.
- **Held constant, so only timing varies.**
  - One model at temperature 0. SketchAgent itself uses temperature 0 and top-k 1 for controlled experiments (Suppl. p. 15).
  - The next AI stroke is generated in the background after every user stroke in every condition, so the delay is the same everywhere.
  - Conditions are shown under neutral names, because of participant response bias (Dell et al.).
- **Measures.**
  - *Perceived control:* adapted MICSI items, as Zhao et al. adapted them from Lawton et al., plus DuetDraw-style controllability.
  - *Interruption:*
    - a self-report item;
    - AI strokes the user undoes;
    - resumption lag. In interruption research this is the time between leaving the interrupting task and resuming the main one ([Trafton et al., IJHCS 2003](https://doi.org/10.1016/S1071-5819%2803%2900023-5)). Here I adapt it as the time from an AI stroke appearing to the user's next pen-down; say it is an adaptation.
  - *Performance:* CLIP top-1 as in SketchAgent (a check that timing doesn't make sketches worse, not the main outcome), blind outside raters (which copies SketchAgent's strength), and completion time (which copies GapFill's).
- **Analysis.**
  - Friedman, then pairwise Wilcoxon signed-rank with Holm correction, with effect sizes and bootstrap confidence intervals. This is exploratory.
  - **Sample size: aim for 12.** With 6 people, the smallest possible two-sided Wilcoxon p is 2/2⁶ = .031, which is above Holm's first threshold of .05/3 = .017. So no pairwise difference could pass, whatever the data. At 12, the floor is .0005.
  - If you end up with 6, report effect sizes only.
- **"If true / if false"** states in advance which result supports or refutes the idea:
  - *If true:* "help" pauses predict accepted AI strokes, and pause-triggered beats turn-taking on control and interruption.
  - *If false:* most pauses are "thinking", or there is no difference. A pause is then the wrong trigger, which is still worth reporting.
- **Main risk: speed.** An agent stroke takes about 8 s. If generation starts when the pause starts, the stroke arrives after the user has moved on, and the pause condition becomes a slow condition. Pre-generation fixes that, and the 4 Nov technical test should measure the latency.
- **Threats to validity:**
  - novelty and fatigue (keep sessions under an hour);
  - AI stroke content differs by condition, because the canvas differs when help arrives;
  - one model's drawing ability;
  - CLIP measures recognisability, not quality;
  - API models can vary even at temperature 0;
  - a small, local sample.

**Timeline.** The course milestones, from the lecture 1 schedule:

| Date | Milestone |
| --- | --- |
| 28 Oct | Three proposals |
| 4 Nov | One proposal plus early technical test: pause detector, stroke latency |
| 13 Nov | Working interaction, demo, pilot plan (Progress 1) |
| 13–18 Nov | Pilot study window |
| 18 Nov | Pilot results and failures (Progress 2) |
| 25 Nov | Final presentation |
| 2 Dec | Report and code (to be confirmed) |

Phase 1 needs only stroke logging, with no AI, so it can run right after the 4 Nov technical test. That leaves 13–18 Nov for Phase 2.

### 14. References

- Everything on the slides traces to a page or section. All references were checked against Crossref or the paper itself.
- Lawton et al. (IUI 2023) is listed because Zhao et al. adapt MICSI from it. I saw only its metadata.
- I cloned the repositories but didn't run them. *If asked "does it run?":* "the first technical test is planned for 4 Nov."

## How to make it yours

About an hour of preparation is enough: memorise the spine, check the numbers in their sources, and learn the pattern every critique follows.

1. **Say the five-step argument from memory.**
2. **Check the numbers yourself** in the places listed below.
3. **Learn the pattern every critique follows:** the paper's claim, what the evidence actually shows, the named reason for the gap, and what would fix it. With that pattern you can rebuild any slide's argument and answer questions you didn't prepare for.

| Paper | Where to check the numbers |
| --- | --- |
| [SketchAgent](https://arxiv.org/abs/2411.17673v1) | §1 (problem); Table 1 and p. 6 (human-likeness test); §5.3; Suppl. pp. 15 and 18, Table 3 |
| [SketchFlex](https://arxiv.org/abs/2502.07556v1) | §5.1.1, §5.1.3–5.1.4; §5.3.1, including the "8/12" sentence on p. 11; §5.4.1 and §5.4.3; §6.6 |
| [GapFill](https://doi.org/10.1145/3772318.3790968) | §5.1.2–5.1.3, §5.2.1, §5.3.2, Fig. 13, §6.1.2–6.1.3, Appendices A–B |
| [Zhao et al.](https://doi.org/10.1145/3772318.3791026) | §4.2 (MICSI adaptation); Table 1, Q7 (agency); §6.1 (timing) |
| [Chen et al.](https://doi.org/10.1145/3706598.3714002) | §4.3 (5 s idle trigger, 4-person pilot); §5.3 (conditions); §6.1 (test cases passed); §6.2 (preferences) |
| [COFI](https://doi.org/10.1145/3519026) | Results: 92 systems, 89.1% turn-taking, 86.8% planned initiative |

## Caveats and confidence

Several critiques are my inferences, not established facts; present them as questions to the authors, not verdicts.

- **My inferences:**
  - the missing control in SketchAgent's co-sketching split;
  - the prompt-optimisation point as a bias in the backbone comparison (the authors say the prompts were optimised; the bias is my reading);
  - Friedman instead of Kruskal–Wallis for SketchFlex;
  - a possibly stronger baseline for GapFill;
  - the "partly" cells in the matrix;
  - the mapping of the three policies onto McFarlane's methods;
  - "resumption lag" adapted to co-sketching.
- **Prior-work search:** wider than last time but not systematic (see the search log). Semantic Scholar and OpenAlex did not load, and several co-drawing papers were seen only as metadata. Repeat a proper search before the 28 Oct proposals.
- **Confidence:**
  - high on the numbers and section locations, which I copied from the full texts;
  - medium-high on the critiques marked as mine;
  - medium that no published study compares these three timing policies in co-sketching. That is a gap in what I could reach, not proof of absence.

## Search log

Exact query strings from 20 Oct were not preserved; the routes and the papers opened are listed. Times are JST.

| When | Route | Opened (full text or relevant part) | Blocked or limited | Conclusion within reach |
| --- | --- | --- | --- | --- |
| 20 Oct | Crossref by container title (CHI 2024–2026) and title lookups | Candidate list for the course; DOIs for every reference | Semantic Scholar (HTTP 429) and OpenAlex (401) refused requests | — |
| 20–21 Oct | Web search and PDF downloads (arXiv, open ACM copies) on co-drawing, mixed-initiative, proactive and idle-triggered help, interruption timing | Zhao et al. 2026; SketchDynamics; DuetDraw; COFI; Winston & Magerko; Lin et al. 2023; Chen et al. 2025; Razzaq & Heffernan; Horvitz; McFarlane; Adamczyk & Bailey; Trafton et al.; Dell et al.; Mozannar et al. (abstract); Son et al.; Inkspire and InkIdeator (searched for timing passages only) | Amershi et al. PDF returned a web page (guideline read on MSR's page). Metadata only: Lawton, Grace & Ibarrola (DIS 2023), Fan et al. collabdraw (C&C 2019), Lawton et al. Reframer (IUI 2023). Altmann & Trafton 2002 downloaded, not read | No study found comparing turn-taking, pause-triggered and on-demand AI strokes in co-sketching. Zhao et al. vary phase, not moment. Inkspire suggests controlling "how much turn taking the AI should aim to have" as future work |
| 21 Oct | Web search: "Evidence of cognitive chunking in freehand sketching during design ideation" pauses abstract | Roller & Cheng 2014 (PDF via fetch summary); Kavakli et al. 1998 (abstract page) | Mao et al. 2020 (Design Studies), metadata only | Pauses in drawing have been read as planning; none of these tie pauses to wanting help |
| 21 Oct | Web search and arXiv API for "Drawing with Reframer" | — | Not on arXiv; Crossref metadata only | Cited only as MICSI's origin, as Zhao et al. state |
| 21 Oct | Crossref: Schön & Wiggins 1992; Goldschmidt 1991 | Metadata only | — | Background on sketching as reflection; not cited on slides |

One correction made during the search: a working note of mine attributed MICSI to Lin et al. (2023). Zhao et al. cite it to Lawton et al. (IUI 2023), and Lin et al. adapt Creativity Support Index items instead. This was fixed before anything shipped.

## Sources

- [SketchAgent: Language-Driven Sequential Sketch Generation (CVPR 2025, arXiv 2411.17673)](https://arxiv.org/abs/2411.17673v1)
- [SketchFlex: Facilitating Spatial-Semantic Coherence in Text-to-Image Generation with Region-Based Sketches (CHI 2025, arXiv 2502.07556)](https://arxiv.org/abs/2502.07556v1)
- [No Pixel Left Behind: Filling Gaps in Anime Colorization (CHI 2026)](https://doi.org/10.1145/3772318.3790968), with [code and model](https://github.com/marc2825/GapFill)
- [Zhao et al., Less Redraw, More Explore: Suggestion and Completion for Sketch-to-Image (CHI 2026)](https://doi.org/10.1145/3772318.3791026)
- [Oh et al., I Lead, You Help but Only with Enough Details (DuetDraw, CHI 2018)](https://doi.org/10.1145/3173574.3174223)
- [Rezwana & Maher, Designing Creative AI Partners with COFI (ACM TOCHI 30(5), 2023)](https://doi.org/10.1145/3519026)
- [Winston & Magerko, Turn-Taking with Improvisational Co-Creative Agents (AIIDE 2017)](https://doi.org/10.1609/aiide.v13i1.12931)
- [Lawton, Ibarrola, Ventura & Grace, Drawing with Reframer: Emergence and Control in Co-Creative AI (IUI 2023)](https://doi.org/10.1145/3581641.3584095), metadata only
- [Li et al., SketchDynamics (CHI 2026, arXiv 2601.20622)](https://arxiv.org/abs/2601.20622)
- [Lin et al., Beyond Prompts: Exploring the Design Space of Mixed-Initiative Co-Creativity Systems (2023, arXiv 2305.07465)](https://arxiv.org/abs/2305.07465)
- [Horvitz, Principles of Mixed-Initiative User Interfaces (CHI '99)](https://erichorvitz.com/uiact.htm)
- [Amershi et al., Guidelines for Human-AI Interaction (CHI 2019)](https://doi.org/10.1145/3290605.3300233)
- [McFarlane, Comparison of Four Primary Methods for Coordinating the Interruption of People in Human–Computer Interaction (HCI 17, 2002)](https://doi.org/10.1207/S15327051HCI1701_2)
- [Adamczyk & Bailey, If Not Now, When? (CHI 2004)](https://doi.org/10.1145/985692.985727)
- [Trafton, Altmann, Brock & Mintz, Preparing to Resume an Interrupted Task (IJHCS 58, 2003)](https://doi.org/10.1016/S1071-5819%2803%2900023-5)
- [Chen et al., Need Help? Designing Proactive AI Assistants for Programming (CHI 2025)](https://doi.org/10.1145/3706598.3714002)
- [Razzaq & Heffernan, Hints: Is It Better to Give or Wait to Be Asked? (ITS 2010)](https://doi.org/10.1007/978-3-642-13388-6_39)
- [Roller & Cheng, Observed Strategies in the Freehand Drawing of Complex Hierarchical Diagrams (CogSci 2014)](https://users.sussex.ac.uk/~peterch/papers/RollerCheng-CogSci14-paper353.pdf)
- [Mozannar et al., When to Show a Suggestion? Integrating Human Feedback in AI-Assisted Programming (AAAI 2024)](https://arxiv.org/abs/2306.04930v3)
- [Son et al., When to Hand Off, When to Work Together (arXiv 2603.02050, 2026 preprint)](https://arxiv.org/html/2603.02050v5)
- [Dell et al., "Yours Is Better!" Participant Response Bias in HCI (CHI 2012)](https://doi.org/10.1145/2207676.2208589)
- [Claude model deprecations](https://platform.claude.com/docs/en/about-claude/model-deprecations)
- I665E lecture 1 slides (course schedule and milestone dates), supplied by you
