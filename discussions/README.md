# Discussions with language models: the archives

**[Extension]** Nothing in this folder is in Bendinelli, Bettini & Oliveira
(2016, *Transportation Research Part A* 85, 39-52, doi
10.1016/j.tra.2016.01.001). The article does not use language models, and no
file here is a statement about it.

Each folder is one day of sessions. It holds what was fixed before a model ran,
what each model returned, and every script that read a return. The point of
keeping all of it is that a reader can run the scripts again and get the same
labels, without a model and without the network.

| Archive | What ran | Where the study uses it |
|---|---|---|
| [`2026-12-22/`](2026-12-22/README.md) | Two calibrations on results the repository already had, then five discussions of what the game of chapter 9 leaves out | [Appendix G](../docs/study/appendix-g-discussions-of-the-game.md) and the note [`docs/notes/discussions-2026-12-22.md`](../docs/notes/discussions-2026-12-22.md) |

## How to read a sheet

A sentence in a sheet is a model's sentence about a game. It is kept as a
record. What decides it is algebra: one sympy test per statement, written from
the primitives, with a neighbouring false statement the same test must reject.
The label that test gives is about the model's sentence. It is never about the
article.

The repository states only what its own checks prove. Those are in
`src/airline_delays/theory/discussions.py`, and
`uv run airline-delays theory` runs them. A statement that is in a sheet and
not among those checks is a record of a session and nothing more.

## Run an archive again

```bash
just discussions
```

That runs every step of the archive that needs no model and no network, and
lists any file whose content moved. `tests/test_discussions_archive.py` runs the
steps that read the archive alone on every push.

## The rules

`DECISIONS.md`, ADR-0029 and ADR-0030: a statement a model wrote enters the
study only as an extension and only as a sympy check with a false neighbour;
the page that uses it names the models, their roles and what the first author
wrote; the archive of the sessions is committed whole, apart from the
publishers' abstracts and the harness transcripts.
