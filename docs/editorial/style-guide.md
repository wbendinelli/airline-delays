# Style guide for the prose of this repository

Every human-read page of this repository (the README, the entry pages,
the governance files, the notes and the study) follows
these rules. ADR-0023 and ADR-0024 make Markdown the only format and English
the only language. They are checked by `scripts/check_docs_paths.py` (paths and
commands and relative links), `scripts/check_markdown_math.py` (math
delimiters, tables, fences), `tests/test_prose_vocabulary.py` (vocabulary)
and `scripts/check_prose_numbers.py` (numbers), and read by the editors who
review a change.

1. **Confident and declarative.** State what the repository does and what the
   article found. No hedging clauses, no self-labels ("honest", "declared, not
   adjusted away"), no arguing with an absent auditor.
2. **One idea per sentence, active voice.** Sentences under about 25 words;
   paragraphs of three to five sentences. Anything with more than three numbers
   is a table.
3. **A path only where the reader must go.** A file path or an ADR appears in
   backticks once per section, when the reader is expected to open it, never
   as a citation after every clause. The README body names ADRs only in the
   sections that send the reader to `DECISIONS.md`.
4. **Every number is printed by a script.** A number in the entry pages is a
   value of `reports/summary.json` (`airline-delays summary`), rounded as the
   manifest rounds it, or a transcription from a cited outside document marked
   as such: "(article, Table 1)", "(monograph, outside document)". Years,
   DOIs, versions, ADR and table numbers are not measurements. Never recompute
   in prose. `docs/editorial/number-keys.toml` ties a number to its key: it maps
   a page and a heading to the keys of the summary that section may quote, and
   there a value of any other key fails. A new section of a mapped page needs an
   entry, `[]` when it quotes no value. A section without an entry accepts any
   value of the file, and `scripts/check_prose_numbers.py` prints how many
   remain. When it fails, it names the section and the keys that do hold the
   number: correct the number, or add the key if the section really quotes it.
5. **Lists the code can print are rendered, never typed:** the columns the
   reconstruction panel does not carry, the resources of the data package.
6. **No exaggeration.** "Published in *Transportation Research Part A*" is the
   claim. "Top journal", "highest level", "state of the art", "world-class" do
   not appear. The contribution is stated by what it is: the article's
   estimation panel published, its tables re-estimated, the theory derived,
   the predictor evaluated out of time.
7. **Vocabulary that does not appear** (test-enforced, case-insensitive):
   gabarito, NECTAR, LABTAR, proj18, vra.dta, "private benchmark", "laboratory
   base" / "base de laboratório", "declared difference(s)" /
   "declared-differences", "not adjusted away", `AIRLINE_DELAYS_PRIVATE_DIR`,
   the retired private directory under `data/`, the retired agreement-rate CSV and
   reconciliation report file names, "vintage" / "safra" in
   the data sense, "honest" / "honesta" / "honestidade", "nota honesta", "top
   journal"; and, since ADR-0022, "ESALQ", "Piracicaba", "orientador" /
   "advisor", "mestrado" / "master's", "dissertação" / "dissertation",
   "seminário de tese", and the retired paths "docs/tutorial", "docs/theory",
   "theory.typ", "reports/build". The word "benchmark" appears only in its
   economics sense inside the study's theory chapters (the Cournot, atomistic
   and monopoly reference cases); new theory prose prefers "reference case" /
   "caso de referência".
8. **The two panels.** "The article's estimation panel" (first
   mention: "the panel the authors estimated Tables 2-7 on, published here")
   and "the open reconstruction panel" ("the reconstruction panel" after the
   first mention). Never "public panel", "private panel". Their relation is
   always "the same definitions" (universe, node map, carrier sets, delay
   rules), never "agreement", "verification", "reconciliation".
9. **The article and its authors.** First mention in every file: "Bendinelli,
   Bettini & Oliveira (2016, *Transportation Research Part A* 85, 39-52, doi
   10.1016/j.tra.2016.01.001)"; afterwards "the article". The repository's
   author is "the first author of the article". Co-authors are named in every
   citation of the article and in the dataset citation of the estimation panel.
10. **ANAC and the other holders.** Raw data: "ANAC, Voo Regular Ativo (VRA),
    via dados.gov.br": that exact string in every licence statement. Other
    sources by their holder's name, as in `docs/data-availability.md`.
11. **The monograph.** "The author's 2013 undergraduate monograph (USP)": an outside document,
    cited, not redistributed; the institution is USP alone, and nothing about
    its supervision, the master's programme, the dissertation, seminars or the
    article's peer review is written anywhere in the repository; its numbers
    are transcriptions marked "(monograph, outside document)"; its literal
    excerpts stay in Portuguese, in quotation marks, with an English gloss; the
    placeholder `[DOI-MONOGRAFIA]` stays verbatim until the Zenodo deposit.
12. **Number and name conventions.** `13,618,329`, `0.715`, `-0.423` (an ASCII
    hyphen for the minus sign), `2000-2013`, "route x month", "2SGMM",
    "ADR-0001". Dates `YYYY-MM-DD`. No em-dash, no en-dash and no double hyphen
    as punctuation, on any page; an empty table cell may hold `--`. The one
    Portuguese page, `README.pt-BR.md`, writes `13.618.329`
    and `0,715`; column names, CLI commands and file paths are the same there.
13. **Limits are scope, not confession.** "Use and limits" and each module's
    closing section say what the product covers and what the next step is.
14. **Headings.** README H2s are fixed by `readme-outline.md`; H3s are free;
    no H4. No emoji, no exclamation marks, no rhetorical questions in the
    README.
15. **Reader before writer.** Every section opens with what the reader gets,
    then how; a command comes after the sentence that says what it produces and
    how long it takes.
16. **Mathematics in Markdown renders on GitHub.** Inline math is written as
    $`...`$ (code-span math); display math inside a ```math fence, one equation
    per fence, numbered with `\tag{n}`; never `$$`, never bare `$...$` (the
    Markdown parser eats `*`, `\,` and paired `_` before MathJax runs). Inside
    a table cell, `\vert` replaces `|`. Multi-line environments are avoided.
    `scripts/check_markdown_math.py` enforces the delimiters, a blank line
    before every table and closed fences.
17. **The study.** `docs/study/` is one work: every chapter opens with
    a paragraph on what the reader gets, cites the
    article in full on first mention, cross-references other chapters by
    number with a relative link (never a module code), embeds its figures from
    `reports/theory/figures/` or `reports/exhibits/figures/` with a caption, labels theory statements [BVD],
    [monograph] or [here], and closes with "Where to check" naming the
    artefacts its numbers come from.
