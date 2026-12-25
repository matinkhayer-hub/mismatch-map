"""The Streamlit pages. app.py puts them together."""
import streamlit as st

from mismatch_map import render
from mismatch_map.data import CLAIMS_DIR, QUESTIONS, SCALE, SOURCES_FILE, STATES, cited_ids, load_all, source_label


@st.cache_data
def load_cached(changed_at):
    return load_all()


def get_data():
    # The change times are part of the cache key, so an edited claim file shows up after a page reload.
    return load_cached(tuple((str(f), f.stat().st_mtime) for f in [SOURCES_FILE, *sorted(CLAIMS_DIR.glob("*.yaml"))]))


def html(text):
    st.markdown(text, unsafe_allow_html=True)


def notice():
    html(
        '<div class="mm-notice" role="note"><b>These ratings are AI-assisted judgments. No expert has reviewed them yet.</b> '
        "Found a mistake? CONTRIBUTING.md explains how to challenge it.</div>"
    )


def not_advice():
    st.caption(
        '"Evolved" or "natural" does not mean healthy, good or unavoidable. This is not medical, diet or treatment '
        "advice. For personal health questions, please talk to a qualified professional."
    )


def explore():
    claims, _ = get_data()
    st.title("Is it really in our evolution?")
    html(
        '<p class="mm-lead">Popular books and videos often say that modern problems come from living in a world we did '
        "not evolve for. This idea is called evolutionary mismatch. Some of these claims have good evidence and some are "
        "mostly good stories. Pick a part of modern life to see which is which.</p>"
    )
    notice()
    st.header("Pick a part of modern life")
    html(render.cards(claims))
    st.header("What a good mismatch claim needs")
    st.write("An evolutionary story like this has four steps. One weak step weakens the whole story, so we rate each step alone.")
    html(render.steps())
    not_advice()


def claim_page(claim, sources):
    html('<a href="./" target="_self">All topics</a>')
    st.title(claim["question"])
    html(
        '<div class="mm-open">'
        f'<div class="mm-said"><b>What people often say</b><p>{render.escape(claim["popular_version"])}</p></div>'
        f'<div><b>The claim we rated</b><p>{render.escape(claim["claim"])}</p></div>'
        f'<div class="mm-short"><b>In short</b><p>{render.escape(claim["bottom_line"])}</p></div></div>'
    )
    notice()

    st.header("How strong is each step?")
    html(render.chain(claim["scores"]))
    st.caption("There is no total score, because a strong answer to one question can hide a weak answer to another.")
    html("".join(render.score_row(q, claim["scores"][q], sources) for q in QUESTIONS))

    st.header("Evidence")
    html(
        '<div class="mm-sides">'
        + render.section("For the claim", claim["evidence_for"], sources)
        + render.section("Against the claim", claim["evidence_against"], sources)
        + "</div>"
    )

    st.header("Competing explanations")
    html(render.items(claim["alternatives"], sources))

    st.header("Observed, inferred, or hypothesis?")
    html(
        '<div class="mm-kinds">'
        + render.section("What was observed", claim["observed"], sources)
        + render.section("What is inferred from it", claim["inferred"], sources)
        + render.section("What is still a hypothesis", claim["hypothesis"], sources)
        + "</div>"
    )

    st.header("What would count against this claim")
    st.markdown("\n".join(f"- {line}" for line in claim["would_count_against"]))

    st.header("What these studies can say about the past")
    st.write(claim["past_note"])

    st.header("Sources")
    for source_id in cited_ids(claim):
        source = sources[source_id]
        with st.expander(f"{source_label(source)}: {source['title']}"):
            html(render.source_details(source))
    not_advice()


def one_claim():
    claims, sources = get_data()
    chosen = next((c for c in claims if c["id"] == st.query_params.get("id")), None)
    if chosen:
        claim_page(chosen, sources)
    else:
        explore()


