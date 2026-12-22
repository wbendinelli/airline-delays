# Review panel of 2026-12-22: five decisions before the showcase is built

Research note. It records the review panel convened on 2026-12-22 by the
procedure of ADR-0010 and the decisions that became ADR-0026 and ADR-0027. The
three opinions and the orchestrator's decision are reproduced **in full** at
the end; this opening situates the questions and says what changes in the
repository. Figures quoted inside an opinion are that member's own, taken from
the audit or from unreviewed drafts; none is a result of this repository until
a committed command writes it. The `econ/` scripts and the `QUESTIONS.md` file
that the opinions name were working files of the session, outside the
repository.

## The questions

The owner fixed the positioning on 2026-12-22: the repository is presented as
the unification of two literatures, game theory is the focus, everything is in
English and Markdown, and the repository never contradicts the article;
anything beyond the article is labelled as an extension. Five questions stood
between that positioning and the pages that carry it out, and each touched a
decision already recorded:

1. **The size of the study.** About 41,000 words in chapters 0 to 8. Cut to a
   single edition of 15,000 to 18,000 words, keep and tighten, or leave.
2. **The name of the second prediction horizon.** ADR-0009 calls it at-gate,
   H-1; the inbound leg had landed one hour before departure in 2.0% to 5.6%
   of the linked flights with a readable arrival, 2000-2013
   (`reports/prediction/results.md`).
3. **The eleven theory figures.** Which stay, which move, which leave.
4. **The page on inference.** How to title and frame the estimates under
   choices the article did not make, without contradicting the article.
5. **Where the new theory lives.** The game written from the article's own
   words: a chapter of the study, a section of chapter 4, or a page outside
   the study.

## How it was decided

Three opinions were written independently, each from one lens and without
sight of the others: the article's advocate, a transport economist who reads
the repository as someone whose name is on the article; the sceptical referee
and data editor, who reads it by the standard of a field journal and of a
replication reviewer in 2026; and the showcase editor, who reads it as the
visitor it is built for. Each member read the repository at `main`, the audit
and the theory blueprint. The orchestrator then decided. Where the decision
departs from the majority, the departure and its reason are stated.

| Question | Advocate | Referee | Editor | Decision |
|---|---|---|---|---|
| 1. Size of the study | keep, no word target | keep, chapters 5 to 7 whole | keep, budget of about 30,000 words | keep the full study; no word target |
| 2. Horizon name | rename, legacy key tolerable | rename, key included | rename what the reader sees, keep the key | rename what the reader sees; the key stays (ADR-0026) |
| 3. Figures | redo 11, 7, 6; move the rest; delete none | remove 4, 5, 8; move 2, 3 | keep 1, 6, 7, 11; delete 3, 4, 5, 8 | none deleted; 2, 3, 4, 5 and 8 move to an appendix |
| 4. Inference page | "Robustness beyond the article" | "The article's estimates under other inference choices" | "Beyond the article: what holds and what weakens" | "Beyond the article: the estimates under other inference choices" |
| 5. The new theory | a chapter, after chapter 4 | outside the study | a chapter, between 4 and 5 | a chapter of the study, placed last, as Part IV (ADR-0027) |

## What the panel found beyond the questions

All three members caught an error in the fourth question as the orchestrator
put it. It gave one verdict for two inference choices. On the audit's own
table they differ: under Driscoll-Kraay errors the city concentration keeps
the 5% level and the route concentration the 10% level; under errors clustered
by route the city concentration is at 10% and the route concentration is
outside it. The page keeps the two apart, row by row.

Four other findings are carried out with the decisions:

- **The asymmetry in the article's Table 4.** The blueprint's line that each
  literature alone sees a weaker effect overstates the article. Without the
  route concentration the city coefficient stays significant, and the article
  itself calls that result notably insensitive to the omission; without the
  city concentration the route coefficient loses its significance. The exhibit
  shows that asymmetry and says that the difference between columns is not
  tested.
