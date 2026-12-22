"""Build the fixed corpus the pilot uses to label a statement as already known.

    python3 -I build_corpus.py                       # from the rows kept in bibliography_rows.json
    python3 -I build_corpus.py <a bibliography page>  # reads the page again and rewrites those rows

Inputs, all on disk: `refs.json` and `abstracts_index.json` (Crossref and OpenAlex,
queried on the date they carry) and the repository's bibliography (DOIs confirmed
at Crossref on 2026-09-05, as that page states). The quartile of a journal is
its best quartile in the SCImago Journal Rank of 2024, read on scimagojr.com on
2026-12-22. It is the journal's quartile today, not in the year of the paper.

Rule: a reference enters the corpus only if its journal's best quartile is Q1.
A journal that is Q1 in one subject category and Q2 in another enters and
carries the mark "mixed". A journal with no quartile read stays out.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent

#: journal -> (best quartile 2024, note). Read on scimagojr.com, 2026-12-22.
SJR_2024: dict[str, tuple[str, str]] = {
    "american economic review": ("Q1", ""),
    "quarterly journal of economics": ("Q1", ""),
    "econometrica": ("Q1", ""),
    "journal of urban economics": ("Q1", ""),
    "journal of public economics": ("Q1", ""),
    "journal of economic literature": ("Q1", ""),
    "american economic journal: microeconomics": ("Q1", ""),
    "regional science and urban economics": ("Q1", ""),
    "management science": ("Q1", ""),
    "academy of management journal": ("Q1", ""),
    "nature": ("Q1", ""),
    "nature human behaviour": ("Q1", ""),
    "transportation research part a": ("Q1", ""),
    "transportation research part b": ("Q1", ""),
    "transportation research part e": ("Q1", ""),
    "transportation science": ("Q1", ""),
    "transport policy": ("Q1", ""),
    "rand journal of economics": (
        "Q1",
        "best quartile Q1; the 2024 label by category was not read",
    ),
    "international journal of industrial organization": (
        "Q1",
        "mixed: Q1 in Economics, Econometrics and Finance (misc.), Q2 in Economics and Econometrics",
    ),
    "review of industrial organization": ("Q1", "mixed: Q1 in 2024, best quartile Q2 in 2025"),
    "economics of transportation": ("Q1", "mixed: Q1 in Economics (misc.), Q2 in Transportation"),
    "journal of air transport management": (
        "Q1",
        "mixed: Q1 in Strategy and Management, Q2 in Transportation",
    ),
    "canadian journal of economics": ("Q2", ""),
    "journal of transport economics and policy": ("Q3", ""),
}


def journal_key(name: str) -> str:
    key = name.lower().strip()
    key = re.sub(r"^the\s+", "", key)
    key = re.sub(
        r"\s*:\s*(policy and practice|methodological|logistics and transportation review)$", "", key
    )
    key = key.replace("/revue canadienne d'économique", "").replace("&", "and")
    return key.strip()


def from_bibliography(path: Path) -> list[dict[str, object]]:
    rows = []
    pattern = re.compile(
        r"^(?P<authors>.+?) \((?P<year>\d{4})\)\. (?P<title>.+?)\. \*(?P<journal>[^*]+)\*.*?DOI `(?P<doi>[^`]+)`"
    )
    for line in path.read_text().splitlines():
        m = pattern.match(line)
        if m:
            rows.append(
                {**m.groupdict(), "year": int(m["year"]), "source": "repository bibliography"}
            )
    return rows


def from_refs() -> list[dict[str, object]]:
    refs = json.loads((HERE / "refs.json").read_text())
    extra = json.loads((HERE / "abstracts_index.json").read_text())
    rows = []
    for item in refs["items"]:
        m = item.get("match")
        if not m or not m.get("doi") or item["ref"] == "brueckner2005":
            continue  # the Crossref match of brueckner2005 is a digest note, not the article
        rows.append(
            {
                "authors": m["first_author"] + (" et al." if (m.get("n_authors") or 1) > 1 else ""),
                "year": m["year"],
                "title": m["title"],
                "journal": m["container"],
                "doi": m["doi"],
                "source": f"verified {refs['queried_on']} ({item['strand']})",
            }
        )
    for hits in extra["targeted"].values():
        for h in hits:
            rows.append(
                {
                    "authors": h["authors"][0] + (" et al." if len(h["authors"]) > 1 else ""),
                    "year": h["year"],
                    "title": h["title"],
                    "journal": h["container"],
                    "doi": h["doi"],
                    "source": f"verified {extra['queried_on']} (targeted query)",
                }
            )
    return rows


def main() -> None:
    kept = HERE / "bibliography_rows.json"
    if len(sys.argv) > 1:  # the bibliography moves on; the rows read on the day are kept
        kept.write_text(
            json.dumps(from_bibliography(Path(sys.argv[1])), indent=1, ensure_ascii=False) + "\n"
        )
    rows = json.loads(kept.read_text()) + from_refs()
    seen, corpus, left_out = set(), [], []
    for r in rows:
        doi = str(r["doi"]).lower()
        if doi in seen:
            continue
        seen.add(doi)
        quartile, note = SJR_2024.get(journal_key(str(r["journal"])), ("not read", ""))
        r.update({"quartile_2024": quartile, "note": note})
        (corpus if quartile == "Q1" else left_out).append(r)
    corpus.sort(key=lambda r: (r["year"], str(r["authors"])))
    left_out.sort(key=lambda r: (str(r["quartile_2024"]), r["year"]))
    (HERE / "corpus.json").write_text(
        json.dumps({"corpus": corpus, "left_out": left_out}, indent=1, ensure_ascii=False) + "\n"
    )
    lines = [
        "# Corpus for the novelty label",
        "",
        "Built by `build_corpus.py`; do not edit by hand. Quartile: best quartile in SJR 2024,",
        "read on scimagojr.com on 2026-12-22. It is the journal's quartile today, not in the year of the paper.",
        "",
        f"## In the corpus: {len(corpus)} references in journals whose best quartile is Q1",
        "",
        "| Reference | Journal | DOI | Note |",
        "|---|---|---|---|",
    ]
    for r in corpus:
        lines.append(
            f"| {r['authors']} ({r['year']}). {r['title']} | {r['journal']} | `{r['doi']}` | {r['note']} |"
        )
    lines += [
        "",
        f"## Left out: {len(left_out)} references",
        "",
        "| Reference | Journal | Quartile 2024 |",
        "|---|---|---|",
    ]
    for r in left_out:
        lines.append(
            f"| {r['authors']} ({r['year']}). {r['title']} | {r['journal']} | {r['quartile_2024']} |"
        )
    (HERE / "corpus.md").write_text("\n".join(lines) + "\n")
    mixed = sum(1 for r in corpus if str(r["note"]).startswith("mixed"))
    print(f"corpus: {len(corpus)} (of which mixed: {mixed}); left out: {len(left_out)}")
    for r in left_out:
        print(
            f"  left out | {r['quartile_2024']:8s} | {r['journal']} | {r['authors']} ({r['year']})"
        )


if __name__ == "__main__":
    main()
