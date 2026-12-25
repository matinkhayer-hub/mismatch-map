# Method

This page was written and committed before any claim was rated. The git history shows the order.
Results of the two rating passes were added later, in `data/ratings_pass1.yaml`, `data/ratings_pass2.yaml` and
`docs/rating_report.md`.

## What is rated

Each claim is one precise sentence. The wording was fixed before rating, because small changes in wording can change a
score. "Evening light delays sleep" and "people used to sleep much longer" need different evidence.

| ID | Claim that is rated |
|---|---|
| sugar-fat | People today often eat more than they need because a liking for sweet and fatty food evolved when such food was hard to get, and it is now cheap and always available. |
| sleep-light | Evening electric light makes people sleep later and less than humans did before electric light existed. |
| inactivity | Human bodies evolved with daily physical activity, so long-term inactivity raises the risk of heart disease and early death. |
| loneliness | Humans evolved to live among close family, so living far from family is a main cause of loneliness today. |
| social-comparison | Caring about status evolved in small groups, so constant exposure to people who seem better off on social media lowers well-being. |
| chronic-stress | The stress response evolved for short emergencies, so long-lasting modern pressures keep it switched on and damage health. |
| snakes-cars | People learn to fear snakes more easily than cars because snakes, unlike cars, were a danger to our ancestors. |
| notifications | Attention evolved to react to sudden signals, so frequent phone notifications weaken people's ability to concentrate. |
| myopia | Children's eyes evolved to grow in bright outdoor light, so spending childhood mostly indoors makes more children short-sighted. |
| allergy | The immune system evolved with constant contact with microbes and parasites, so losing that contact early in life leads to more allergies and asthma. |

## The four questions

Every score runs from 0 to 3. A higher score means better evidence for that one step. It never means that a behaviour is
good, natural or healthy.

### 1. Is there good evidence about the ancestral environment?

- **0** No relevant evidence, or the evidence points against the claimed past.
- **1** General reasoning, or a single living group used as a stand-in.
- **2** Several independent lines that agree, such as different small-scale societies, other primates or archaeology, with
  important gaps.
- **3** Direct evidence, such as fossils, ancient remains or genetics, that agrees with evidence from several societies.

### 2. Is there good evidence that the modern environment differs in the way claimed?

- **0** No relevant evidence, or the claimed difference is contradicted.
- **1** The difference is assumed, or measured in one weak comparison.
- **2** Measured in several places, but with exceptions, or only part of the claimed difference is shown.
- **3** Large, well measured and not seriously disputed, or true by definition because the thing did not exist before.

### 3. Is there good evidence that this difference causes the problem?

- **0** No relevant evidence, or good tests contradict it.
- **1** Mostly correlations or short laboratory effects, or the evidence conflicts.
- **2** At least one good experiment or several strong designs, but effects are small, partial, short-term or debated.
- **3** Consistent experiments and long-term evidence on the real outcome.

### 4. Does the evolutionary explanation predict something that competing explanations do not?

- **0** No distinct prediction was found, or a distinct prediction was tested and mostly failed.
- **1** A distinct prediction exists, but it is untested or its results are mixed.
- **2** At least one distinct prediction was tested and supported, although a rival could still be adjusted to fit.
- **3** Several distinct predictions were tested and supported against named rivals.

"Competing explanations" include learning, culture, price and marketing, poverty, genetic drift, reverse causation, and
developmental mismatch.

## Low scores have two meanings

A 0 or 1 can mean that nobody has tested the step, or that it was tested and did not hold. These are very different, so
each score also carries a label:

- **supported**: the evidence mostly agrees with this step
- **mixed**: good evidence points both ways, or supports only part of the step
- **untested**: little or no direct evidence was found
- **contradicted**: the best evidence found goes against this step

## No total score

The four scores are never added or averaged. A claim can have excellent evidence that something is harmful and almost
none that evolution explains why. One total would hide that.

## Rating procedure

1. Read the notes for all sources on a claim. Rate the four questions and write a reason that names its sources.
2. Rate all ten claims before revising any of them. Commit this as pass 1.
3. Rate everything again from the evidence notes, this time one question at a time across all claims and in a different
   claim order. Commit this as pass 2.
4. Compare the passes. Where they differ, the **lower** score is published, and both scores and the reason are shown.

5. *Added after both passes, on 2026-12-25.* While each claim page is written, every sentence is checked against its
   source. If that shows that a published score breaks the definitions above, the score is corrected in
   `data/corrections.yaml` with a date and a reason. The two pass files are never edited.

## Known weaknesses of this procedure

- **The second pass was not blind.** The same AI system did both passes in one working session, so the first scores were
  still in its context. Changing the order reduces copying but does not remove it. Agreement between the passes shows
  consistency, not correctness, and must not be read as agreement between independent raters.
- Sources were chosen by targeted search, not by a systematic review. Important studies may be missing.
- About half of the sources were read only as abstracts. Each one is labelled.
- The search was mostly in English.
- No expert has reviewed the ratings yet.

## Observed, inferred, hypothesis

Every claim page separates three things:

- **Observed**: what studies measured
- **Inferred**: what follows from the observations if certain assumptions hold
- **Hypothesis**: the evolutionary story that is still open

## What the ratings do not mean

"Evolved" or "natural" does not mean healthy, good or unavoidable. Our ancestors also faced high child mortality,
infections and hunger. Nothing here is medical, diet or treatment advice. For personal health questions, please talk to a
qualified professional.
