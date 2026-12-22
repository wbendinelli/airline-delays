## Your task: open the session

State up to three statements. A statement is a result that follows from the
primitives of this file, bears on how concentration moves delay, and is not in
the list of what is already checked. Prefer a result a reader would not guess
to one that restates a first-order condition, and a result that says where it
stops holding to one that holds in a corner. Do not guess: a statement you
cannot derive is worth less than no statement. Your sheet will be checked by
computer algebra and reviewed by another participant.

Each statement has these fields.

- `id`: `P1`, `P2`, `P3`.
- `statement`: one sentence in plain words.
- `setting`: which setting or case of the session it is about, if there are
  several.
- `object`: the quantity the claim is about, in words.
- `claim`: its value, as an expression in Python syntax, or one of the words
  `positive`, `negative`, `zero`, `ambiguous`, `yes`, `no`.
- `assumptions`: the primitives it uses, in words.
- `added_assumption`: at most one assumption that is not in this file, as an
  inequality or an equality in Python syntax, or `null`.
- `switch_off`: what the claim becomes when the session's addition is switched
  off, and which known result that is.
- `neighbouring_false_statement`: a nearby claim that looks plausible and is
  false in this game, in words.
- `false_claim`: that false claim, in the same form as `claim`.
- `touches`: `H1`, `H2`, `H3` or `none`.
- `derivation`: at most ten lines.

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"statements": [{"id": "P1", "statement": "...", "setting": "...", "object": "...",
                     "claim": "...", "assumptions": "...", "added_assumption": null,
                     "switch_off": "...", "neighbouring_false_statement": "...",
                     "false_claim": "...", "touches": "...", "derivation": "..."}],
     "notes": "<limits you see, or an empty string>"}

Write every expression in Python syntax, with the names listed in the session
and no others.
