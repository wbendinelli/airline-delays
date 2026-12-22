#!/usr/bin/env python
"""Every number in the entry pages is a value of `reports/summary.json`.

Numeric tokens are read from the prose of the entry pages (fenced code and
inline code are skipped, as are URLs); each must equal, in one of the accepted
renderings, a numeric leaf of `reports/summary.json`, or sit on a line that
marks an outside document ("(article, Table 1)", "documento externo"), or be
listed in `docs/editorial/number-allowlist.txt` with a reason. Years, DOIs,
versions, ADR, table, chapter, list-item and footnote numbers, and the levels a
legend gives its stars, are not measurements and are skipped.

Equal to *any* leaf is a weak test: the file holds hundreds of numbers, so most small
integers are in it somewhere. `docs/editorial/number-keys.toml` closes that, section by
section: it maps a page and a heading (H1 to H3) to the key prefixes of the summary its
numbers may come from. In a mapped section a number passes only as a value under one of
those prefixes, or by the exemptions above. A section with no entry keeps the pooled test,
and the run prints how many there are.

Usage::

    uv run python scripts/check_prose_numbers.py            # the entry pages
    uv run python scripts/check_prose_numbers.py README.md  # one file
"""

from __future__ import annotations

import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMMARY = ROOT / "reports" / "summary.json"
ALLOWLIST = ROOT / "docs" / "editorial" / "number-allowlist.txt"
NUMBER_KEYS = ROOT / "docs" / "editorial" / "number-keys.toml"
ENTRY_PAGES = [
    "README.md",
    "README.pt-BR.md",
    "docs/README.md",
    "data/README.md",
    "CONTRIBUTING.md",
    "docs/study/00-overview.md",
]

FENCE_RE = re.compile(r"```.*?```", re.DOTALL)
HEADING_RE = re.compile(r"^#{1,3}\s+(.+?)\s*#*$")
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
URL_RE = re.compile(r"https?://\S+|doi\.org/\S+|10\.\d{4,}/\S+")
BADGE_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.DOTALL)
LIST_MARKER_RE = re.compile(r"^\s*\d+\.\s")
#: "chapters 1 to 4", "Sections 2, 4 and 5", and a link whose label is a chapter number: "[5](05-...)".
REFERENCE_RE = re.compile(
    r"\b(?:chapters?|sections?|cap[ií]tulos?)\s+\d+(?:(?:,\s*|\s+(?:and|to|e|a)\s+)\d+)*\b"
    r"|\[\d+\](?=\()",
    re.IGNORECASE,
)
NUMBER_RE = re.compile(r"(?<![\w.,/-])[+-]?\d[\d.,]*(?:%|)")
OUTSIDE_RE = re.compile(
    r"\(article,|\(artigo,|documento externo|outside document|Table 1\b|Tabela 1\b|monografia",
    re.IGNORECASE,
)
SKIP_RE = re.compile(
    r"^(19\d\d|20\d\d|200\d\d\d|201\d\d\d|\d{4}-\d{2}(-\d{2})?|[0-3]?\d\.[01]?\d\.\d{2,4}|0\.\d+\.\d+|\d+\.\d+\.\d+)$"
)


def _renderings(value: float, *, share_like: bool = False) -> set[str]:
    """The strings a prose token may take for one numeric leaf (signs are compared apart).

    Integers render plain and with thousands separators in both languages; floats
    with 0-4 decimals in both languages; a share-like leaf (0-1, under a key that
    names a share, rate or percentage) also as a percentage.
    """
    out: set[str] = set()
    if isinstance(value, bool):
        return out
    value = abs(value)
    if isinstance(value, int):
        text = f"{value:,}"
        out.update({str(value), text, text.replace(",", "."), str(value) + "%", text + "%"})
        return out
    for digits in range(5):
        text = f"{value:,.{digits}f}"
        pt = text.replace(",", "@").replace(".", ",").replace("@", ".")
        out.update({text, pt, text + "%", pt + "%"})
    if share_like and 0 <= value <= 1:
        for digits in range(3):
            pct = f"{100 * value:.{digits}f}"
            out.update({pct, pct.replace(".", ","), pct + "%", pct.replace(".", ",") + "%"})
    return out


SHARE_KEYS = ("share", "rate", "pct", "excess", "linked")


def _leaves(node, path: str = "") -> list[tuple[str, float | int]]:
    if isinstance(node, dict):
        return [leaf for key, value in node.items() for leaf in _leaves(value, f"{path}.{key}")]
    if isinstance(node, list):
        return [leaf for value in node for leaf in _leaves(value, path)]
    if isinstance(node, int | float) and not isinstance(node, bool):
        return [(path, node)]
    return []


def summary_leaves() -> dict[str, set[str]]:
    """Every key of the summary with a number under it, and the strings that number may take."""
    summary = json.loads(SUMMARY.read_text(encoding="utf-8"))
    summary.pop("meta", None)
    leaves: dict[str, set[str]] = {}
    for path, leaf in _leaves(summary):
        share_like = any(key in path.lower() for key in SHARE_KEYS)
        leaves.setdefault(path.lstrip("."), set()).update(_renderings(leaf, share_like=share_like))
    return leaves


def under(key: str, prefixes: list[str]) -> bool:
    """`estimation.` and `estimation` both cover `estimation.totals`; neither covers `estimations`."""
    return any(f"{key}.".startswith(f"{prefix.rstrip('.')}.") for prefix in prefixes)


def number_keys() -> dict[str, dict[str, list[str]]]:
    """`docs/editorial/number-keys.toml`: page -> heading -> key prefixes."""
    return tomllib.loads(NUMBER_KEYS.read_text(encoding="utf-8")) if NUMBER_KEYS.exists() else {}


