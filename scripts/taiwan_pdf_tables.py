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

HEADER_MARKERS = ("編號", "成分名", "CAS No")


def page_count(pdf):
    info = subprocess.run(["pdfinfo", pdf], check=True, capture_output=True, text=True).stdout
    return int(re.search(r"Pages:\s+(\d+)", info).group(1))


def layout(segs):
    starts = Counter(x0 for _, x0, _ in segs)
    cols = sorted(x for x, n in starts.items() if n >= 3)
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
        for top, bottom in zip(ys, ys[1:]):
            band = [w for w in ws if top - 1 <= (w[1] + w[3]) / 2 <= bottom + 1]
            if not band:
                continue
            cells = {}
            for w in band:
                cells.setdefault(col_index((w[0] + w[2]) / 2, cols), []).append(w)
            texts = {i: cell_text(c) for i, c in cells.items()}
            if any(m in t for t in texts.values() for m in HEADER_MARKERS) and not re.fullmatch(r"\d+", texts.get(0, "")):
                continue
            serial = texts.get(0, "")
            m = re.fullmatch(r"(\d+)", serial)
            if m:
                rows.append({"n": int(m.group(1)), "page": page, "cols": len(cols), "cells": [texts]})
            elif rows:
                rows[-1]["cells"].append(texts)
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
