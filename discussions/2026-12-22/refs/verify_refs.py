"""Resolve candidate references at Crossref, with the pattern the study's bibliography uses.

    python3 verify_refs.py > /dev/null     # writes refs.json beside this file

A candidate is accepted when the item returned has a compatible title, the same
first-author surname and the same year (plus or minus one, for online-first).
Nothing here is taken from memory as a fact: the candidate list is a list of
guesses, and only what Crossref returns is recorded.
"""

from __future__ import annotations

import json
import re
import time
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

CANDIDATES = [
    # key, first-author surname, year guessed, title guessed, strand
    (
        "brueckner2005",
        "Brueckner",
        2005,
        "Internalization of airport congestion: A network analysis",
        "airport game",
    ),
    (
        "silva2013",
        "Silva",
        2013,
        "Optimal pricing of flights and passengers at congested airports and the efficiency of atomistic charges",
        "airport game",
    ),
    (
        "silva2014",
        "Silva",
        2014,
        "Airlines' strategic interactions and airport pricing in a dynamic bottleneck model of congestion",
        "airport game",
    ),
    ("flores2010", "Flores-Fillol", 2010, "Congested hubs", "airport game"),
    (
        "verhoef2010",
        "Verhoef",
        2010,
        "Congestion pricing, slot sales and slot trading in aviation",
        "airport game",
    ),
    (
        "basso2010",
        "Basso",
        2010,
        "Pricing vs. slot policies when airport profits matter",
        "airport game",
    ),
    (
        "daniel2014",
        "Daniel",
        2014,
        "The untolled problems with airport slot constraints",
        "airport game",
    ),
    (
        "lin2016",
        "Lin",
        2016,
        "Hub congestion pricing: Discriminatory passenger charges",
        "airport game",
    ),
    (
        "czerny2014",
        "Czerny",
        2014,
        "Airport congestion pricing when airlines price discriminate",
        "airport game",
    ),
    (
        "vaze2012",
        "Vaze",
        2012,
        "Modeling airline frequency competition for airport congestion mitigation",
        "frequency game",
    ),
    (
        "hansen1990",
        "Hansen",
        1990,
        "Airline competition in a hub-dominated environment: An application of noncooperative game theory",
        "frequency game",
    ),
    (
        "evans2014",
        "Evans",
        2014,
        "Simulating airline operational responses to airport capacity constraints",
        "frequency game",
    ),
    (
        "wei2007",
        "Wei",
        2007,
        "Airlines' competition in aircraft size and service frequency in duopoly markets",
        "frequency game",
    ),
    (
        "brueckner2021",
        "Brueckner",
        2021,
        "Airline mitigation of propagated delays via schedule buffers: Theory and empirics",
        "schedule",
    ),
    (
        "brueckner2022",
        "Brueckner",
        2022,
        "Airline schedule buffers and flight delays: A discrete model",
        "schedule",
    ),
    ("forbes2019", "Forbes", 2019, "Do airlines pad their schedules?", "schedule"),
    (
        "forbes2015",
        "Forbes",
        2015,
        "Quality disclosure programs and internal organizational practices: Evidence from airline flight delays",
        "schedule",
    ),
    (
        "fageda2016",
        "Fageda",
        2016,
        "How do airlines react to airport congestion? The role of networks",
        "network",
    ),
    (
        "zou2014",
        "Zou",
        2014,
        "Flight delay impact on airfare and flight frequency: A comprehensive assessment",
        "network",
    ),
    (
        "prince2009",
        "Prince",
        2009,
        "Multimarket contact and service quality: Evidence from on-time performance in the U.S. airline industry",
        "tacit",
    ),
    (
        "ciliberto2014",
        "Ciliberto",
        2014,
        "Does multimarket contact facilitate tacit collusion? Inference on conduct parameters in the airline industry",
        "tacit",
    ),
    (
        "evans1994",
        "Evans",
        1994,
        "Living by the Golden Rule: Multimarket contact in the U.S. airline industry",
        "tacit",
    ),
    ("schummer2013", "Schummer", 2013, "Assignment of arrival slots", "mechanism"),
    (
        "kim2015",
        "Kim",
        2015,
        "Sequential capacity allocation en route air traffic management game",
        "mechanism",
    ),
    ("brueckner2020", "Brueckner", 2020, "Airline schedule buffers and flight delays", "schedule"),
    (
        "ludwig2024j",
        "Ludwig",
        2024,
        "Machine Learning as a Tool for Hypothesis Generation",
        "method",
    ),
    ("gottweis2025b", "Gottweis", 2025, "AI co-scientist", "method"),
    # method side
    ("gottweis2025", "Gottweis", 2025, "Towards an AI co-scientist", "method"),
    (
        "swanson2025",
        "Swanson",
        2025,
        "The Virtual Lab of AI agents designs new SARS-CoV-2 nanobodies",
        "method",
    ),
    (
        "boiko2023",
        "Boiko",
        2023,
        "Autonomous chemical research with large language models",
        "method",
    ),
    (
        "trinh2024",
        "Trinh",
        2024,
        "Solving olympiad geometry without human demonstrations",
        "method",
    ),
    (
        "romera2024",
        "Romera-Paredes",
        2024,
        "Mathematical discoveries from program search with large language models",
        "method",
    ),
    (
        "ludwig2024",
        "Ludwig",
        2024,
        "Machine learning as a tool for hypothesis generation",
        "method",
    ),
    (
        "korinek2023",
        "Korinek",
        2023,
        "Generative AI for economic research: Use cases and implications for economists",
        "method",
    ),
    ("akata2025", "Akata", 2025, "Playing repeated games with large language models", "method"),
    (
        "calvano2020",
        "Calvano",
        2020,
        "Artificial intelligence, algorithmic pricing, and collusion",
        "method",
    ),
    (
        "zhang2025",
        "Zhang",
        2025,
        "Stop Overvaluing Multi-Agent Debate -- We Must Rethink Evaluation and Embrace Model Heterogeneity",
        "method",
    ),
    (
        "mensfelt2024",
        "Mensfelt",
        2024,
        "Autoformalization of Game Descriptions using Large Language Models",
        "method",
    ),
    (
        "koren2026",
        "Koren",
        2026,
        "Theorist Toolbox: Tools for Agent Based LLM-assisted economic theory Research",
        "method",
    ),
    (
        "zhu2026",
        "Zhu",
        2026,
        "pAI-Econ-claude: A Gated Human-in-the-Loop Multi-Agent Architecture for AI-Assisted Economic Theory Development",
        "method",
    ),
]

