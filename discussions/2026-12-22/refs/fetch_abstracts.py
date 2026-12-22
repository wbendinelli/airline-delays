"""Read title, venue and abstract of a DOI from OpenAlex, and the Crossref record for two targeted lookups.

python3 fetch_abstracts.py        # writes abstracts.json beside this file
"""

from __future__ import annotations

import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

UA = "reference-check/1.0 (metadata lookup)"


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def abstract(doi: str) -> dict:
    w = get("https://api.openalex.org/works/doi:" + urllib.parse.quote(doi, safe="/"))
    inv = w.get("abstract_inverted_index") or {}
    pos = sorted((p, word) for word, ps in inv.items() for p in ps)
    src = (w.get("primary_location") or {}).get("source") or {}
    return {
        "doi": doi,
        "title": w.get("title"),
        "year": w.get("publication_year"),
        "venue": src.get("display_name"),
        "type": w.get("type"),
        "cited_by": w.get("cited_by_count"),
        "abstract": " ".join(word for _, word in pos),
    }


def crossref(bibliographic: str, container: str | None = None) -> list[dict]:
    q = {
        "query.bibliographic": bibliographic,
        "rows": 5,
        "filter": "type:journal-article",
        "select": "DOI,title,author,issued,container-title,volume,issue,page",
    }
    if container:
        q["query.container-title"] = container
    items = get("https://api.crossref.org/works?" + urllib.parse.urlencode(q))["message"]["items"]
    return [
        {
            "doi": i.get("DOI"),
            "title": (i.get("title") or [""])[0],
            "authors": [a.get("family", "") for a in (i.get("author") or [])][:6],
            "year": (i.get("issued", {}).get("date-parts") or [[None]])[0][0],
            "container": (i.get("container-title") or [""])[0],
            "volume": i.get("volume"),
            "issue": i.get("issue"),
            "page": i.get("page"),
        }
        for i in items
    ]


DOIS = sys.argv[1:] or [
    "10.1038/s41586-026-10644-y",  # Gottweis et al., Nature
    "10.1016/j.jpubeco.2013.06.007",
    "10.1016/j.jue.2013.08.002",
    "10.1287/trsc.1120.0412",
    "10.1016/j.tre.2021.102333",
    "10.1007/s11151-018-9632-1",
    "10.5465/amj.2009.37308251",
    "10.1111/1756-2171.12070",
    "10.1016/0191-2615(90)90030-3",
    "10.1016/j.regsciurbeco.2015.11.002",
    "10.1016/j.trb.2009.10.004",
    "10.1093/qje/qjad055",
    "10.1038/s41586-023-06747-5",
    "10.1038/s41586-023-06924-6",
]

if __name__ == "__main__":
    out = {"queried_on": time.strftime("%Y-%m-%d"), "targeted": {}, "works": []}
    out["targeted"]["brueckner_network"] = crossref(
        "Brueckner Internalization of airport congestion: A network analysis",
        "International Journal of Industrial Organization",
    )
    for d in DOIS:
        try:
            out["works"].append(abstract(d))
        except Exception as e:
            out["works"].append({"doi": d, "error": repr(e)})
        time.sleep(0.2)
    Path(__file__).with_name("abstracts.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False) + "\n"
    )
    for t in out["targeted"]["brueckner_network"][:3]:
        print("CROSSREF:", t)
    for w in out["works"]:
        if "error" in w:
            print("\n##", w["doi"], "ERROR", w["error"])
            continue
        print(
            f"\n## {w['doi']} | {w['year']} | {w['venue']} | cited {w['cited_by']}\n{w['title']}\n{(w['abstract'] or '(no abstract in OpenAlex)')[:1100]}"
        )