def guess_first():
    claims, sources = get_data()
    st.title("Guess first")
    st.write("Read a claim, guess how strong the evidence is on each question, then compare with our ratings.")
    by_topic = {c["topic"]: c for c in claims}
    claim = by_topic[st.selectbox("Topic", list(by_topic))]
    html(
        '<div class="mm-open">'
        f'<div class="mm-said"><b>What people often say</b><p>{render.escape(claim["popular_version"])}</p></div>'
        f'<div><b>The claim to rate</b><p>{render.escape(claim["claim"])}</p></div></div>'
    )

    done_key = f"guess-{claim['id']}"
    if done_key not in st.session_state:
        with st.form(f"form-{claim['id']}"):
            answers = {
                q: st.radio(
                    QUESTIONS[q]["full"],
                    range(4),
                    index=None,
                    format_func=lambda score, q=q: f"{score}: {SCALE[q][score]}",
                    key=f"radio-{claim['id']}-{q}",
                )
                for q in QUESTIONS
            }
            if st.form_submit_button("Show the ratings"):
                if None in answers.values():
                    st.warning("Please answer all four questions first.")
                else:
                    st.session_state[done_key] = answers
                    st.rerun()
        return

    guesses = st.session_state[done_key]
    same = sum(guesses[q] == claim["scores"][q]["score"] for q in QUESTIONS)
    st.header(f"You and the ratings agree on {same} of 4 questions")
    html(render.chain(claim["scores"], guesses))
    st.write(claim["bottom_line"])
    notice()
    html("".join(render.score_row(q, claim["scores"][q], sources) for q in QUESTIONS))
    st.caption("A different guess is not automatically wrong. Check the reasons and the sources.")

    def reset():
        del st.session_state[done_key]

    st.button("Guess again", on_click=reset)
    html(render.claim_link(claim, "See the full evidence for this claim"))
    not_advice()


def compare():
    claims, _ = get_data()
    st.title("Compare all claims")
    st.write("Each row is one claim. Look across a row for its weak link, or down a column to compare claims.")
    notice()
    order = st.selectbox("Sort by", ["Topic order"] + [q["short"] for q in QUESTIONS.values()])
    for key, question in QUESTIONS.items():
        if order == question["short"]:
            claims = sorted(claims, key=lambda c: -c["scores"][key]["score"])
    html(render.comparison_table(claims))
    st.caption("Scores run from 0 to 3. They are not added up, because a total would hide a weak link.")
    with st.expander("What the columns and labels mean"):
        for question in QUESTIONS.values():
            st.markdown(f"**{question['short']}**: {question['full']}")
        for state, meaning in STATES.items():
            st.markdown(f"**{state}**: {meaning}")
    not_advice()


def about():
    _, sources = get_data()
    abstract_only = sum(s["access"] == "abstract" for s in sources.values())
    st.title("How the ratings work")
    notice()
    st.markdown(
        "Each claim gets four separate scores from 0 to 3. A higher score means better evidence for that step. "
        "It never means that something is good, natural or healthy."
    )
    for key, question in QUESTIONS.items():
        st.subheader(question["full"])
        st.markdown("\n".join(f"- **{score}**: {text}" for score, text in enumerate(SCALE[key])))
    st.subheader("Labels")
    st.markdown("\n".join(f"- **{state}**: {meaning}" for state, meaning in STATES.items()))
    st.subheader("Limits you should know")
    st.markdown(
        "- An AI system chose the sources, wrote the summaries and gave the ratings. It rated every claim twice, but "
        "the second time was not blind, so agreement between the two does not prove the ratings are right.\n"
        f"- {abstract_only} of the {len(sources)} sources were read only as abstracts. Each source shows what was read.\n"
        "- Sources came from targeted searches, not a systematic review. Important studies may be missing.\n"
        "- Present-day hunter-gatherers and farmers are modern people, not copies of ancient humans."
    )
    st.write("The full method is in docs/method.md, and the comparison of both rating passes is in docs/rating_report.md.")
    not_advice()
