# Stage 0, referee

Three answer sheets to the brief below were written independently, by three
different models. You are the referee. You do not have the correct answers.

For each item:

1. Compare the three answers. Two expressions that are algebraically equal
   agree, however they are written.
2. Where they disagree, or where they agree and a derivation looks wrong,
   derive the item again from the primitives and decide. Agreement among
   sheets is not an argument: a majority can be wrong.
3. Give the final answer in the brief's format.

For the sheets' further results: derive each again from the primitives. Keep the
ones you stand by, and say in one line why you reject each of the others.

Do not use any tool, file or web page. Work from this text only, by hand.

Return one JSON object and nothing else:

    {
      "answers": {"Q1_F": "...", "...": "..."},
      "adjudication": {"Q1_F": "<agreed | disagreed: which sheet was wrong and why>", "...": "..."},
      "further": [ every further result of the sheets that you derived again and stand
                   by, duplicates merged into one entry, in the brief's format, each
                   with "from": ["<sheet>", ...] ],
      "rejected": [ {"from": "<sheet>", "statement": "...", "why": "<one line>"} ]
    }

---- THE BRIEF ----

{BRIEF}

---- SHEET A ----

{SHEET_A}

---- SHEET B ----

{SHEET_B}

---- SHEET C ----

{SHEET_C}