- **Proposition 1 is not what the estimate measures.** Three pages said that
  the city coefficient is the proposition measured or seen in the data. The
  estimate has the sign the proposition predicts; it does not measure it.
- **Figure 11.** The ordinary least squares coefficient of the city
  concentration is not significant, so the reversal of sign is firm for the
  route term only. The figure gains intervals and a title that says so.
- **Figure 10.** In the module's own numbers total traffic rises when the
  entrant arrives, so the figure does not derive a sign for the article's
  low-cost variables. The article imposes none.

## What changes in the repository

- **The study keeps its length.** Provenance leaves the sentence and stays on
  the page: decision numbers and JSON keys go to the "Where to check" block of
  each chapter. Chapter 2 loses only what chapter 3 repeats. The overview is
  rewritten as the front door. Chapters 5 to 7 keep every analyst choice.
- **The second horizon is named for what it knows.** Pages print "inbound
  delay known" where they printed "at the gate (H-1)", with the share of
  inbound legs that had landed one hour before beside it. The string `H-1`
  stays as the key in code and in the stored results (ADR-0026).
- **No figure is deleted.** Figures 2, 3, 4, 5 and 8 move to an appendix of
  supporting figures; 6 and 7 are shown once; 1, 9 and 10 stay, with the
  caption of 10 corrected; 11 is redone.
- **The inference page is Appendix E**, "Beyond the article: the estimates
  under other inference choices". It states the article's choice and its
  reasons first, shows every choice run with its first-stage strength, and
  never uses a verdict word without naming the standard error.
- **The game is chapter 9**, "One game for two literatures", the only chapter
  of a new Part IV. Its first lines say that the article has no formal model,
  that the game was written after the estimates, and that it is exposition and
  not a test. Pages that go beyond the article live under
  [`docs/extensions/`](../extensions/README.md), each one opening by saying so
  (ADR-0027).

## Opinions, in full

## Member 1 (Opus), the article's advocate

**Q1. Verdict: (b), keep the full study, with no word target.** A cut to 15-18 thousand words would fall on the derivations, which are the owner's work and the declared focus.
- Move provenance to "Where to check", except where an ADR explains a data choice (chapter 5).
- In chapter 2, remove only what chapter 3 repeats (Figures 6 and 7, the tolls). Keep the games.
- Add a two-page front door: two literatures, one equation, H1 to H3, Tables 3 and 4.
- Correct before trimming. Chapters 4 and 7 call the negative city HHI "Proposition 1" measured; the article has no such proposition. README says two hypotheses "compete"; the article runs them in parallel.

*Would change my mind:* the owner asking for a short edition.

**Q2. Verdict: rename; "upper bound" does not settle it.** "H-1" states a time, and by then the input existed for 2.0% to 5.6% of linked flights. A caveat cannot repair a false name. Use "inbound delay known (upper bound)" and amend ADR-0009 openly. On JSON keys I yield to the engineer: a documented legacy key is tolerable, a reader-facing "H-1" is not.

*Would change my mind:* a clock cut-off that makes H-1 true.

**Q3. Verdict: redo 11, 7 and 6; move 2 to 5 and 8 to an appendix; delete none tonight.**
- Figure 11 carries the article's case for instruments. It must show that the OLS city coefficient (+0.1057) has no star.
- Figures 4 and 5 carry the network-externality argument of chapter 1. Removing them rewrites that section, which is the owner's decision.
- Figure 8 repeats its table.

*Would change my mind:* the owner dropping that section.

**Q4. Verdict: title it "Robustness beyond the article: inference and identifying variation".** "How solid is this result?" puts the article on trial.

One premise needs correcting. By the audit's own table (section 3.2):

| | Route HHI | City HHI |
|---|---|---|
| Clustered by route | not significant (t = 1.45) | 10% (t = 1.84) |
| Driscoll-Kraay | 10% (t = 1.83) | 5% (t = 2.24) |

The question gives both the clustered verdict, which understates the article. Re-measure before publishing.

