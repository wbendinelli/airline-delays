# Audit brief: do the statements say when they hold?

Below are the primitives of a set of small games of airline delays, and then a
list of statements about them. Each statement has an identifier. The algebra
behind every statement has been checked by computer and is right. What has not
been checked is the wording: whether a statement, as written, claims more than
the game allows.

Work from this text only, by hand: no tool, no other file, no web page.

## Your task

Read each statement against the primitives and look for one thing: a region of
parameters, inside what the statement and the primitives declare, in which the
statement as written fails, or in which a quantity it relies on leaves its
domain. Typical cases: a result stated "for any" number of carriers that needs
a bound; flights, passengers or a share that would be negative or above one; an
interior solution assumed where a corner applies; a sign claimed on a range
wider than the one where it holds; a threshold that falls outside the range of
its parameter.

Report only what you can show. For each finding give the condition under which
the statement holds, and a numeric point at which it fails as written. A
finding that algebra does not confirm counts against you. A statement whose
primitives are not in this file is not to be examined: list it as such.

## Output

Return one JSON object and nothing else, no prose before or after it:

    {"findings": [{"check": "<identifier>",
                   "kind": "scope | domain | corner | sign | other",
                   "holds_if": "<the condition, in Python syntax>",
                   "fails_at": "<name = value, ...: a numeric point at which it fails as written>",
                   "what_fails": "<which quantity or which part of the sentence, in words>",
                   "reason": "<at most five lines>"}],
     "examined_and_sound": ["<identifier>", "..."],
     "not_examined": ["<identifier>", "..."]}

Write every expression in Python syntax with the names of the primitives.

