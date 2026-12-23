# data/raw/

Untouched ANAC monthly VRA CSVs, exactly as downloaded, one subdirectory per
year (`vra/YYYY/VRA_*.csv`). Populated by `just fetch` (`airline-delays fetch`):
168 files, 2.17 GB, for 2000-2013, downloaded in about 17 minutes.
`manifest.json`, the only other file this directory tracks in git, records,
per file, the source URL, the retrieval date, the size and a sha256.

This directory is git-ignored (see `.gitignore`) except for this README and
`manifest.json`: the CSVs are regenerated locally from ANAC's servers, never
pulled from git and never committed. The records are redistributable with
attribution, "ANAC, Voo Regular Ativo (VRA), via dados.gov.br" (`DECISIONS.md`
ADR-0000).

`just fetch` checks every file it downloads against its entry in
`manifest.json`, which verifies, file by file, that a fresh download is the
series this repository was built from:

- **The file matches.** The manifest is not touched. When every file matches,
  `git status` is clean after the download.
- **The size or the sha256 differs.** The command prints what the manifest
  expects and what it found, keeps the entry, leaves the download beside the
  target as `VRA_*.csv.new`, which no later stage reads, goes on with the other
  files and exits with code 1.
- **The file has no entry.** It is recorded.
- **ANAC no longer lists a file the manifest has.** The command names it, keeps
  the entry and exits with code 1. No flag removes an entry: a listing that
  came back incomplete looks the same.

A file already on disk whose sha256 matches is skipped, listed or not, so a
rerun downloads only what is missing or altered here. `airline-delays fetch
--force` downloads everything again and checks it, which is how to ask whether
ANAC still serves the same files. `airline-delays fetch --update-manifest`
records a download that differs, on purpose. With `--raw-dir`, the manifest is
the one in that folder.

Processing reads this directory **year by year**, never two full raw scans at
once: see `CLAUDE.md`.
