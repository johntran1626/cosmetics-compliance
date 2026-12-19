"""Read the ruled tables of the China STSC 2015 PDF (Tables 3–7) into raw rows.

Usage: python3 -I scripts/china_stsc_tables.py data/sources/china/stsc-2015.pdf <out.json>

Each table cell is drawn with its own line segments. Row boundaries are the horizontal rules
that cross the serial-number column; column boundaries are where those segments start.
Words (pdftotext -bbox) go to the cell they sit in. A band with no serial number continues
the previous row (rows that run onto the next page, or second substances in a row).
Only the Python standard library is used.
"""

import html
import json
import re
import subprocess
import sys
from collections import Counter

TABLES = {  # table number: (first page, last page) in the PDF (1-based)
    3: (106, 119),
    4: (120, 126),
    5: (127, 129),
    6: (130, 150),
    7: (151, 157),
}
WORD_RE = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
PAGE_RE = re.compile(r"<page [^>]*>(.*?)</page>", re.S)
PATH_RE = re.compile(r'<path[^>]*d="([^"]*)"')
NUM_RE = re.compile(r"-?[\d.]+")


def segments(pdf, page):
    svg = subprocess.run(["pdftocairo", "-svg", "-f", str(page), "-l", str(page), pdf, "-"],
                         check=True, capture_output=True, text=True).stdout
    out = []
    for d in PATH_RE.findall(svg.split("</defs>", 1)[-1]):
        nums = [float(x) for x in NUM_RE.findall(d)]
        xs, ys = nums[0::2], nums[1::2]
        if xs and ys and max(ys) - min(ys) < 1.5 and max(xs) - min(xs) > 15:
            out.append((round(min(ys), 1), round(min(xs), 1), round(max(xs), 1)))
    return out


def words(pdf, page):
    out = subprocess.run(["pdftotext", "-bbox", "-f", str(page), "-l", str(page), pdf, "-"],
                         check=True, capture_output=True, text=True).stdout
    page_xml = PAGE_RE.findall(out)[0]
    return [(float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), html.unescape(m.group(5)))
            for m in WORD_RE.finditer(page_xml)]


def layout(segs):
    """Column starts (left edges) and the serial column's row rules."""
    starts = Counter(x0 for _, x0, _ in segs)
    cols = sorted(x for x, n in starts.items() if n >= 3)
    merged = []
    for x in cols:
        if not merged or x - merged[-1] > 6:
            merged.append(x)
    serial_left = merged[0]
    serial_right = min(x1 for _, x0, x1 in segs if abs(x0 - serial_left) < 3)
    ys = sorted({y for y, x0, x1 in segs if x0 <= serial_left + 3 and x1 >= serial_right - 3})
    # Rules across the first name column split a row that lists several substances.
    name_left = merged[1]
    name_right = min(x1 for _, x0, x1 in segs if abs(x0 - name_left) < 3)
    name_ys = sorted({y for y, x0, x1 in segs if x0 <= name_left + 3 and x1 >= name_right - 3})
    return merged, ys, name_ys


def col_index(x_center, cols):
    idx = 0
    for i, start in enumerate(cols):
        if x_center >= start - 2:
            idx = i
    return idx


def cell_lines(ws):
    """Words of one cell → its lines top to bottom, words in a line joined by a space.

    A subscript or superscript ("C12", "TiO2", "NH3") sits a few points off the line: it belongs
    to the line whose box holds its vertical centre, and joins the word it touches without a space.
    """
    lines = []  # [top, bottom, words]
    for w in sorted(ws, key=lambda w: (w[1], w[0])):
        centre = (w[1] + w[3]) / 2
        for line in lines:
            if line[0] <= centre <= line[1] and abs(line[0] - w[1]) > 3:
                line[2].append(w)
                break
        else:
            if lines and abs(lines[-1][0] - w[1]) <= 3:
                lines[-1][2].append(w)
            else:
                lines.append([w[1], w[3], [w]])
    out = []
    for _, _, lw in sorted(lines, key=lambda l: l[0]):
        text = ""
        prev = None
        for w in sorted(lw, key=lambda w: w[0]):
            shifted = prev is not None and abs(prev[1] - w[1]) > 1 and w[0] - prev[2] < 0.5
            text = (text + w[4]) if shifted else (f"{text} {w[4]}" if text else w[4])
            prev = w
        out.append(text)
    return out


def cell_text(ws):
    """Words of one cell → text, lines top to bottom, joined without spaces between CJK."""
    out = ""
    for t in cell_lines(ws):
        if not out:
            out = t
        elif re.search(r"[一-鿿（(，、：:-]$", out) or re.match(r"^[一-鿿）)，、%]", t):
            out += t
        else:
            out += " " + t
    return re.sub(r"\s+", " ", out).strip()


def read_table(pdf, number):
    first, last = TABLES[number]
    rows = []
    for page in range(first, last + 1):
        segs = segments(pdf, page)
        if not segs:
            continue
        cols, ys, name_ys = layout(segs)
        ws = words(pdf, page)
        for top, bottom in zip(ys, ys[1:]):
            band = [w for w in ws if top - 1 <= (w[1] + w[3]) / 2 <= bottom + 1]
            if not band:
                continue
            cells = {}
            for w in band:
                cells.setdefault(col_index((w[0] + w[2]) / 2, cols), []).append(w)
            texts = {i: cell_text(c) for i, c in cells.items()}
            lines = {i: cell_lines(c) for i, c in cells.items()}
            cuts = [top] + [y for y in name_ys if top + 2 < y < bottom - 2] + [bottom]
            subrows = []
            for a, b in zip(cuts, cuts[1:]):
                sub = {}
                for w in band:
                    if a - 1 <= (w[1] + w[3]) / 2 <= b + 1:
                        sub.setdefault(col_index((w[0] + w[2]) / 2, cols), []).append(w)
                if sub:
                    subrows.append({i: cell_text(c) for i, c in sub.items()})
            texts["_sub"] = subrows if len(subrows) > 1 else []
            texts["_lines"] = lines  # each cell's printed lines, for verbatim source quotes
            serial = texts.get(0, "")
            if "序号" in serial or any(isinstance(t, str) and ("中文名称" in t or "物质名称" in t or "着色剂索引号" in t)
                                      for t in texts.values()):
                continue  # header band
            # Footnote markers like "(1)" sit in name cells; drop them later, keep text here.
            m = re.fullmatch(r"(\d+)", serial)
            if m:
                rows.append({"n": int(m.group(1)), "page": page, "cols": len(cols), "cells": [texts]})
            elif rows:
                rows[-1]["cells"].append(texts)
    return rows


def main(pdf, out_path):
    data = {}
    for number in TABLES:
        rows = read_table(pdf, number)
        ns = [r["n"] for r in rows]
        gaps = [i for i in range(1, max(ns) + 1) if i not in ns]
        dups = [n for n, c in Counter(ns).items() if c > 1]
        print(f"Table {number}: {len(rows)} rows, serial 1–{max(ns)}, gaps {gaps}, duplicates {dups}")
        data[number] = rows
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:3])