*Must say:*
- The article tested for heteroscedasticity and autocorrelation, then chose Newey-West (Section 3.4).
- Signs hold under all three; precision does not. Instruments weaken under clustering (F from 32.9 to 9.4 as computed on that day; 32.2 and 9.2 since the statistic carries the small-sample factor of `ivreg2`).
- The article itself reports "some evidence" on low-cost entry, for the odds and not the length. Its Table 2 shows the near-constant dummy; its Table 4 shows that coefficient moving.
- 18 zeros in 20,450 rows, on five northern routes; without one route, -0.277 [0.160], significant at 10%.
- These are re-estimates, not the published 19,419 observations.

*Must never say:* that the article is overturned or confirmed; that the spillover is established; that lost significance means no effect. Nor may it bury the weaker columns.

*Would change my mind:* re-measured signs that flip.

**Q5. Verdict: (a), a new chapter directly after chapter 4, amending ADR-0022.** Under `docs/extensions/`, the formalisation of the article's own argument would sit outside the study while a Stackelberg game from a paper the article does not cite sits inside. Its first line must say the article contains no formal model. The n-firm, entry and toll-against-slot games go to `docs/extensions/`.

The blueprint's "hero" claim needs repair. It says each literature alone sees a weaker effect. The article calls the internalisation result notably insensitive to omitting the competition variables (Section 5): -1.5144 becomes -1.1549, still significant at 5%. The clear damage is to the route coefficient, 0.8192 to 0.4247, which loses significance. Show that asymmetry.

*Would change my mind:* a proposition needing an assumption the article rejects.

**I would refuse to sign** any page that presents the formal game, or Proposition 1, as the article's own model or as something its estimates prove.

## Member 2 (Opus), the sceptical referee and data editor

Figures marked † come from my run today of the unreviewed drafts `econ/b.py` and `econ/d.py` on the committed panel. Re-measure them before publishing.

**Q1. (b): keep the study, move provenance out, tighten chapter 2, add a front door.**
Length is not a defect; an unstated choice is. Keep chapters 5 to 7 whole. Cut from chapter 2 what chapter 3 repeats (figures 6 and 7 appear in both). ADR numbers and JSON keys may leave the sentence, never the page.
*Would change my mind:* a shorter draft that loses no analyst choice.

**Q2. Rename it: "inbound delay known", key `inbound_known`, by a new ADR amending ADR-0009.**
"H-1" names a clock, and the feature was observable at that clock in 2.0% to 5.6% of readable links. "Upper bound" is itself loose: it bounds what this feature adds in this model, not what a one-hour forecast with other live information could score. The readable arrivals before 2010 come from alteration bulletins, so they are selected; print 2010-2013 (3.0% to 5.5%) separately.
*Would change my mind:* a retrained model using only arrivals landed by the cut-off.

**Q3. Remove 4, 5 and 8; move 2 and 3 to an appendix; keep 1, 9 and 10; redo 6, 7 and 11.**
Figure 5 is calibrated so that its two effects cancel. Figure 8 repeats its table. Figure 10's caption must say that traffic rises from 60 to 75, so it does not derive the article's low-cost sign. Figure 11 needs intervals: the OLS city coefficient is +0.106 (0.196), so "reversal" is firm only for the route term.
*Would change my mind:* an argument that fails without 4 or 5.

**Q4. Title: "The article's estimates under other inference choices". Label it an extension; put the article's choice and reasons first.**
"How solid is this result?" promises a verdict the panel cannot give. The question's summary is wrong on the audit's own numbers. Under Driscoll-Kraay the city HHI holds at 5% (-1.653 [0.739]) and the route HHI at 10% (0.967 [0.529]). Under route clustering the city HHI holds at 10% and the route HHI at no conventional level.

