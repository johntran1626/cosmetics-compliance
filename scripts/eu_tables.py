#!/usr/bin/env python3
"""
Read the annex tables of the consolidated EU Cosmetics Regulation (EUR-Lex XHTML).

Each top-level <table> becomes a list of rows; each row a list of cells, each cell a list of
its text lines (one per <p>/<br>). Tables nested inside a cell are flattened into that cell's
lines. rowspan/colspan are expanded, so every row of an annex has the same columns.
Consolidation markers (▼M12, ►C3, ◄) are removed. Only the Python standard library is used.
"""
import re
from html.parser import HTMLParser

MARK_RE = re.compile(r"[▼►◄]\s*(?:[MCAB]\d*\b)?")
BREAKS = {"p", "br", "div", "li"}


class _Parser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tables, self.depth, self.table, self.cell = [], 0, None, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "table":
            self.depth += 1
            if self.depth == 1:
                self.table = []
            elif self.cell is not None:
                self.cell["lines"].append("")
        elif self.depth == 1 and tag == "tr":
            self.table.append([])
        elif self.depth == 1 and tag in ("td", "th"):
            self.cell = {"lines": [""], "rowspan": int(a.get("rowspan", 1) or 1), "colspan": int(a.get("colspan", 1) or 1)}
        elif self.cell is not None and (tag in BREAKS or tag in ("tr", "td", "th")):
            self.cell["lines"].append("")

    def handle_endtag(self, tag):
        if tag == "table":
            if self.depth == 1 and self.table is not None:
                self.tables.append(self.table)
                self.table = None
            self.depth -= 1
        elif self.depth == 1 and tag in ("td", "th") and self.cell is not None:
            if self.table and self.table[-1] is not None:
                self.table[-1].append(self.cell)
            self.cell = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell["lines"][-1] += data


def _clean(lines):
    out = []
    for line in lines:
        t = re.sub(r"\s+", " ", MARK_RE.sub(" ", line)).strip()
        if t:
            out.append(t)
    return out


def _grid(table, ncols=None):
    """ncols caps the width: rowspans in the source sometimes run past their entry."""
    rows, pending = [], {}
    for raw in table:
        row, col, i = [], 0, 0
        while (i < len(raw) or col in pending) and (ncols is None or col < ncols):
            if col in pending:
                lines, left = pending[col]
                row.append(lines)
                if left > 1:
                    pending[col] = (lines, left - 1)
                else:
                    del pending[col]
                col += 1
                continue
            if i >= len(raw):
                break
            cell = raw[i]
            i += 1
            lines = _clean(cell["lines"])
            for _ in range(cell["colspan"]):
                # A wide cell over a column still spanned from above wins; the span ends there
                # (Annex V/36 "Moved or deleted" sits over V/35's spans, which must not reach V/37).
                pending.pop(col, None)
                row.append(lines)
                if cell["rowspan"] > 1:
                    pending[col] = (lines, cell["rowspan"] - 1)
                col += 1
        if ncols is not None:
            row = (row + [[] for _ in range(ncols)])[:ncols]
            for k in [k for k in pending if k >= ncols]:
                del pending[k]
        rows.append(row)
    return rows


def load_tables(path):
    parser = _Parser()
    with open(path, encoding="utf-8") as f:
        parser.feed(f.read())
    out = []
    for t in parser.tables:
        # Width = the header row's letter row (a, b, c...) when there is one.
        letters = next((r for r in t[:4] if r and all(re.fullmatch(r"[a-jA-J]", "".join(c["lines"]).strip() or "-") for c in r)), None)
        out.append(_grid(t, sum(c["colspan"] for c in letters) if letters else None))
    return out


def text(lines, sep=" "):
    return sep.join(lines).strip()
