# How to propose or challenge a claim

Corrections are very welcome. The ratings are AI-assisted and no expert has reviewed them yet. You do not need to write
code: every claim is a plain text file.

## Challenge a rating or a sentence

Open an issue, or send a pull request, and tell us:

1. **Which claim and which question.** For example: `sleep-light`, "Cause".
2. **What is wrong.** For example: the sentence says more than the study shows, a better study exists, or the score does
   not fit the definitions in [docs/method.md](docs/method.md).
3. **Your source,** with a DOI or a link. Please say whether you read the whole text or only the abstract.

If a score should change:

- Edit the score and its reason in the claim file.
- Add an entry to `data/corrections.yaml` with the old score, the new score, the date and the reason.
- Do not edit `data/ratings_pass1.yaml` or `data/ratings_pass2.yaml`. They are a record of what was rated first.

## Propose a new claim

A good claim names one trait, one change in the environment and one problem. "Modern life is bad for us" is too broad.
Write down the exact wording before you look for evidence, so the wording does not follow the results.

1. Read at least three sources. At least one must challenge the claim. Prefer meta-analyses, systematic reviews and
   studies from more than one kind of society.
2. Add each new source to `data/sources.yaml`. Copy an existing entry and keep all its fields. Mark a challenging source
   with `critique: true`. Only add a source that you opened yourself.
3. Add the exact wording of the claim to `docs/method.md`.
4. Copy a file in `claims/`, give it a new name, and set `id` to the same name.
5. Rate the four questions with the definitions in the method. Then rate them again on another day, or better, ask a
   second person who has not seen your scores. Add both ratings to the two files in `data/`. The lower score is published.

## Rules for the text

- Write your own summary. Do not copy sentences from a paper.
- Say only what the source shows. If you read only the abstract, stay with its main result.
- Keep what was observed, what is inferred and what is still a hypothesis apart.
- Do not treat present-day hunter-gatherers as copies of ancient humans.
- Do not rank or stereotype sexes, ethnic groups or cultures.
- Do not give medical, diet or treatment advice.
- "Evolved" does not mean healthy, good or unavoidable.

## Check your change

Install the tools once, as in the README, and then:

```bash
pip install -r requirements-dev.txt
python -m mismatch_map.validate
python scripts/build_research_doc.py
python scripts/build_rating_report.py
python -m pytest
```

One test expects exactly ten claims. If you add one, change that number in `tests/test_data.py`.

If you added or changed a source, also run this. It needs the internet:

```bash
python scripts/check_citations.py
```