It must say:
- Every inference choice run, favourable or not. Clustering by undirected city pair leaves neither HHI significant at 10%†.
- First-stage strength beside each. Under route clustering the Kleibergen-Paap F is 9.4 (odds) and 2.2 (minutes). Report Anderson-Rubin sets: there, the odds column does not reject the joint null on both HHIs (p = 0.28)†.
- That the article reports order-13 autocorrelation and a T^(1/3) bandwidth, here four lags. Show longer bandwidths.
- "Survives" by coefficient and by inference. Without the crisis months, clustered by route, the city HHI holds (-1.98 [0.83]) and the route HHI does not (0.75 [0.55])†.
- That low-cost presence is identified from 18 rows. It keeps 5% under route clustering†, but so few cells make that standard error untrustworthy.

It must never say "robust", "confirmed" or "refuted", nor that the article erred.
*Would change my mind on the title:* nothing. On content: a reviewed re-measurement.

**Q5. (c): `docs/extensions/`, linked from chapter 4 and the README.**
The formalisation was written after the estimates were known and its channels were picked to deliver the article's signs. That is exposition, not a test. Inside Part III a reader would take it for the article's model, which does not exist. I yield to the owner's focus: the README may lead with it, label attached.
Do not sell Table 4 as proof. The route coefficient moves from 0.819 to 0.425 with standard errors near 0.4. The direction agrees; the difference is untested.
*Would change my mind:* a prediction fixed before estimation, then tested.

**What I refuse to sign.** Any page, README line or release note saying the results "survive" or are "robust" without the clustered and weak-instrument rows beside it, generated by a committed program.

## Member 3 (Opus), the showcase editor

Governing idea: two literatures, one equation. It reaches the reader too late. I did not re-run any estimate.

## Q1. Size

**Verdict: (b), with a hard budget: about 30,000 words for chapters 0 to 8, not 41,000.**

15,000 to 18,000 would gut the derivation, which is the focus.

- Chapter 2: 5,500 to 2,000. Keep the dilemma, the reaction function and the order of moves. The rest previews chapter 3.
- Chapter 3: 10,200 to 6,000. Section 14 (verification) goes to `reports/theory/results.md`. Section 13 merges into chapter 8, which covers the same paper. Sections 11 and 12 go to the extensions.
- Chapter 0 becomes the front door, 700 words. No extra entry page.
- JSON keys and ADR numbers go to "Where to check". Delete the "Scope and next steps" endings.

*Would change my mind:* a cut that breaks a step of the derivation.

## Q2. The horizon

**Verdict: rename what the reader sees to "Inbound delay known (upper bound)"; keep `H-1` as the internal key.**

"At the gate (H-1)" makes a claim that 2.0% to 5.6% refutes. A caveat cannot repair a title. A short ADR amends the label and records the mapping. The README leads with day-ahead, the real forecast.

*Would change my mind:* a clock-based horizon.

## Q3. Figures

**Verdict: of the eleven, the study keeps 1, 6, 7 and 11, each shown once.**

- Figures 6 and 7 appear in both chapters 2 and 3. Put 6 in chapter 2 and 7 in chapter 3.
- Delete 3, 4, 5 and 8.
- Figures 9 and 10 follow their sections to the extensions. Figure 2 goes there if the toll-against-slot page uses it.
- Figure 11 needs confidence intervals.

Chapters 5 to 8 have no figure. Add delay by year with events, and published against re-estimated coefficients.

The README hero is a new exhibit from the article's Table 4: "Each literature alone sees a weaker effect". Route +0.42 alone, +0.82 together; airport -1.15 alone, -1.51 together. Draw the intervals and claim direction, not size.

*Would change my mind:* a retained argument that cannot be followed without its figure.

## Q4. Robustness

**Verdict: title it "Beyond the article: what holds and what weakens under other choices".**

Correct the brief first. In the audit's table, the city HHI under Driscoll-Kraay is -1.653 [0.739], a ratio of 2.24, which passes 5%. "10% only" describes route clustering (-1.452 [0.788]). The route HHI is 0.967 [0.529] under Driscoll-Kraay, inside 10%, and 0.815 [0.561] under clustering, outside it.

*Must say, on the first screen:* the article states and justifies Newey-West; these are re-estimates on 20,450 rows, not the published 19,419; one table with what holds beside what weakens; the 18 rows; instruments are weaker under clustering.

