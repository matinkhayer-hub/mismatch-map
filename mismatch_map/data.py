"""Load claims and sources, and check that every file follows the rules in docs/method.md."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CLAIMS_DIR = ROOT / "claims"
SOURCES_FILE = ROOT / "data" / "sources.yaml"

QUESTIONS = {
    "ancestral": {
        "short": "The past",
        "full": "Is there good evidence about the ancestral environment?",
    },
    "modern": {
        "short": "Modern difference",
        "full": "Is there good evidence that the modern environment differs in the way claimed?",
    },
    "cause": {
        "short": "Cause",
        "full": "Is there good evidence that this difference causes the problem?",
    },
    "distinct": {
        "short": "Distinct prediction",
        "full": "Does the evolutionary explanation predict something that competing explanations do not?",
    },
}

# What each score means, shortened from docs/method.md.
SCALE = {
    "ancestral": [
        "No relevant evidence, or it points against the claimed past",
        "General reasoning, or one living group as a stand-in",
        "Several independent lines agree, with important gaps",
        "Direct evidence such as fossils agrees with several societies",
    ],
    "modern": [
        "No relevant evidence, or the difference is contradicted",
        "Assumed, or measured in one weak comparison",
        "Measured in several places, with exceptions or only in part",
        "Large and well measured, or true by definition",
    ],
    "cause": [
        "No relevant evidence, or good tests contradict it",
        "Mostly correlations or short laboratory effects",
        "A good experiment or several strong designs, but small or debated effects",
        "Consistent experiments and long-term evidence on the real outcome",
    ],
    "distinct": [
        "No distinct prediction found, or one was tested and mostly failed",
        "A distinct prediction exists, but it is untested or results are mixed",
        "At least one distinct prediction was tested and supported",
        "Several distinct predictions beat named rivals",
    ],
}

STATES = {
    "supported": "the evidence mostly agrees with this step",
    "mixed": "good evidence points both ways, or supports only part of this step",
    "untested": "little or no direct evidence was found",
    "contradicted": "the best evidence found goes against this step",
}

TEXT_FIELDS = ["id", "topic", "question", "popular_version", "claim", "bottom_line", "past_note"]
CITED_LISTS = ["observed", "inferred", "hypothesis", "evidence_for", "evidence_against", "alternatives"]
# Competing explanations may be plausible ideas that no source here tested, but the text must then say so.
MAY_LACK_SOURCES = {"alternatives"}
SOURCE_FIELDS = [
    "id", "section", "authors", "year", "title", "venue", "kind", "access", "finding", "sample", "limits", "past", "use",
]
ACCESS_LABELS = {
    "full": "Whole text read",
    "sections": "Full text opened: abstract, key results and limits read",
    "abstract": "Abstract only",
    "transcript": "Transcript read",
    "webpage": "Web page read",
}

DOI_PATTERN = re.compile(r"^10\.\d{4,9}/[^\s\"<>]+$")
URL_PATTERN = re.compile(r"^https://[A-Za-z0-9.-]+\.[a-z]{2,}(/[^\s\"<>]*)?$")


class DataError(Exception):
    """Raised when a data file breaks a rule."""


def read_yaml(path):
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def source_link(source):
    return f"https://doi.org/{source['doi']}" if source.get("doi") else source["url"]


def source_label(source):
    """Short in-text label such as 'Yetish et al. 2015'."""
    if source.get("label"):  # web pages: two pages by one organisation would otherwise look the same
        return source["label"]
    names = source["authors"]
    if source.get("et_al") or len(names) > 2:
        who = f"{names[0]} et al."
    else:
        who = " & ".join(names)
    return f"{who} {source['year']}"


def cited_ids(claim):
    """Every source id used in a claim, in order of first use."""
    seen = []
    groups = [item.get("sources", []) for field in CITED_LISTS for item in claim[field]]
    groups += [claim["scores"][q]["sources"] for q in QUESTIONS]
    for group in groups:
        for source_id in group:
            if source_id not in seen:
                seen.append(source_id)
    return seen


def validate_source(source):
    name = source.get("id", "source without id")
    errors = [f"{name}: missing '{f}'" for f in SOURCE_FIELDS if not source.get(f)]
    if source.get("access") not in ACCESS_LABELS:
        errors.append(f"{name}: access must be one of {', '.join(ACCESS_LABELS)}")
    if bool(source.get("doi")) == bool(source.get("url")):
        errors.append(f"{name}: give exactly one of 'doi' or 'url'")
    if source.get("doi") and not DOI_PATTERN.match(str(source["doi"])):
        errors.append(f"{name}: '{source['doi']}' is not a correctly formed DOI")
    if source.get("url") and not URL_PATTERN.match(str(source["url"])):
        errors.append(f"{name}: '{source['url']}' is not a correctly formed https link")
    return errors


def _is_text(value):
    return isinstance(value, str) and bool(value.strip())


def _check_items(name, claim, field, sources):
    items = claim.get(field)
    if not isinstance(items, list) or not items:
        return [f"{name}: '{field}' needs at least one entry"]
    errors = []
    for number, item in enumerate(items, start=1):
        where = f"{name}: {field} #{number}"
        if not isinstance(item, dict) or not _is_text(item.get("text")):
            errors.append(f"{where} needs text")
            continue
        if field == "alternatives" and not _is_text(item.get("name")):
            errors.append(f"{where} needs a name")
        ids = item.get("sources") or []
        if not ids and field not in MAY_LACK_SOURCES:
            errors.append(f"{where} needs at least one source")
        if not ids and field in MAY_LACK_SOURCES and "did not test" not in item["text"]:
            errors.append(f"{where} has no source, so its text must say that the sources did not test it")
        errors += [f"{where} cites unknown source '{i}'" for i in ids if i not in sources]
    return errors


def _check_scores(name, claim, sources):
    scores = claim.get("scores")
    if not isinstance(scores, dict):
        return [f"{name}: 'scores' is missing"]
    errors = [f"{name}: unknown score '{q}' (there is no total score)" for q in scores if q not in QUESTIONS]
    for question in QUESTIONS:
        where = f"{name}: score '{question}'"
        entry = scores.get(question)
        if not isinstance(entry, dict):
            errors.append(f"{where} is missing")
            continue
        value = entry.get("score")
        if type(value) is not int or not 0 <= value <= 3:
            errors.append(f"{where} must be a whole number from 0 to 3, not {value!r}")
        if entry.get("state") not in STATES:
            errors.append(f"{where} needs a state: {', '.join(STATES)}")
        if not _is_text(entry.get("reason")) or len(entry["reason"].split()) < 8:
            errors.append(f"{where} needs a reason of at least 8 words")
        ids = entry.get("sources") or []
        if not ids and entry.get("state") != "untested":
            errors.append(f"{where} needs at least one source")
        errors += [f"{where} cites unknown source '{i}'" for i in ids if i not in sources]
    return errors


def validate_claim(claim, sources, filename=None):
    """Return a list of problems. An empty list means the claim is valid."""
    if not isinstance(claim, dict):
        return [f"{filename}: file is empty or not a mapping"]
    name = claim.get("id") or filename or "claim without id"
    errors = [f"{name}: missing '{f}'" for f in TEXT_FIELDS if not _is_text(claim.get(f))]
    if filename and Path(filename).stem != claim.get("id"):
        errors.append(f"{name}: id must match the file name '{filename}'")
    if type(claim.get("order")) is not int:
        errors.append(f"{name}: 'order' must be a whole number")
    against = claim.get("would_count_against")
    if not isinstance(against, list) or not against or not all(_is_text(x) for x in against):
        errors.append(f"{name}: 'would_count_against' needs at least one line of text")
    for field in CITED_LISTS:
        errors += _check_items(name, claim, field, sources)
    errors += _check_scores(name, claim, sources)
    if errors:
        return errors

    used = cited_ids(claim)
    if len(used) < 3:
        errors.append(f"{name}: needs at least 3 different sources")
    opposing = {i for item in claim["evidence_against"] for i in item["sources"]}
    if not any(sources[i].get("critique") for i in opposing):
        errors.append(f"{name}: 'evidence_against' needs at least one source marked 'critique: true'")
    return errors


def load_all(claims_dir=CLAIMS_DIR, sources_file=SOURCES_FILE):
    """Load and check everything. Returns (claims sorted by order, sources by id)."""
    source_list = read_yaml(sources_file)
    errors = [e for s in source_list for e in validate_source(s)]
    sources = {s.get("id"): s for s in source_list}
    if len(sources) != len(source_list):
        errors.append("sources.yaml: two sources share an id")

    claims = []
    for path in sorted(Path(claims_dir).glob("*.yaml")):
        claim = read_yaml(path)
        errors += validate_claim(claim, sources, path.name)
        claims.append(claim)
    if not claims:
        errors.append("no claim files found")
    if not errors and len({c["order"] for c in claims}) != len(claims):
        errors.append("two claims share the same 'order'")
    if errors:
        raise DataError("\n".join(errors))
    return sorted(claims, key=lambda c: c["order"]), sources
