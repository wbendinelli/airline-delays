# Appendix C. Rights, licences and what is published where

This appendix says, for each layer of the repository, who holds the rights,
under which licence it is published and where it ends up: the code, the text
and the curated tables, ANAC's raw records, the estimation panel of Bendinelli,
Bettini & Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001) and the documents that are only cited. The full
statement, source by source, is `docs/data-availability.md`; the guide to the
data is `data/README.md`; the decisions are ADR-0000 and ADR-0020 of
`DECISIONS.md`.

## The licence by layer

Three licences, one per kind of content, and none of them relicenses what
belongs to another holder.

| Layer | What it is | Holder | Licence |
|---|---|---|---|
| code | `src/`, `scripts/`, `tests/`, `sql/`, `.github/`, `justfile` | the first author of the article | MIT (`LICENSE`) |
| text and curated data | `README.md`, `docs/`, the prose of `reports/`, `data/external/*.csv`, the two panels, the fact table, the city projections and the manifests of `data/analysis/` | the first author of the article | CC BY 4.0 (`LICENSE-CC-BY-4.0.md`) |
| raw VRA records | the 168 monthly CSV files (`reconstruction.raw.files`) and everything derived from them | ANAC | CC BY, attributed as "ANAC, Voo Regular Ativo (VRA), via dados.gov.br" (ADR-0000) |

`datapackage.json` repeats the licence and the sources in each resource;
`CITATION.cff` and `.zenodo.json` come from the same origin,
`src/airline_delays/schema/metadata.py`, so that title, authors and licences do
not diverge across the four files (`tests/test_metadata_consistency.py`).

## What the first author publishes

The article's estimation panel, the panel on which the authors estimated Tables
2-7, is published in `data/analysis/article_panel_route_month.parquet` and
`.csv.gz` under CC BY 4.0 (ADR-0020): 24,589 route-months × 52 columns
(`article_panel.rows`, `article_panel.columns`), curated once from the authors'
final dataset by `airline-delays article-panel`. Under the terms of ADR-0020,
the first author holds the final dataset, curated it and publishes the panel
under his own responsibility; the three authors of the article are credited in
every citation of the panel as authors of the underlying research. The citation
of the dataset is:

> Bendinelli, W. E.; Bettini, H. F. A. J.; Oliveira, A. V. M. (data from 2016;
> publication in 2026). *Estimation panel of "Airline delays, congestion
> internalization and non-price spillover effects of low cost carrier entry"*,
> route × month, 2002-2013. Curated and published by W. E. Bendinelli.
> CC BY 4.0. DOI to follow the Zenodo deposit.

What goes in: the keys and the geography, the flight counts on which every
share is built, the six regressands, the nine exogenous regressors, the two
concentration terms with the alternative city term, the seven instruments and
the components of the two low-cost dummies. These are 52 columns, all declared
in the `article_panel` layer of `src/airline_delays/schema/columns.py`. What
does not go in: the route, time and seasonality dummies, which
`src/airline_delays/estimation/loader.py` rebuilds exactly; every variable from
a source that is not open (the weather columns provided by DECEA/ICEA,
Infraero's connections report, the prices and revenues of the fare microdata);
and the internal bookkeeping of the dataset.
`data/analysis/article_panel_manifest.json` records the sha256 and the header
timestamp of the source dataset, the sha256 of the two published files and the
count of nulls per column, never a path. The ANAC data upstream of the panel
(the VRA, the statistical data and the fare microdata) are attributed to ANAC,
not relicensed.

## What is only cited

- **The article.** Cited by DOI in `CITATION.cff` (`preferred-citation`) and in
  `README.md`; no PDF, typeset or accepted, is here, and the holder of the
  published text is Elsevier. The published cells against which the replication
  is compared are parsed from the text of the article in
  `src/airline_delays/estimation/published.json` and marked
  "(article, Table N)".
- **The author's undergraduate monograph (USP, 2013).** An outside document,
  cited with the marker `[DOI-MONOGRAFIA]` until the Zenodo deposit mints its
  DOI. From it come one derived table,
  `data/external/monograph_airports.csv`, the 38 airports of its "Lista de
  Siglas" (List of Abbreviations) (`external.monograph_airports`), and short
  passages, in `docs/notes/monograph-2013.md` and in the chapters of this
  study, marked "(monograph, outside document)". The regression dataset of its
  Tables 5 and 6 is not redistributed and is not read by anything here
  (ADR-0019).

## What ANAC's licence allows

The federal open data catalogue declares "Creative Commons Attribution" for the
Voo Regular Ativo dataset; the footer of ANAC's website declares CC BY-ND for
the content of the website, and no ANAC page declares a licence for the dataset
itself. ADR-0000 adopts the more specific and more recent declaration, that of
the catalogue: redistributing derived data with attribution, always as "ANAC,
Voo Regular Ativo (VRA), via dados.gov.br". A request for written confirmation
through e-SIC is drafted in `docs/notes/esic-vra-licence.md` and has not yet
been filed; publication does not wait for it. The raw files themselves are not
redistributed: whoever clones the repository downloads them again from ANAC
with `just fetch`, and the sha256 of each file in `data/raw/manifest.json`
proves that they are the same.

## The other sources

| Source | Holder | What this repository redistributes |
|---|---|---|
| IAC 1504, the taxonomy of justification codes | ANAC | the derived tables `data/external/cause_codes.csv`, `di_codes.csv` and `line_types.csv`, not the text of the instrument |
| statistical data and fare microdata | ANAC | nothing from the source; the derived terms travel inside the article's estimation panel, attributed to ANAC |
| airport geography | OurAirports (public domain, CC0) | `data/external/airports_br.csv`, `nodes.csv` and `distances_km.csv` |
| federal holiday laws | Diário Oficial da União | `data/external/holidays.csv` and `observances.csv` |
| capacity, slots, mergers and events | ANAC, CADE and press coverage, named in each row | rows transcribed in `data/external/capacity.csv`, `slots.csv`, `groups.csv` and `events.csv`, with source and confidence grade in each row |
| METAR | DECEA, via REDEMET | nothing; not integrated |
| connections report | Infraero | nothing; it is not public and no published column depends on it |

## What goes to Zenodo

The deposit has not been made: none of `v1.0.0`, `v1.1.0`, `v2.0.0`, `v2.1.0` and
`v2.2.0` has a Zenodo record (`ROADMAP.md`). It will archive the first release
cut after the GitHub-Zenodo integration is enabled, with the versioned tables:
the two panels, the fact
table, the two city projections, the tables of `data/external/` and the
manifests, that is, what `datapackage.json` describes as a resource. The heavy
layers (`data/raw/`, `data/staged/` and `data/derived/`) do not go: they are
regenerated by the commands of
[`appendix-b-how-to-reproduce.md`](appendix-b-how-to-reproduce.md), and
`datapackage.json` describes them under `x-regenerated` with the command that
redoes each one.

Two DOIs do not exist yet, and both have a reserved place.
`src/airline_delays/schema/metadata.py` carries `DOI = None` until Zenodo mints
the DOI of the repository; when it exists, it enters `CITATION.cff`, the `id`
of `datapackage.json`, the badge of `README.md` (which until then resolves to
the DOI of the article) and the citation of the dataset above, in a single
`fix` commit (`ROADMAP.md`). The DOI of the monograph, minted by the author's
own deposit, replaces `[DOI-MONOGRAFIA]` wherever the marker is and enters
`CITATION.cff` as a reference. The e-SIC reply, when it arrives, is recorded in
`docs/notes/esic-vra-licence.md`; the CC BY reading of ADR-0000 already
supports the redistribution made here.
