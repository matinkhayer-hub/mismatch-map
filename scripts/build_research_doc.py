"""Build docs/research.md from data/sources.yaml and data/projects.yaml."""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent

ACCESS = {
    "full": "whole text read",
    "sections": "full text opened: abstract, key results and limits read",
    "abstract": "abstract only",
    "transcript": "transcript read from start to end",
    "webpage": "web page read",
}
SECTIONS = [
    ("theory", "1. The mismatch hypothesis itself"),
    ("lecture", "2. Lectures (transcripts read)"),
    ("topic", "3. Sources for the ten claims"),
]
INTRO = """# Research notes

This file is generated from `data/sources.yaml` and `data/projects.yaml` by
`python scripts/build_research_doc.py`. Edit the data files, not this page.

Read on 2026-12-25. Every source here was opened. Sources that could not be opened are not cited.
"Abstract only" means exactly that: such a source supports its headline result here, not details of its methods.

## What the field says about testing a mismatch claim

- A claim needs a named trait, a past environment, a modern environment, evidence of harm now, and a mechanism
  that links the change to the harm (lloyd2024, lea2023).
- Evidence against a claim would include: the problem is just as common where the modern feature is missing, changing
  the modern feature does not change the problem, the past environment did not differ in the claimed way, or another
  explanation predicts the same facts.
- Showing that a modern exposure is harmful does not show that evolution is the reason. Critics make this point
  strongly (bolhuis2011), and it is the most common gap in the claims reviewed here.
- There was no single stable ancestral environment, and humans kept evolving (bolhuis2011, griffiths2023).
- People also build environments that suit them, so new does not mean worse (laland2006, gurven2020).

## How present-day small-scale societies are used

Present-day foragers, herders and farmers are modern people with their own histories. They trade, use modern tools,
and live on land shaped by their neighbours. A study of them can show that a pattern is possible without electric light,
supermarkets or cars. It cannot show what people did 50,000 years ago. Each note says what a study can and cannot
tell us about the past.
"""


def link(source):
    return f"https://doi.org/{source['doi']}" if source.get("doi") else source["url"]


def names(source):
    text = ", ".join(source["authors"])
    return text + (" et al." if source.get("et_al") else "")


def render(source):
    title = f"### {source['id']}: {source['title']}"
    if source.get("critique"):
        title += " (critique or challenge)"
    rows = [
        ("Citation", f"{names(source)} ({source['year']}). {source['venue']}. {link(source)}"),
        ("Type", source["kind"]),
        ("What was read", ACCESS[source["access"]]),
        ("Main finding", source["finding"]),
        ("Sample", source["sample"]),
        ("Limits", source["limits"]),
        ("What it can say about the past", source["past"]),
        ("What it means here", source["use"]),
    ]
    return "\n".join([title, ""] + [f"- **{k}:** {v}" for k, v in rows]) + "\n"


def build():
    sources = yaml.safe_load((ROOT / "data/sources.yaml").read_text(encoding="utf-8"))
    projects = yaml.safe_load((ROOT / "data/projects.yaml").read_text(encoding="utf-8"))
    parts = [INTRO]
    for key, heading in SECTIONS:
        parts.append(f"## {heading}\n")
        parts.extend(render(s) for s in sources if s["section"] == key)
    parts.append("## 4. Existing projects\n")
    parts.append("| Project | What it does | License | Last push | What it lacks for this purpose |")
    parts.append("|---|---|---|---|---|")
    parts.extend(
        f"| [{p['name']}]({p['url']}) | {p['does']} | {p['license']} | {p['last_push']} | {p['lacks']} |"
        for p in projects
    )
    parts.append(
        "\n**Gap:** none of these five shows a popular claim next to its evidence, its rival explanations and a separate"
        "\nrating for each step of the reasoning. That gap is what this project fills.\n"
    )
    return "\n".join(parts)


if __name__ == "__main__":
    out = ROOT / "docs/research.md"
    out.write_text(build(), encoding="utf-8")
    print(f"wrote {out.relative_to(ROOT)}")
