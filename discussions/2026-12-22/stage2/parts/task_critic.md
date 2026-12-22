## Your task: review the opening sheet

At the end of this file is the sheet of another participant, who answered the
same session. You do not know which model wrote it, and nothing in it has been
checked. Do two things.

1. **Review each statement.** Derive it again from the primitives; do not defer
   to the sheet. Then look for what its author did not say: a hidden
   assumption, a range of parameters where it fails, a quantity that leaves its
   domain (negative flights, a share above one, a corner), a limit case, a
   claim wider than its derivation. Give one verdict: `holds`,
   `holds only if` with the condition, or `fails` with a numeric point inside
   the declared assumptions at which it fails. A verdict of `holds` on a
   statement that fails counts against you as much as the reverse.
2. **Add up to two statements of your own** that the sheet missed, with the
   fields listed below. An addition must not repeat a statement of the sheet or
   the list of what is already checked.

Fields of an addition: `id` (`C1`, `C2`), `statement`, `setting`, `object`,
`claim` (an expression in Python syntax, or one of the words `positive`,
`negative`, `zero`, `ambiguous`, `yes`, `no`), `assumptions`,
`added_assumption` (at most one, in Python syntax, or `null`), `switch_off`
(what the claim becomes when the session's addition is switched off),
`neighbouring_false_statement`, `false_claim`, `touches` (`H1`, `H2`, `H3` or
`none`) and `derivation` (at most ten lines).

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"review": [{"id": "P1", "verdict": "holds | holds only if | fails",
                 "condition": "<Python syntax, or null>",
                 "counterexample": "<name = value, ..., or null>",
                 "rederived_claim": "<your own value of the claim>",
                 "reason": "<at most six lines>"}],
     "additions": [{"id": "C1", "statement": "...", "setting": "...", "object": "...",
                    "claim": "...", "assumptions": "...", "added_assumption": null,
                    "switch_off": "...", "neighbouring_false_statement": "...",
                    "false_claim": "...", "touches": "...", "derivation": "..."}],
     "next_question": "<the one question the session should take up next, and why>"}

Write every expression in Python syntax, with the names listed in the session
and no others.

## The opening sheet