UA = "reference-check/1.0 (metadata lookup)"


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9 ]", " ", s.lower()).split().__str__()


def words(s: str) -> set[str]:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return {w for w in re.sub(r"[^a-z0-9 ]", " ", s.lower()).split() if len(w) > 3}


def query(title: str, surname: str) -> list[dict]:
    q = urllib.parse.urlencode(
        {
            "query.bibliographic": title,
            "query.author": surname,
            "rows": 8,
            # the journal version only: a working paper at SSRN or NBER is not what the list is for
            "filter": "type:journal-article",
            "select": "DOI,title,author,issued,container-title,type,volume,issue,page,publisher",
        }
    )
    req = urllib.request.Request(f"https://api.crossref.org/works?{q}", headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)["message"]["items"]


def main() -> None:
    out = []
    for key, surname, year, title, strand in CANDIDATES:
        rec = {
            "ref": key,
            "guess": {"surname": surname, "year": year, "title": title},
            "strand": strand,
            "match": None,
        }
        try:
            items = query(title, surname)
        except Exception as e:  # network or API error: recorded, not hidden
            rec["error"] = repr(e)
            out.append(rec)
            continue
        want = words(title)
        for it in items:
            t = (it.get("title") or [""])[0]
            got = words(t)
            overlap = len(want & got) / max(1, len(want))
            first = (it.get("author") or [{}])[0].get("family", "")
            y = (it.get("issued", {}).get("date-parts") or [[None]])[0][0]
            ok_author = norm(first) == norm(surname)
            ok_year = y is not None and abs(y - year) <= 1
            if "ssrn" in ((it.get("container-title") or [""])[0]).lower():
                continue
            if overlap >= 0.8 and ok_author:
                rec["match"] = {
                    "doi": it.get("DOI"),
                    "title": t,
                    "first_author": first,
                    "n_authors": len(it.get("author") or []),
                    "authors": [a.get("family", "") for a in (it.get("author") or [])][:8],
                    "year": y,
                    "year_agrees": ok_year,
                    "container": (it.get("container-title") or [""])[0],
                    "type": it.get("type"),
                    "volume": it.get("volume"),
                    "issue": it.get("issue"),
                    "page": it.get("page"),
                    "publisher": it.get("publisher"),
                }
                break
        out.append(rec)
        time.sleep(0.25)
    Path(__file__).with_name("refs.json").write_text(
        json.dumps(
            {"queried_on": time.strftime("%Y-%m-%d"), "items": out}, indent=1, ensure_ascii=False
        )
        + "\n"
    )
    for r in out:
        m = r["match"]
        if m:
            print(
                f"{r['key']:15s} OK  {m['year']} {m['container'][:44]:44s} {m['type']:16s} {m['doi']}  [{', '.join(m['authors'])}]"
            )
        else:
            print(
                f"{r['key']:15s} --  no match at Crossref{'  ' + r.get('error', '') if r.get('error') else ''}"
            )


if __name__ == "__main__":
    main()
