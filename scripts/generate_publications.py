#!/usr/bin/env python3
"""Generate the publications include from a BibTeX file."""
from __future__ import annotations

import argparse
import re
from html import escape
from pathlib import Path
from typing import Dict, Iterable, List, Tuple

ROOT = Path(__file__).resolve().parents[1]
BIB_PATH = ROOT / "publications.bib"
OUTPUT_PATH = ROOT / "_includes" / "publications.md"
PRIMARY_AUTHOR = "Ayush Sawarni"

LINK_FIELDS: List[Tuple[str, str]] = [
    ("pdf", "PDF"),
    ("slides", "Slides"),
    ("poster", "Poster"),
    ("talk", "Talk"),
    ("video", "Video"),
    ("code", "Code"),
    ("website", "Website"),
    ("doi", "DOI"),
]


def _load_bibtex() -> str:
    if not BIB_PATH.exists():
        raise SystemExit(f"BibTeX file not found: {BIB_PATH}")
    return BIB_PATH.read_text(encoding="utf-8")


def _split_entries(text: str) -> List[str]:
    entries: List[str] = []
    buffer = []
    depth = 0
    in_entry = False
    for char in text:
        if char == "@" and not in_entry:
            in_entry = True
            buffer = [char]
            depth = 0
            continue
        if in_entry:
            buffer.append(char)
            if char == "{" and (len(buffer) < 2 or buffer[-2] != "\\"):
                depth += 1
            elif char == "}" and (len(buffer) < 2 or buffer[-2] != "\\"):
                depth -= 1
                if depth <= 0:
                    entries.append("".join(buffer).strip())
                    in_entry = False
    return entries


def _parse_entry(entry: str) -> Dict[str, str]:
    match = re.match(r"@(?P<type>\w+)\s*\{(?P<key>[^,]+),", entry, re.DOTALL)
    if not match:
        raise ValueError(f"Invalid BibTeX entry: {entry}")
    entry_type = match.group("type").lower()
    body = entry[match.end():-1].strip()

    fields: Dict[str, str] = {"entrytype": entry_type, "key": match.group("key").strip()}

    # Simple field parser that expects `name = {value}` pairs.
    field_pattern = re.compile(r"(\w+)\s*=\s*\{", re.MULTILINE)
    pos = 0
    while True:
        field_match = field_pattern.search(body, pos)
        if not field_match:
            break
        name = field_match.group(1).lower()
        value_start = field_match.end()
        brace_depth = 1
        value_chars = []
        i = value_start
        while i < len(body) and brace_depth > 0:
            char = body[i]
            if char == "{" and (i == value_start or body[i - 1] != "\\"):
                brace_depth += 1
            elif char == "}" and body[i - 1] != "\\":
                brace_depth -= 1
                if brace_depth == 0:
                    i += 1
                    break
            value_chars.append(char)
            i += 1
        value = "".join(value_chars).strip()
        fields[name] = value
        pos = i
    return fields


def _normalize_author_name(name: str) -> str:
    """Return a consistently formatted author name.

    BibTeX allows author names to be written as "First Last" or
    "Last, First". The site expects "First Last" ordering so we
    normalise the name here. Any suffix that appears after the first
    comma (for example "Jr.") is preserved.
    """

    # Collapse repeated whitespace and trim the name.
    normalised = re.sub(r"\s+", " ", name.strip())
    if "," not in normalised:
        return normalised

    parts = [part.strip() for part in normalised.split(",")]
    if len(parts) < 2:
        return normalised

    last_name, first_names, *rest = parts
    if not first_names:
        return normalised

    reordered = f"{first_names} {last_name}".strip()
    if rest:
        suffix = ", ".join(segment for segment in rest if segment)
        if suffix:
            reordered = f"{reordered}, {suffix}"
    return reordered


def _format_authors(author_field: str, author_note: str | None) -> str:
    authors = [
        _normalize_author_name(name)
        for name in author_field.replace("\n", " ").split(" and ")
        if name.strip()
    ]
    formatted = []
    for name in authors:
        display = escape(name)
        if name.rstrip("*").casefold() == PRIMARY_AUTHOR.casefold():
            display = f"<strong>{display}</strong>"
        formatted.append(display)
    author_text = ", ".join(formatted)
    if author_note:
        author_text += f" {escape(author_note)}"
    return author_text


