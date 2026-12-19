"""Read the ruled tables of Taiwan TFDA list PDFs into raw rows.

Usage: python3 -I scripts/taiwan_pdf_tables.py <pdf> <out.json>

Same method as china_stsc_tables.py: horizontal rules that cross the serial-number column split
rows, the left edges of rule segments give the columns, and words (pdftotext -bbox) go to the
cell they sit in. A band whose serial cell is empty continues the previous row (rows that run
onto the next page). Only the Python standard library is used.
"""

import json
import os
import re
import subprocess
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from china_stsc_tables import cell_text, col_index, segments, words  # noqa: E402



def page_count(pdf):
    info = subprocess.run(["pdfinfo", pdf], check=True, capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", info).group(1))


def cell_lines(ws):
    """Words of one cell → its printed lines, top to bottom (for cells that list one name a line)."""
    lines = []
    for w in sorted(ws, key=lambda w: (round(w[1] / 3), w[0])):
        if lines and abs(lines[-1][0] - w[1]) <= 3:
            lines[-1][1].append(w)
        else:
            lines.append([w[1], [w]])
    return [" ".join(w[4] for w in sorted(lw, key=lambda w: w[0])) for _, lw in lines]


def layout(segs):
    starts = Counter(x0 for _, x0, _ in segs)
    cols = sorted(x for x, n in starts.items() if n >= 2)  # a page can hold one tall row
    merged = []
    for x in cols:
        if not merged or x - merged[-1] > 6:
            merged.append(x)
    serial_left = merged[0]
    serial_right = min(x1 for _, x0, x1 in segs if abs(x0 - serial_left) < 3)
    ys = sorted({y for y, x0, x1 in segs if x0 <= serial_left + 3 and x1 >= serial_right - 3})
    return merged, ys


def read_rows(pdf, first=1, last=None):
    last = last or page_count(pdf)
    rows, tail = [], []
    for page in range(first, last + 1):
        segs = segments(pdf, page)
        ws = words(pdf, page)
        if not segs:
            tail.extend(w[4] for w in ws)
            continue
        cols, ys = layout(segs)
        # Some pages draw no rule above the first row or below the last one (a row that runs
        # across the page break): open a band for table text outside the rules. Page numbers
        # ("第N頁") and a lone footer number are not table text.
        table = [w for w in ws if w[0] >= cols[0] - 2 and not re.fullmatch(r"第\d+頁|-?\s*\d+\s*-?", w[4])
                 or (cols[0] - 2 <= w[0] < cols[1] and re.fullmatch(r"\d+", w[4]))]
        above = [w for w in table if w[3] < ys[0]]
        below = [w for w in table if w[1] > ys[-1]]
        if above:
            ys = [min(w[1] for w in above) - 2] + ys
        if below:
            ys = ys + [max(w[3] for w in below) + 2]
        for top, bottom in zip(ys, ys[1:]):
            band = [w for w in ws if top - 1 <= (w[1] + w[3]) / 2 <= bottom + 1]
            if not band:
                continue
            cells = {}
            for w in band:
                cells.setdefault(col_index((w[0] + w[2]) / 2, cols), []).append(w)
            texts = {i: cell_text(c) for i, c in cells.items()}
            lines = {i: cell_lines(c) for i, c in cells.items()}
            # Header row: "編號" in the serial column or "成分名" opening the name column (body text
            # can mention "編號31", so only those two cells count).
            if texts.get(0, "").startswith("編號") or texts.get(1, "").startswith("成分名"):
                continue
            serial = texts.get(0, "")
            m = re.fullmatch(r"(\d+)", serial)
            if m:
                rows.append({"n": int(m.group(1)), "page": page, "cols": len(cols), "cells": [texts], "lines": [lines]})
            elif rows:
                rows[-1]["cells"].append(texts)
                rows[-1]["lines"].append(lines)
        below = max(ys) if ys else 0
        tail.extend(w[4] for w in ws if w[1] > below + 2)
    return rows, " ".join(tail)


def main(pdf, out_path):
    rows, tail = read_rows(pdf)
    ns = [r["n"] for r in rows]
    gaps = [i for i in range(1, max(ns) + 1) if i not in ns]
    dups = [n for n, c in Counter(ns).items() if c > 1]
    print(f"{os.path.basename(pdf)}: {len(rows)} rows, serial 1–{max(ns)}, gaps {gaps}, duplicates {dups}")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"rows": rows, "tail": tail}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
