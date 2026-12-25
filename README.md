<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/images/banner-dark.png">
  <img src="docs/images/banner-light.png" alt="Mismatch Map: which claims about our evolution are well supported, and which are mostly speculation? An example claim, why snakes scare us more than cars, scores 2, 3, 1 and 0 of 3 on four questions.">
</picture>

# Mismatch Map

**Is it really in our evolution?** Popular books and videos often say that a modern problem exists because we live in a
world we did not evolve for. This idea is called evolutionary mismatch. Mismatch Map is a small offline explorer that
shows, for ten such claims, how good the evidence is and what else could explain the problem.

> **The ratings are AI-assisted judgments. No expert has reviewed them yet.** If you find a mistake, please
> [challenge it](CONTRIBUTING.md).

![Start page with a list of topics](docs/images/start.jpg)

## What you can do

- **Explore:** pick a part of modern life and see the claim, four separate ratings with reasons, evidence for and against,
  competing explanations and a link to every source.
- **Guess first:** guess how strong the evidence is, then see the ratings.
- **Compare:** see all ten claims side by side.

![Four ratings for one claim](docs/images/claim.jpg)

![Part of the table that compares all ten claims](docs/images/compare.jpg)

## Install and run

You need [Python](https://www.python.org/downloads/) 3.9 or newer and [Git](https://git-scm.com/downloads). You need the
internet to install, but not to use the explorer. There is no account and no API key.

1. Copy the project to your computer:

   ```bash
   git clone https://github.com/matinkhayer-hub/mismatch-map.git
   cd mismatch-map
   ```

2. Make a separate place for the packages and install them.

   On macOS or Linux:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

   On Windows (PowerShell):

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

3. Start the explorer:

   ```bash
   streamlit run app.py
   ```

Your browser opens by itself. If it does not, go to http://localhost:8501. To stop, press Ctrl+C in the terminal.

## What we found

- **The past is often guessed.** Only four of the ten claims score 2 or more for evidence about the ancestral environment.
- **A cause is easier to show than an evolutionary reason.** Time outdoors clearly lowers new cases of short-sightedness, but no source
  shows that evolution explains it better than ordinary light biology.
- **No claim scores above 1 of 3 on the last question,** which asks for a prediction that competing explanations do not
  make. This does not prove the claims false. For five claims we found no test of such a prediction. For two, the best
  evidence goes against it.

## How the ratings work

Each claim gets four scores from 0 to 3:

1. Is there good evidence about the ancestral environment?
2. Is there good evidence that the modern environment differs in the way claimed?
3. Is there good evidence that this difference causes the problem?
4. Does the evolutionary explanation predict something that competing explanations do not?

Each score has a reason and a label: supported, mixed, untested or contradicted. There is no total score, because it would
hide the weak step. The definitions were written before any claim was rated. All claims were rated twice, and the lower
score is published. Two scores were lowered later, when a closer look showed that a study did not test the exact claim.
Read more in [the method](docs/method.md) and [the rating report](docs/rating_report.md).

## Limits

- An AI system chose the sources, wrote the text and gave the ratings. No expert has checked them.
- The second rating was not blind, so agreement between the two does not prove that the ratings are right.
- 36 of the 73 sources were read only as abstracts. Every source shows what was read.
- Sources come from targeted searches, mostly in English. This is not a systematic review.
- Present-day hunter-gatherers and farmers are modern people, not copies of ancient humans.
- "Evolved" or "natural" does not mean healthy, good or unavoidable.
- This is not medical, diet or treatment advice. For personal health questions, please talk to a qualified professional.

## Check the project yourself

```bash
pip install -r requirements-dev.txt
python -m mismatch_map.validate      # checks every claim file
python -m pytest                     # runs the tests
python scripts/check_citations.py    # compares sources with public records, needs the internet
```

The last [citation check](docs/citation_check.md) matched 72 of 73 sources with public records. The other one has a small
difference in an author name, which is explained there.

## References

Every source, with its main finding, sample and limits, is in [docs/research.md](docs/research.md). These shaped the method
most:

- Lloyd, Rao, Wilson & Sober (2024). Evolutionary Mismatch and How To Evaluate It: A Basic Tutorial.
  https://doi.org/10.5281/zenodo.13966113
- Li, van Vugt & Colarelli (2018). The Evolutionary Mismatch Hypothesis: Implications for Psychological Science.
  https://doi.org/10.1177/0963721417731378
- Bolhuis et al. (2011), a critique. Darwin in Mind: New Opportunities for Evolutionary Psychology. https://doi.org/10.1371/journal.pbio.1001109
- Laland & Brown (2006), a critique. Niche construction, human behavior, and the adaptive-lag hypothesis. https://doi.org/10.1002/evan.20093

## Licence

The code is under the [MIT License](LICENSE). The written claims, notes and documents are under
[CC BY 4.0](LICENSE-CLAIMS.md).
