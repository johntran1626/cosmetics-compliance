#!/usr/bin/env python3
"""
Read the annex tables of the Turkish Cosmetic Products Regulation (mevzuat.gov.tr 7.5.40405-Ek.docx).

The annexes are one Word document: each annex heading ("EK II", "Ek III", ...) is a paragraph,
followed by its table, which Word splits into many top-level tables at page breaks. load_annexes()
returns {"II": rows, "III": rows, ...}: the rows of all tables under one heading, in order. Each row
is a list of cells, each cell a list of its text lines (one per paragraph), the same shape
scripts/eu_tables.py gives for the EU annexes. Cells are taken as Word stores them (one per <w:tc>,
whatever its gridSpan): almost every row has exactly the annex's columns; the few that don't are
handled by the caller. A vertically merged cell's continuation rows are empty, as Word stores them.
Only the Python standard library is used.
"""
import html
import re
import zipfile

TOKEN_RE = re.compile(r"<w:tbl>|</w:tbl>|<w:p[ >].*?</w:p>|<w:p/>", re.S)
TEXT_RE = re.compile(r"<w:t(?: [^>]*)?>([^<]*)</w:t>|<w:tab/>")
HEADING_RE = re.compile(r"^\s*EK\s+(I/A|I/B|II|III|IV|V|VI|VII|VIII|IX)\s*$", re.I)


def para_text(xml):
    """A paragraph's text: its runs joined, tabs as spaces, whitespace collapsed."""
    parts = [m.group(1) if m.group(1) is not None else " " for m in TEXT_RE.finditer(xml)]
    return re.sub(r"\s+", " ", html.unescape("".join(parts))).strip()


def _cells(tr):
    """Top-level cells of one table row (nested tables are flattened into their cell)."""
    out, depth, start = [], 0, None
    for m in re.finditer(r"<w:tc>|</w:tc>", tr):
        if m.group(0) == "<w:tc>":
            if depth == 0:
                start = m.end()
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                out.append(tr[start:m.start()])
    return out


def _rows(tbl):
    rows = []
    for tr in re.findall(r"<w:tr[ >].*?</w:tr>", tbl, re.S):
        row = []
        for tc in _cells(tr):
            lines = [para_text(p) for p in re.findall(r"<w:p[ >].*?</w:p>", tc, re.S)]
            row.append([x for x in lines if x])
        rows.append(row)
    return rows


def load_annexes(path):
    """{annex: rows} for every annex heading followed by tables."""
    xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf-8")
    body = xml[xml.find("<w:body>"):]
    annexes, current, depth, start = {}, None, 0, None
    for m in TOKEN_RE.finditer(body):
        tok = m.group(0)
        if tok == "<w:tbl>":
            if depth == 0:
                start = m.start()
            depth += 1
        elif tok == "</w:tbl>":
            depth -= 1
            if depth == 0 and current:
                annexes.setdefault(current, []).extend(_rows(body[start:m.end()]))
        elif depth == 0:
            h = HEADING_RE.match(para_text(tok))
            if h:
                current = h.group(1).upper()
    return annexes


def text(lines, sep=" "):
    return sep.join(lines).strip()