def _format_periodical(fields: Dict[str, str]) -> str:
    if fields.get("periodical"):
        return fields["periodical"]
    if fields["entrytype"] in {"mastersthesis", "phdthesis"}:
        label = "Master’s thesis" if fields["entrytype"] == "mastersthesis" else "PhD thesis"
        return label + (" · " + fields["school"] if fields.get("school") else "")
    return fields.get("booktitle") or fields.get("journal", "")


def _citation(fields: Dict[str, str]) -> str:
    """Keep presentation metadata and author markers out of copied citations."""
    lines = ["@" + fields["entrytype"] + "{" + fields["key"] + ","]
    for name in ("title", "author", "booktitle", "journal", "school", "volume",
                 "number", "pages", "year", "publisher", "doi", "eprint", "archiveprefix", "url"):
        value = fields.get(name, "")
        if not value or (name == "url" and not value.startswith(("http://", "https://"))):
            continue
        if name == "author":
            value = value.replace("*", "")
        lines.append(f"  {name} = {{{value}}},")
    return "\n".join(lines + ["}"])


def _render_entry(fields: Dict[str, str]) -> str:
    title = escape(fields.get("title", ""))
    url = fields.get("url") or fields.get("pdf")
    if url:
        title = f'<a href="{escape(url)}">{title}</a>'
    authors = _format_authors(fields.get("author", ""), fields.get("author_note"))
    venue = escape(_format_periodical(fields))
    if fields.get("year"):
        if venue:
            venue += "&nbsp;"
        venue += f'<time>{escape(fields["year"])}</time>'
    if fields.get("highlight"):
        venue += f' <strong class="highlight">{escape(fields["highlight"])}</strong>'

    key = escape(fields["key"])
    parts = [
        f'<li class="paper" id="{key}">',
        f'  <h3>{title}</h3>',
        f'  <div class="authors">{authors}</div>',
        f'  <div class="venue">{venue}</div>',
        '  <div class="actions">',
    ]
    for field, label in LINK_FIELDS:
        if fields.get(field):
            parts.append(f'    <a href="{escape(fields[field])}">{label}</a>')

    abstract = fields.get("abstract") or fields.get("summary")
    if abstract:
        label = "Abstract" if fields.get("abstract") else "Short abstract"
        text = escape(abstract)
        if not fields.get("abstract") and url:
            text += f' <a href="{escape(url)}">Full abstract ↗</a>'
        parts.extend([
            f'    <details name="{key}">',
            f'      <summary>{label}</summary>',
            f'      <div class="panel">{text}</div>',
            '    </details>',
        ])
    parts.extend([
        f'    <details name="{key}">',
        '      <summary>BibTeX</summary>',
        '      <div class="panel citation">',
        '        <button type="button" hidden aria-live="polite">Copy</button>',
        f'        <pre><code>{escape(_citation(fields))}</code></pre>',
        '      </div>',
        '    </details>',
        '  </div>',
        '</li>',
    ])
    return "\n".join(parts)


def _render(entries: Iterable[Dict[str, str]]) -> str:
    lines = [
        "<!-- Generated by scripts/generate_publications.py. Edit publications.bib instead. -->",
        '<h2 id="publications">Publications</h2>',
        '<ol class="publications">',
    ]
    lines.extend(_render_entry(paper) for paper in entries)
    lines.append("</ol>")
    return "\n".join(lines) + "\n"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="only verify that the generated include is up to date",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    text = _load_bibtex()
    entries = [_parse_entry(entry) for entry in _split_entries(text)]
    # Stable ordering keeps papers from the same year in bibliography order.
    entries.sort(key=lambda entry: entry.get("year", ""), reverse=True)

    content = _render(entries)

    if args.check:
        if not OUTPUT_PATH.exists():
            raise SystemExit(
                "Publications include does not exist. Run the generator to create it."
            )
        current = OUTPUT_PATH.read_text(encoding="utf-8")
        if current != content:
            raise SystemExit(
                "Publications include is out of date. Run the generator script to refresh it."
            )
        print("Publications include is up to date.")
        return

    OUTPUT_PATH.write_text(content, encoding="utf-8")
    print(f"Wrote {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
