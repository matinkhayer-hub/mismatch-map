"""The data files follow the rules, and the rules catch broken files."""
import copy

import pytest

from mismatch_map.data import QUESTIONS, ROOT, DataError, cited_ids, load_all, validate_claim, validate_source
from mismatch_map.ratings import published_ratings
from scripts import build_rating_report, build_research_doc

CLAIMS, SOURCES = load_all()
BY_ID = {c["id"]: c for c in CLAIMS}


@pytest.fixture
def claim():
    return copy.deepcopy(BY_ID["sleep-light"])


def problems(claim):
    return " | ".join(validate_claim(claim, SOURCES, f"{claim.get('id')}.yaml"))


def test_ten_claims_are_valid():
    assert len(CLAIMS) == 10


@pytest.mark.parametrize("claim_id", BY_ID)
def test_scores_follow_the_published_rule(claim_id):
    scores = BY_ID[claim_id]["scores"]
    assert {q: {"score": scores[q]["score"], "state": scores[q]["state"]} for q in QUESTIONS} == published_ratings()[claim_id]


@pytest.mark.parametrize("claim_id", BY_ID)
def test_claim_wording_is_the_one_fixed_before_rating(claim_id):
    assert BY_ID[claim_id]["claim"] in (ROOT / "docs" / "method.md").read_text(encoding="utf-8")


def test_generated_documents_are_up_to_date():
    assert (ROOT / "docs" / "research.md").read_text(encoding="utf-8") == build_research_doc.build()
    assert (ROOT / "docs" / "rating_report.md").read_text(encoding="utf-8") == build_rating_report.build()


@pytest.mark.parametrize("field", ["claim", "bottom_line", "observed", "evidence_against", "alternatives", "scores"])
def test_missing_field_is_caught(claim, field):
    del claim[field]
    assert field in problems(claim)


@pytest.mark.parametrize("bad", [-1, 4, 2.5, "2", None, True])
def test_bad_score_is_caught(claim, bad):
    claim["scores"]["cause"]["score"] = bad
    assert "whole number from 0 to 3" in problems(claim)


def test_missing_reason_is_caught(claim):
    claim["scores"]["cause"]["reason"] = " "
    assert "needs a reason" in problems(claim)


def test_total_score_is_refused(claim):
    claim["scores"]["total"] = {"score": 2}
    assert "no total score" in problems(claim)


def test_opposing_source_is_required(claim):
    supporting = next(i for i in cited_ids(claim) if not SOURCES[i].get("critique"))
    claim["evidence_against"] = [{"text": "Not really a challenge.", "sources": [supporting]}]
    assert "critique" in problems(claim)


def test_unknown_source_is_caught(claim):
    claim["observed"][0]["sources"] = ["nobody1999"]
    assert "unknown source 'nobody1999'" in problems(claim)


@pytest.mark.parametrize(
    "change",
    [
        {"doi": "https://doi.org/10.1000/x"},
        {"doi": "10.1/x"},
        {"doi": "10.1000/has space"},
        {"doi": None, "url": "http://example.org"},
        {"doi": None, "url": "javascript:alert(1)"},
        {"doi": None, "url": None},
        {"url": "https://example.org"},
    ],
)
def test_bad_link_is_caught(change):
    source = {**SOURCES["yetish2015"], **change}
    assert validate_source(source)


def test_broken_file_stops_loading(tmp_path):
    (tmp_path / "empty.yaml").write_text("", encoding="utf-8")
    with pytest.raises(DataError, match="empty.yaml"):
        load_all(claims_dir=tmp_path)
