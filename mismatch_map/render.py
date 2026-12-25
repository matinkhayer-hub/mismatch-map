"""Small HTML builders used by the Streamlit pages. All text from data files is escaped."""
from html import escape

from mismatch_map.data import ACCESS_LABELS, QUESTIONS, STATES, source_label, source_link

CSS = """
<style>
.mm-pips {display:inline-flex; gap:3px; vertical-align:middle; margin-right:.5rem}
.mm-pip {width:18px; height:10px; border-radius:2px; border:1px solid #257de0; box-sizing:border-box}
.mm-pip.on {background:#257de0}
.mm-value {white-space:nowrap}
.mm-state {font-size:.85rem; opacity:.8}
.mm-score {padding:.75rem 0; border-top:1px solid rgba(128,128,128,.3)}
.mm-score b {font-weight:600}
.mm-score p {margin:.35rem 0 0}
.mm-item {margin:0 0 .85rem}
.mm-cite {font-size:.85rem; white-space:nowrap}
.mm-quote {border-left:3px solid rgba(128,128,128,.5); padding:.1rem 0 .1rem .9rem; margin:.2rem 0 1rem}
.mm-scroll {overflow-x:auto}
.mm-table {border-collapse:collapse; width:100%; min-width:700px}
.mm-table th, .mm-table td {text-align:left; padding:.6rem .5rem; vertical-align:top;
  border-bottom:1px solid rgba(128,128,128,.3)}
.mm-table thead th {font-weight:600; border-bottom-width:2px}
.mm-table tbody th {font-weight:500; min-width:120px}
.mm-table .mm-state {display:block; margin-top:.2rem}
</style>
"""


def pips(score):
    """Three boxes, filled up to the score, followed by the number so meaning never depends on colour."""
    boxes = "".join(f'<span class="mm-pip{" on" if i < score else ""}"></span>' for i in range(3))
    return (
        f'<span class="mm-value"><span class="mm-pips" aria-hidden="true">{boxes}</span><b>{score}</b> of 3</span>'
    )


def citations(ids, sources):
    links = [
        f'<a class="mm-cite" href="{escape(source_link(sources[i]), quote=True)}" target="_blank" rel="noopener">'
        f"{escape(source_label(sources[i]))}</a>"
        for i in ids
    ]
    return f" ({'; '.join(links)})" if links else ""


def item(entry, sources):
    name = f"<b>{escape(entry['name'])}.</b> " if entry.get("name") else ""
    return f'<div class="mm-item">{name}{escape(entry["text"])}{citations(entry.get("sources", []), sources)}</div>'


def items(entries, sources):
    return "".join(item(e, sources) for e in entries)


def score_row(question, entry, sources, guess=None):
    guessed = f'<br><span class="mm-state">Your guess: {guess} of 3</span>' if guess is not None else ""
    return (
        f'<div class="mm-score"><b>{escape(QUESTIONS[question]["full"])}</b><br>'
        f'{pips(entry["score"])} <span class="mm-state">{entry["state"]}: {escape(STATES[entry["state"]])}</span>{guessed}'
        f'<p>{escape(entry["reason"])}{citations(entry.get("sources", []), sources)}</p></div>'
    )


def claim_link(claim, text):
    # A normal link, not a button: it opens the page at the top and can be shared or bookmarked.
    return f'<a href="./claim?id={escape(claim["id"], quote=True)}" target="_self">{escape(text)}</a>'


def comparison_table(claims):
    head = "".join(f'<th scope="col">{escape(q["short"])}</th>' for q in QUESTIONS.values())
    rows = []
    for claim in claims:
        cells = "".join(
            f'<td title="{escape(claim["scores"][q]["reason"], quote=True)}">{pips(claim["scores"][q]["score"])}'
            f'<span class="mm-state">{claim["scores"][q]["state"]}</span></td>'
            for q in QUESTIONS
        )
        rows.append(f'<tr><th scope="row">{claim_link(claim, claim["topic"])}</th>{cells}</tr>')
    return (
        '<div class="mm-scroll"><table class="mm-table"><thead><tr><th scope="col">Topic</th>'
        f"{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>"
    )


def source_details(source):
    names = ", ".join(source["authors"]) + (" et al." if source.get("et_al") else "")
    url = source_link(source)
    rows = [
        ("Main finding", source["finding"]),
        ("Sample", source["sample"]),
        ("Limits", source["limits"]),
        ("What it can say about the past", source["past"]),
        ("What we read", ACCESS_LABELS[source["access"]]),
    ]
    body = "".join(f'<div class="mm-item"><b>{k}.</b> {escape(v)}</div>' for k, v in rows)
    return (
        f'<div class="mm-item">{escape(names)} ({source["year"]}). <i>{escape(source["title"])}</i>. '
        f'{escape(source["venue"])}. <a href="{escape(url, quote=True)}" target="_blank" rel="noopener">{escape(url)}</a>'
        f"</div>{body}"
    )
