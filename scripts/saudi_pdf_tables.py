#!/usr/bin/env python3
"""
Read the tables of SFDA's cosmetic ingredient list exports (the PDFs that SFDA's website generates
from its database: "SFDA Cosmetics Prohibited Ingredients - <date>.pdf" and the like).

Each page is a table with one header row (Reference Number, Chemical Name, CAS Number, ...). Cells
are vertically centred in their row and long cells wrap over several lines. pdftotext -bbox-layout
gives every text line with its position: a line belongs to the column whose header is nearest
horizontally; consecutive lines of one column with no gap between them form one cell; a cell belongs
to the row whose reference number is vertically nearest to the cell's middle.

read_table(pdf) returns (columns, rows): the header names, and per row {"ref", "page", "cells"} with
cells[i] the text of column i (lines joined with single spaces), exactly as printed.
Only the Python standard library and poppler's pdftotext are used.
"""
import html
import re
import subprocess

WORD_RE = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)</word>')
PAGE_RE = re.compile(r"<page [^>]*>(.*?)</page>", re.S)
REF_RE = re.compile(r"^\d+[a-z]?$")
# Header words of each column, in the order SFDA prints them.
HEADERS = [
    ("Reference Number", ("Reference", "ReferenceNumber")),
    ("Chemical Name", ("Chemical", "ChemicalName")),
    ("CI Number Common Name", ("CI",)),
    ("CAS Number", ("CAS", "CASNumber")),
    ("EC Number", ("EC", "ECNumber")),
    ("Product Type Body Parts", ("Product",)),
    ("Maximum %", ("Maximum",)),
    ("Other", ("Other",)),
    ("Conditions of Use and Warnings", ("Conditions",)),
]
HEADER_WORDS = {w for name, first in HEADERS for w in name.split() + list(first)} | {"INN", "INN/XAN", "Name"}
CELL_GAP = 1.5  # points between two lines of the same cell (rows are further apart)


def _words(page_xml):
    out = []
    for m in WORD_RE.finditer(page_xml):
        x0, y0, x1, y1 = (float(v) for v in m.group(1, 2, 3, 4))
        out.append({"x0": x0, "y0": y0, "x1": x1, "y1": y1, "text": html.unescape(m.group(5))})
    return out


def _lines(words):
    """Words of one column grouped into printed lines (same baseline), left to right."""
    lines = []
    for w in sorted(words, key=lambda w: (w["y0"], w["x0"])):
        if lines and abs(lines[-1]["y0"] - w["y0"]) < 1.0:
            ln = lines[-1]
            ln["words"].append(w)
            ln["x1"], ln["y1"] = max(ln["x1"], w["x1"]), max(ln["y1"], w["y1"])
        else:
            lines.append({**w, "words": [w]})
    for ln in lines:
        ln["text"] = " ".join(w["text"] for w in sorted(ln["words"], key=lambda w: w["x0"]))
    return lines


def read_table(pdf):
    xml = subprocess.run(["pdftotext", "-bbox-layout", pdf, "-"], check=True, capture_output=True, text=True).stdout
    columns, rows = None, []
    for pno, page in enumerate(PAGE_RE.findall(xml), start=1):
        words = _words(page)
        title = [w for w in words if w["y0"] < 30]  # "SFDA ... .pdf" and "1/70" above the table
        words = [w for w in words if w["y0"] >= 30]
        # The header row: two printed lines at most, above y 48 (the first table row starts lower).
        head_words = [w for w in words if w["y0"] < 48 and w["text"] in HEADER_WORDS]
        heads = []
        for name, first_words in HEADERS:
            hit = sorted((w for w in head_words if w["text"] in first_words), key=lambda w: w["y0"])
            if hit:
                h = hit[0]
                # The header's span: its first word and the next words of its name on the same line.
                span, x1 = name.split()[1:], h["x1"]
                for w in sorted((w for w in head_words if abs(w["y0"] - h["y0"]) < 1 and w["x0"] > h["x0"]),
                                key=lambda w: w["x0"]):
                    if not span or w["text"] != span[0] or w["x0"] - x1 > 15:
                        break
                    span, x1 = span[1:], w["x1"]
                heads.append((name, {"x0": h["x0"], "x1": x1}))
        if not heads or not title:
            raise SystemExit(f"{pdf} page {pno}: no header")
        names = [h[0] for h in heads]
        if columns is None:
            columns = names
        elif names != columns:
            raise SystemExit(f"{pdf} page {pno}: header {names} differs from {columns}")
        centres = [(h["x0"] + h["x1"]) / 2 for _, h in heads]
        body = [w for w in words if w not in head_words]

        def col(w):
            c = (w["x0"] + w["x1"]) / 2
            return min(range(len(centres)), key=lambda i: abs(centres[i] - c))

        by_col = {i: _lines([w for w in body if col(w) == i]) for i in range(len(centres))}
        refs = [ln for ln in by_col[0] if REF_RE.match(ln["text"])]
        if len(refs) != len(by_col[0]):
            raise SystemExit(f"{pdf} page {pno}: unexpected text in the reference column: "
                             f"{[ln['text'] for ln in by_col[0] if not REF_RE.match(ln['text'])]}")
        page_rows = [{"ref": r["text"], "page": pno, "mid": (r["y0"] + r["y1"]) / 2,
                      "cells": [[] for _ in centres]} for r in refs]
        if not page_rows:
            raise SystemExit(f"{pdf} page {pno}: no rows")
        for i in range(1, len(centres)):
            cells, cur = [], []
            for ln in by_col[i]:
                if cur and ln["y0"] - cur[-1]["y1"] > CELL_GAP:
                    cells.append(cur)
                    cur = []
                cur.append(ln)
            if cur:
                cells.append(cur)
            for cell in cells:
                # Cells are centred in their row: the row whose reference number lies inside the cell's
                # span, else the nearest one (a cell split by an empty line joins its row's other part).
                y0, y1 = cell[0]["y0"], cell[-1]["y1"]
                inside = [r for r in page_rows if y0 - 1 <= r["mid"] <= y1 + 1]
                if len(inside) > 1:
                    raise SystemExit(f"{pdf} page {pno}: a cell of column {columns[i]} spans rows "
                                     f"{[r['ref'] for r in inside]}: {[ln['text'] for ln in cell]}")
                row = inside[0] if inside else min(page_rows, key=lambda r: abs(r["mid"] - (y0 + y1) / 2))
                row["cells"][i] += [ln["text"] for ln in cell]
        for r in page_rows:
            rows.append({"ref": r["ref"], "page": pno, "cells": [r["ref"]] + [" ".join(c) for c in r["cells"][1:]],
                         "lines": r["cells"]})
    return columns, rows
