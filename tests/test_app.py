"""Every page opens without an error and shows what it promises."""
import pytest
from streamlit.testing.v1 import AppTest

from mismatch_map.data import QUESTIONS, ROOT, cited_ids, load_all, source_link

CLAIMS, SOURCES = load_all()
CLAIM_IDS = [c["id"] for c in CLAIMS]


def everything(app):
    """All text on the page, for simple 'is it there' checks."""
    assert not app.exception, app.exception
    parts = [*app.markdown, *app.title, *app.header, *app.subheader, *app.caption, *app.info, *app.success]
    return "\n".join(str(p.value) for p in parts)


def page(name):
    # A small script per page, because AppTest cannot click the navigation bar.
    return AppTest.from_string(f"from mismatch_map import pages\npages.{name}()", default_timeout=20)


def test_start_page_lists_all_topics_without_giving_away_scores():
    text = everything(AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run())
    for claim in CLAIMS:
        assert claim["question"] in text and f"?claim={claim['id']}" in text
    assert "No expert has reviewed them yet" in text
    assert "of 3" not in text


@pytest.mark.parametrize("claim", CLAIMS, ids=CLAIM_IDS)
def test_claim_page_is_complete(claim):
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20)
    app.query_params["claim"] = claim["id"]
    text = everything(app.run())
    assert app.title[0].value == claim["question"]
    for heading in ["For the claim", "Against the claim", "Competing explanations", "Sources"]:
        assert heading in text
    for question in QUESTIONS.values():
        assert question["full"] in text
    for source_id in cited_ids(claim):
        assert source_link(SOURCES[source_id]).replace("&", "&amp;") in text
    assert "No expert has reviewed them yet" in text and "qualified professional" in text


def test_unknown_claim_falls_back_to_the_topic_list():
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20)
    app.query_params["claim"] = "<script>"
    assert app.run().title[0].value == "Is it really in our evolution?"


def test_guess_needs_all_answers_then_shows_ratings():
    app = page("guess_first").run()
    assert "of 3" not in everything(app)
    app.button[0].click().run()
    assert "all four questions" in app.warning[0].value

    for radio in app.radio:
        radio.set_value(3)
    text = everything(app.button[0].click().run())
    same = sum(CLAIMS[0]["scores"][q]["score"] == 3 for q in QUESTIONS)
    assert f"agree on {same} of 4" in text and "Your guess: 3" in text

    app.button[0].click().run()
    assert len(app.radio) == 4


def test_compare_shows_and_sorts_all_claims():
    app = page("compare").run()
    text = everything(app)
    assert all(c["topic"] in text for c in CLAIMS)
    app.selectbox[0].set_value("Cause").run()
    table = next(m.value for m in app.markdown if "mm-table" in m.value)
    order = sorted(CLAIMS, key=lambda c: table.index(f"?claim={c['id']}"))
    scores = [c["scores"]["cause"]["score"] for c in order]
    assert scores == sorted(scores, reverse=True)


def test_method_page_opens():
    assert "It never means that something is good" in everything(page("about").run())