*Must never say:* "overturned", "fails", "the article should have", or "no effect" for "not significant". Nor "survives" without naming the standard error.

Chapter 7 and the README each carry one sentence and a link.

*Would change my mind:* the econometrician, on wording.

## Q5. The new theory

**Verdict: (a), a new chapter between 4 and 5, "One game for two literatures"; the true extensions go to `docs/extensions/`.**

This is the governing idea in mathematics. Under `docs/extensions/` nobody opens it, and the study's only game would cover H1 alone. Chapter 4 already has 5,000 words. Amend ADR-0022 and renumber. Its first line says the article has no formal model and this is the repository's formalisation. Cap: 3,000 words, on top of Q1's budget.

*Would change my mind:* the theorist finding that it adds a hypothesis or contradicts the article.

## What I refuse to sign

A release in which the study contradicts the article and itself. Chapter 3, section 12, says the negative sign "expected for both" low-cost variables comes from its game. Chapter 4 says the article imposes no sign. Fix that sentence before anything is drawn or renamed.

## Decision of the orchestrator

**1. The study keeps its length.** Unanimous for keeping. The editor's budget
of about 30,000 words, with chapter 3 cut to 6,000, is not adopted: the
owner's focus is game theory, the derivation in chapter 3 is the part of the
study that a reader cannot find elsewhere step by step, and neither of the
other members asked for a target. What is adopted from all three: provenance
out of the sentence and never off the page, chapter 2 cut only where chapter 3
repeats it, a front door, and corrections before any trimming.

**2. The horizon is renamed for the reader, and the key stays.** Unanimous for
renaming. Two members accept the legacy key; the referee asked for the key to
change too. The stored results under `reports/prediction/` were fitted with
flight-level files that are not in the repository, so a key cannot change by
refitting; rewriting the stored JSON by hand would break the rule that
generated files are never edited. The referee's two other points are adopted:
"upper bound" is stated as a bound on what this feature adds in this model,
and the share for 2010-2013 is printed apart from the earlier years, whose
readable arrivals come from alteration bulletins.

**3. No figure is deleted; five move.** Two members asked to remove figures 4,
5 and 8. The advocate objected that 4 and 5 carry a section of chapter 1 that
comes from the author's monograph, and that removing them rewrites that
section. Moving them to an appendix of supporting figures clears the chapters
as the two members wanted and deletes nothing, so the decision departs from
the majority on the verb only. The referee's observations on figures 5, 8 and
10 go into their captions.

**4. The title names the article and the choice, not a verdict.** The three
titles agree on what the page is. The decision takes "Beyond the article" from
the editor, because the label has to come first, and "the estimates under
other inference choices" from the referee, because it promises a table and not
a judgement. The rules are the union of the three: the article's choice first;
every choice shown, favourable or not, with its first-stage strength and a
weak-instrument test; the count of rows that identify the low-cost variable
beside its standard error; and none of "robust", "confirmed", "refuted",
"overturned" or "fails", nor "survives" or "holds" without the standard error
named in the same sentence.

**5. The game is a chapter of the study, placed last.** Two members asked for
a chapter right after chapter 4; the referee asked for a page outside the
study, because the formalisation came after the estimates and is exposition,
not a test. The decision takes the chapter from the majority and the position
from the referee's reason. Placed as chapter 9, in a Part IV of its own, the
game comes after the results it is read against, its opening can say what it
is without interrupting the article's own sequence of hypotheses, data,
specification and results, and no existing chapter is renumbered, so no
reference in the study, the notes, the code or the history changes its
meaning. Chapter 4 points forward to it and the README leads to it. If the
owner prefers it after chapter 4, the move is a renumbering and nothing else.

The advocate's refusal (the game never presented as the article's own model or
as something its estimates prove) and the referee's (no "survives" without the
clustered and weak-instrument rows beside it) are conditions of ADR-0027. The
editor's (no release in which the study contradicts the article and itself) is
met by the corrections listed above, which land before the release.
