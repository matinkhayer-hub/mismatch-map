"""Small HTML builders used by the Streamlit pages. All text from data files is escaped."""
from html import escape
from urllib.parse import quote

from mismatch_map.data import ACCESS_LABELS, QUESTIONS, ROOT, STATES, source_label, source_link

HERE = ROOT / "mismatch_map"
CONTOURS = "data:image/svg+xml," + quote((HERE / "contours.svg").read_text(encoding="utf-8").strip(), safe=" /:=,")
CSS = f"<style>{(HERE / 'style.css').read_text(encoding='utf-8').replace('CONTOURS', CONTOURS)}</style>"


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


def section(title, entries, sources):
    return f"<section><h3>{escape(title)}</h3>{items(entries, sources)}</section>"


def chain(scores, guesses=None):
    """The four steps side by side, so the weak link is easy to see. The numbers are always written out."""
    steps = []
    for key, question in QUESTIONS.items():
        entry = scores[key]
        boxes = "".join(f'<i{" class=on" if n < entry["score"] else ""}></i>' for n in range(3))
        guess = f"<span>you: {guesses[key]}</span>" if guesses else ""
        steps.append(
            f'<li><div class="mm-stack" aria-hidden="true">{boxes}</div><b>{escape(question["short"])}</b>'
            f'<span>{entry["score"]} of 3, {entry["state"]}</span>{guess}</li>'
        )
    return f'<ol class="mm-chain">{"".join(steps)}</ol>'


def score_row(question, entry, sources):
    return (
        f'<div class="mm-score"><div>{pips(entry["score"])}<span class="mm-state">{entry["state"]}: '
        f'{escape(STATES[entry["state"]])}</span></div><div><b>{escape(QUESTIONS[question]["full"])}</b>'
        f'<p>{escape(entry["reason"])}{citations(entry.get("sources", []), sources)}</p></div></div>'
    )


def steps():
    parts = "".join(f"<li><b>{escape(q['short'])}</b>{escape(q['full'])}</li>" for q in QUESTIONS.values())
    return f'<ol class="mm-steps">{parts}</ol>'


def cards(claims):
    parts = "".join(
        f'<a href="./claim?id={escape(c["id"], quote=True)}" target="_self"><span>{escape(c["topic"])}</span>'
        f'<strong>{escape(c["question"])}</strong></a>'
        for c in claims
    )
    return f'<div class="mm-cards">{parts}</div>'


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