def allowlist() -> set[str]:
    if not ALLOWLIST.exists():
        return set()
    entries = set()
    for line in ALLOWLIST.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            entries.add(line.split()[0])
    return entries


def prose_lines(text: str) -> list[tuple[int, str]]:
    """The prose of a Markdown file: code, URLs, badges, comments, list and chapter numbers blanked."""
    text = FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    text = HTML_COMMENT_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    lines = []
    for number, line in enumerate(text.splitlines(), start=1):
        line = BADGE_RE.sub(" ", line)
        line = INLINE_CODE_RE.sub(" ", line)
        line = URL_RE.sub(" ", line)
        line = REFERENCE_RE.sub(" ", LIST_MARKER_RE.sub(" ", line))
        lines.append((number, line))
    return lines


def sections(text: str) -> list[tuple[int, str]]:
    """(line, heading) of every H1 to H3 outside a fence, as typed, without the hashes."""
    text = FENCE_RE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
    found = []
    for number, line in enumerate(text.splitlines(), start=1):
        if match := HEADING_RE.match(line):
            found.append((number, match.group(1)))
    return found


def map_problems(
    page: str, text: str, keys: dict[str, list[str]], leaves: dict[str, set[str]]
) -> list[str]:
    """Entries of the map that point at a heading or at a key that no longer exists."""
    headings = {heading for _, heading in sections(text)}
    where = "docs/editorial/number-keys.toml"
    problems = [
        f"{where}: {page} has no section {heading!r}; its sections are {sorted(headings)}"
        for heading in keys
        if heading not in headings
    ]
    for heading, prefixes in keys.items():
        problems += [
            f"{where}: {page}, section {heading!r}: no number of reports/summary.json is under {p!r}"
            for p in prefixes
            if not any(under(key, [p]) for key in leaves)
        ]
    return problems


def _exempt(line: str, match: re.Match[str], token: str) -> bool:
    """A year, a version, a table number, a multiplier, the level a star stands for, the 2 of 2SGMM."""
    if not token or SKIP_RE.match(token):
        return True
    if token == "2" and line[match.end() :].startswith("SGMM"):
        return True
    if re.search(
        r"(ADR-|Table |Tabela |Tables |Tabelas |M|§|col\.? |column |coluna |\(|Section |Seção |Python |v|\\\* ?)$",
        line[: match.start()],
    ):
        return True
    return (
        re.search(r"^\s*(-\d|x\b|×)", line[match.end() :]) is not None
        and token.isdigit()
        and len(token) <= 2
    )


def _elsewhere(token: str, leaves: dict[str, set[str]], limit: int = 6) -> str:
    """The keys that do hold the number, for whoever has to fix the page or the map."""
    keys = [key for key, values in leaves.items() if token in values]
    if not keys:
        return "no key of reports/summary.json holds it"
    more = f" and {len(keys) - limit} more" if len(keys) > limit else ""
    return f"reports/summary.json holds it at {', '.join(keys[:limit])}{more}"


def check_file(
    path: Path,
    leaves: dict[str, set[str]],
    allowed: set[str],
    keys: dict[str, list[str]] | None = None,
) -> list[str]:
    """The unexplained numbers of one page; `keys` is the page's part of the map."""
    keys = keys or {}
    page = path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.name
    text = path.read_text(encoding="utf-8")
    pooled = set().union(*leaves.values())
    starts = dict(sections(text))
    problems = map_problems(page, text, keys, leaves)
    section, accepted = "", pooled
    for number, line in prose_lines(text):
        if number in starts:
            section = starts[number]
            accepted = pooled
            if section in keys:
                inside = [leaves[key] for key in leaves if under(key, keys[section])]
                accepted = set().union(*inside)
        if OUTSIDE_RE.search(line):
            continue
        for match in NUMBER_RE.finditer(line):
            token = match.group(0).strip("+-").rstrip(".,")
            if _exempt(line, match, token) or token in accepted or token in allowed:
                continue
            reason = (
                f"is not a value under {keys[section]}; {_elsewhere(token, leaves)}"
                if section in keys
                else "is not a value of reports/summary.json"
            )
            problems.append(f"{page}:{number}: section {section!r}: {token!r} {reason}")
    return problems


def main(argv: list[str] | None = None) -> int:
    files = [ROOT / arg for arg in (argv or sys.argv[1:])] or [
        ROOT / name for name in ENTRY_PAGES if (ROOT / name).exists()
    ]
    leaves, allowed, keys = summary_leaves(), allowlist(), number_keys()
    problems: list[str] = [
        f"docs/editorial/number-keys.toml: {page} does not exist"
        for page in keys
        if not (ROOT / page).exists()
    ]
    total, unmapped = 0, {}
    for path in files:
        page = path.relative_to(ROOT).as_posix()
        mapped = keys.get(page, {})
        problems += check_file(path, leaves, allowed, mapped)
        headings = [heading for _, heading in sections(path.read_text(encoding="utf-8"))]
        total += len(headings)
        if missing := sum(heading not in mapped for heading in headings):
            unmapped[page] = missing
    for problem in problems:
        print(problem)
    where = ", ".join(f"{page} {count}" for page, count in unmapped.items())
    print(
        f"check_prose_numbers: {sum(unmapped.values())} of {total} section(s) not in "
        f"docs/editorial/number-keys.toml, where any value of the summary passes"
        + (f" ({where})" if where else "")
    )
    print(f"check_prose_numbers: {len(files)} file(s), {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":  # pragma: no cover - CLI entry point
    raise SystemExit(main())
