"""Compare every source with public records (Crossref, YouTube, web pages). Needs the internet.

Run: python scripts/check_citations.py
Writes docs/citation_check.md and exits with an error if something does not match and is not explained.
"""
import difflib
import html
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from mismatch_map.data import ROOT, SOURCES_FILE, read_yaml, source_link  # noqa: E402

# Differences that a person has looked at. Each needs a reason, which is printed in the report.
EXPLAINED = {
    "croft2012": "PubMed lists the third author as Kumar S, and so does the Crossref record of the 2011 protocol. "
    "Only the Crossref record of this version says Garg. We follow PubMed.",
}


def fetch(url):
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (citation check script)"})
    for attempt in range(4):
        try:
            return urllib.request.urlopen(request, timeout=20).read().decode("utf-8", "replace")
        except (urllib.error.URLError, TimeoutError) as error:
            busy = not isinstance(error, urllib.error.HTTPError) or error.code in (429, 500, 502, 503)
            if attempt == 3 or not busy:
                raise
            time.sleep(2 * (attempt + 1))


def plain(text):
    text = html.unescape(re.sub(r"<[^>]+>", "", text))
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def same_title(ours, theirs):
    a, b = plain(ours), plain(theirs)
    return a == b or (len(b) > 20 and a.startswith(b)) or difflib.SequenceMatcher(None, a, b).ratio() > 0.95


def crossref_records(dois):
    """Ask for 20 DOIs per request, which is faster and kinder to the server than one by one."""
    groups = [dois[i : i + 20] for i in range(0, len(dois), 20)]
    fields = "DOI,title,author,published-print,published-online,issued,posted"

    def ask(group):
        query = {"filter": ",".join(f"doi:{d}" for d in group), "rows": len(group), "select": fields}
        return json.loads(fetch("https://api.crossref.org/works?" + urllib.parse.urlencode(query)))["message"]["items"]

    with ThreadPoolExecutor(2) as pool:
        return {r["DOI"].lower(): r for items in pool.map(ask, groups) for r in items}


def check_doi(source, records):
    record = records.get(source["doi"].lower())
    if not record:  # some DOIs, such as Zenodo's, are registered with DataCite instead
        found = json.loads(fetch("https://api.datacite.org/dois/" + source["doi"]))["data"]["attributes"]
        record = {
            "title": [found["titles"][0]["title"]],
            "author": [{"family": a.get("familyName") or a["name"]} for a in found["creators"]],
            "issued": {"date-parts": [[found["publicationYear"]]]},
        }
    problems = []
    title = (record.get("title") or [""])[0]
    if not same_title(source["title"], title):
        problems.append(f"title: ours '{source['title']}', record '{title}'")
    names = [plain(a.get("family") or a.get("name", "")) for a in record.get("author", [])]
    ours = [plain(n) for n in source["authors"]]
    if ours != names[: len(ours)]:
        problems.append(f"authors: ours {ours}, record {names[:6]}")
    if bool(source.get("et_al")) != (len(names) > len(ours)):
        problems.append(f"author count: we list {len(ours)}, record has {len(names)}, et_al is {bool(source.get('et_al'))}")
    years = {
        record[k]["date-parts"][0][0]
        for k in ("published-print", "published-online", "issued", "posted")
        if record.get(k, {}).get("date-parts", [[None]])[0][0]
    }
    if source["year"] not in years:
        problems.append(f"year: ours {source['year']}, record {sorted(years)}")
    return problems


def check_web(source):
    url = source["url"]
    if "youtube.com" in url:
        info = json.loads(fetch("https://www.youtube.com/oembed?format=json&url=" + urllib.parse.quote(url, safe="")))
        title = info["title"]
    else:
        title = html.unescape(re.search(r"<title[^>]*>(.*?)</title>", fetch(url), re.S | re.I).group(1)).strip()
    return [] if same_title(source["title"], title) else [f"title: ours '{source['title']}', page '{title}'"]


def check(source, records):
    try:
        return source["id"], check_doi(source, records) if source.get("doi") else check_web(source)
    except Exception as error:  # a failed lookup is reported, never hidden
        return source["id"], [f"could not check: {error!r}"]


def main():
    sources = read_yaml(SOURCES_FILE)
    records = crossref_records([s["doi"] for s in sources if s.get("doi")])
    with ThreadPoolExecutor(4) as pool:
        results = dict(pool.map(lambda source: check(source, records), sources))
    unexplained = {i: p for i, p in results.items() if p and i not in EXPLAINED}
    clean = sum(not p for p in results.values())
    lines = [
        "# Citation check",
        "",
        f"Made by `python scripts/check_citations.py` on {date.today().isoformat()}.",
        "",
        "Papers and preprints were compared with Crossref or DataCite: title, authors, year and DOI. Lectures were compared with",
        "the title YouTube gives, and web pages with their own page title. This shows that a source exists and is cited",
        "correctly. It does not show that our summary of it is right.",
        "",
        f"- Sources checked: {len(sources)}",
        f"- Matched: {clean}",
        f"- Differences explained below: {len(sources) - clean - len(unexplained)}",
        f"- Problems left: {len(unexplained)}",
        "",
        "| Source | Link | Result |",
        "|---|---|---|",
    ]
    for source in sources:
        problems = results[source["id"]]
        text = "match" if not problems else "; ".join(problems).replace("|", "/")
        if problems and source["id"] in EXPLAINED:
            text += f". **Explained:** {EXPLAINED[source['id']]}"
        lines.append(f"| {source['id']} | {source_link(source)} | {text} |")
    (ROOT / "docs" / "citation_check.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{clean} of {len(sources)} match")
    for name, problems in results.items():
        for problem in problems:
            print(f"- {name}: {problem}{' (explained)' if name in EXPLAINED else ''}")
    return 1 if unexplained else 0


if __name__ == "__main__":
    sys.exit(main())
