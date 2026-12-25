# Plan

## The question

Many popular books and videos say that a modern problem exists because we live in a world we did not evolve for. Which of these claims have good evidence, and which are mostly speculation?

## Who it is for

Psychology students, teachers, science writers and curious people without a research background.

## Scope

- Ten claims from ten parts of modern life.
- For each claim: the popular version, the exact claim we rated, four separate scores with reasons, evidence for and against, competing explanations, what would count against it, and a link to every source.
- A "guess first" mode and a page that compares all claims.
- Everything runs on the reader's own computer, without an account, an API key or an internet connection. Only opening a source link needs the internet.

## Out of scope

- More than ten claims in the first version. Ten careful claims are more useful than fifty shallow ones.
- One total score. It would hide the weak step in an argument.
- Medical, diet or treatment advice.
- Claims that rank or stereotype sexes, ethnic groups or cultures.
- A systematic review or a new meta-analysis. The sources come from targeted searches.
- User accounts, stored guesses, a database, or a hosted website.

## Architecture

| Part | What it does |
|---|---|
| `data/sources.yaml` | One record for each source: citation, link, finding, sample, limits, and what it can say about the past |
| `claims/*.yaml` | One file for each claim. It cites sources by their id |
| `data/ratings_pass1.yaml`, `data/ratings_pass2.yaml` | The two rating passes, kept as they were written |
| `data/corrections.yaml` | Later changes to a score, each with a date and a reason |
| `mismatch_map/data.py` | Loads the files and checks them |
| `mismatch_map/validate.py` | Runs the same checks from the command line |
| `mismatch_map/render.py` | Turns the data into safe HTML |
| `mismatch_map/style.css` | Colours, type and layout, for light and dark mode |
| `mismatch_map/contours.svg` | Decorative map lines, drawn by `scripts/build_background.py` |
| `mismatch_map/ratings.py` | Works out the published scores from the two passes and any corrections |
| `mismatch_map/pages.py`, `app.py` | The Streamlit pages |
| `scripts/` | Builds the generated documents and checks citations online |
| `tests/` | Offline tests for the data rules, the ratings and the pages |

Claims are plain text files, so a person can propose or challenge a claim without changing any code. The app and the command line use the same checks, so a broken file cannot be shown.

## Order of work

1. Research and source registry.
2. Method, written before any rating. Then two rating passes.
3. A small working version with three claims.
4. The other seven claims, the guess mode and the comparison page.
5. Citation check, tests and a check in a real browser.
6. README, licences, contribution guide and automatic checks.

## How we measure success

- A person who has never seen the project can clone it, follow the README and open the explorer in under 10 minutes.
- Every claim page shows the claim, evidence for and against, competing explanations and a working link for every source.
- Every claim has at least one opposing source and a reason for each of its four scores.
- For every source, the title, first author, year and DOI match a public record, or the difference is explained.
- All tests and the validation pass on a fresh copy.
- Not measured yet: whether readers understand the ratings, and whether experts agree with them. Both need real people.
