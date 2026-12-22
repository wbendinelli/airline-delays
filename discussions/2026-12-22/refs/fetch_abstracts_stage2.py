"""Abstracts of the domain references of the five sessions of stage 2, from OpenAlex.

Uses the reader of fetch_abstracts.py and writes abstracts_stage2.json beside it;
the file of the earlier stages is left as it is.

    python3 -I fetch_abstracts_stage2.py
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from fetch_abstracts import abstract

#: Session -> the references the protocol names for it, and the nearest others of the corpus.
SESSIONS = {
    "s1": [
        "10.2307/1885620",
        "10.1257/000282802762024548",
        "10.1016/j.jue.2008.02.002",
        "10.1016/j.ijindorg.2018.07.006",
        "10.1016/j.jue.2006.02.003",
    ],
    "s2": [
        "10.2307/2555525",
        "10.1016/S1366-5545(99)00026-5",
        "10.1023/A:1025565122721",
        "10.1016/j.ecotra.2013.12.005",
        "10.1016/j.ijindorg.2021.102742",
    ],
    "s3": [
        "10.1257/000282803769206269",
        "10.1016/j.ijindorg.2005.03.007",
        "10.1016/j.trb.2009.10.004",
        "10.1016/j.regsciurbeco.2015.11.002",
        "10.1016/j.tre.2022.103000",
    ],
    "s4": [
        "10.1007/s11151-018-9632-1",
        "10.1016/j.tre.2021.102333",
        "10.1016/j.ecotra.2021.100218",
        "10.1016/j.tre.2020.102186",
        "10.1016/j.trb.2009.05.005",
    ],
    "s5": [
        "10.2307/2118466",
        "10.5465/amj.2009.37308251",
        "10.1111/1756-2171.12070",
        "10.1162/qjec.2008.123.4.1611",
        "10.1287/mnsc.2014.1918",
    ],
}

if __name__ == "__main__":
    out = {"queried_on": time.strftime("%Y-%m-%d"), "source": "api.openalex.org", "sessions": {}}
    for session, dois in SESSIONS.items():
        rows = []
        for doi in dois:
            try:
                rows.append(abstract(doi))
            except Exception as error:  # the record is kept with its error
                rows.append({"doi": doi, "error": repr(error)})
            time.sleep(0.2)
        out["sessions"][session] = rows
    Path(__file__).with_name("abstracts_stage2.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False) + "\n"
    )
    for session, rows in out["sessions"].items():
        for row in rows:
            text = row.get("abstract") or ""
            print(
                session,
                row["doi"],
                "|",
                row.get("year"),
                "|",
                (row.get("title") or row.get("error", ""))[:70],
                "|",
                len(text),
            )
