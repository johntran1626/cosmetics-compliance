"""Read the ruled tables of Taiwan TFDA list PDFs into raw rows.

Usage: python3 -I scripts/taiwan_pdf_tables.py <pdf> <out.json>

Same method as china_stsc_tables.py (its page readers are copied below): horizontal rules
that cross the serial-number column split rows, the left edges of rule segments give the columns, and words (pdftotext -bbox) go to the
cell they sit in. A band whose serial cell is empty continues the previous row (rows that run
onto the next page). Only the Python standard library is used.
"""

import html
import json
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter

# The page readers below were first shared with scripts/china_stsc_tables.py; they are kept here
# so that changes to the China reader cannot change the Taiwan cards.
WORD_RE = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
PAGE_RE = re.compile(r"<page [^>]*>(.*?)</page>", re.S)
PATH_RE = re.compile(r'<path[^>]*d="([^"]*)"')
NUM_RE = re.compile(r"-?[\d.]+")


def segments(pdf, page):
    """Horizontal rule segments of one page: (y, x0, x1)."""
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
    """Words of one page with their boxes: (x0, y0, x1, y1, text)."""
    out = subprocess.run(["pdftotext", "-bbox", "-f", str(page), "-l", str(page), pdf, "-"],
                         check=True, capture_output=True, text=True).stdout
    page_xml = PAGE_RE.findall(out)[0]
    return [(float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)), html.unescape(m.group(5)))
            for m in WORD_RE.finditer(page_xml)]


def col_index(x_center, cols):
    idx = 0
    for i, start in enumerate(cols):
        if x_center >= start - 2:
            idx = i
    return idx


def cell_text(ws):
    """Words of one cell → text, lines top to bottom, joined without spaces between CJK."""
    lines = []
    for w in sorted(ws, key=lambda w: (round(w[1] / 3), w[0])):
        if lines and abs(lines[-1][0] - w[1]) <= 3:
            lines[-1][1].append(w)
        else:
            lines.append([w[1], [w]])
    out = ""
    for _, lw in lines:
        t = " ".join(w[4] for w in sorted(lw, key=lambda w: w[0]))
        if not out:
            out = t
        elif re.search(r"[一-鿿（(，、：:-]$", out) or re.match(r"^[一-鿿）)，、%]", t):
            out += t
        else:
            out += " " + t
    return re.sub(r"\s+", " ", out).strip()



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


# ---------------------------------------------------------------------------------------------
# Provenance helpers for the rule contract (src/lib/evals/contract/). Quotes must be found in the
# list's own PDF read with pdftotext -raw (whitespace ignored, as the Taiwan provenance tests in
# src/lib/evals/run.test.ts read it); names must be in the saved sources as the contract reads
# them (pdftotext -layout and -raw, .txt, .html; case, whitespace and hyphens ignored).

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAIWAN_SOURCES = ["data/sources/taiwan"]
# Names taken over by the CAS bridge come from these official lists (the ASEAN Annexes and
# China's STSC 2015, which the bridged ASEAN and China cards are built from).
BRIDGE_SOURCES = ["data/sources/asean/annexes-2026-06.pdf", "data/sources/china/stsc-2015.pdf"]


def _pdftotext(pdf, mode):
    out = subprocess.run(["pdftotext", mode, pdf, "-"], check=True, capture_output=True).stdout.decode("utf-8")
    return out.replace("\uf061", "α").replace("\uf062", "β")


def flat(text):
    """Whitespace-free NFKC text, as the Taiwan provenance tests compare quotes."""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", text))


_RAW = {}


def raw_flat(pdf):
    """Flat pdftotext -raw text of one list PDF (repo-relative or absolute path)."""
    path = pdf if os.path.isabs(pdf) else os.path.join(ROOT_DIR, pdf)
    if path not in _RAW:
        _RAW[path] = flat(_pdftotext(path, "-raw"))
    return _RAW[path]


def contract_norm(text):
    """The contract's norm(): NFKC, lower case, quotes folded, hyphens, controls and spaces dropped."""
    t = unicodedata.normalize("NFKC", text).lower()
    t = re.sub(r"[\u2018\u2019\u02bc\u2032]", "'", t)
    t = re.sub(r"[\u201c\u201d\u2033]", '"', t)
    t = re.sub(r"[-\u2010\u2011\u2012\u2013\u2014\u2015\u2212]", "", t)
    t = re.sub(r"[\u0000-\u001f\u007f\u00ad\u200b-\u200d\ufeff]", "", t)
    return re.sub(r"\s+", "", t)


def _strip_tags(t):
    t = re.sub(r"<[^>]+>", " ", t)
    for a, b in (("&nbsp;", " "), ("&lt;", "<"), ("&gt;", ">"), ("&quot;", '"'), ("&#39;", "'"), ("&apos;", "'")):
        t = t.replace(a, b)
    t = re.sub(r"&#x([0-9a-fA-F]+);", lambda m: chr(int(m.group(1), 16)), t)
    t = re.sub(r"&#(\d+);", lambda m: chr(int(m.group(1))), t)
    return t.replace("&amp;", "&")


def _files(p):
    path = os.path.join(ROOT_DIR, p)
    if os.path.isfile(path):
        return [path]
    out = []
    for d, _, fs in os.walk(path):
        out += [os.path.join(d, f) for f in fs]
    return sorted(out)


class SourceNames:
    """The saved sources as the contract's NAMES_IN_SOURCE check reads them."""

    def __init__(self, sources):
        parts = []
        for f in (x for s in sources for x in _files(s)):
            ext = os.path.splitext(f)[1].lower()
            if ext in (".txt", ".md"):
                t = open(f, encoding="utf-8").read()
            elif ext in (".html", ".htm", ".xml", ".xhtml"):
                t = _strip_tags(open(f, encoding="utf-8").read())
            elif ext == ".pdf":
                t = _pdftotext(f, "-layout") + "\n" + _pdftotext(f, "-raw")
            else:
                continue
            parts.append(contract_norm(t))
        self.text = "\u0001".join(parts)

    def has(self, name):
        n = contract_norm(name)
        return bool(n) and n in self.text


def printed_names(names, index, keep=()):
    """Split names into (printed in the sources, not printed). Names in `keep` always stay."""
    kept = {n for n in names if n in keep or index.has(n)}
    return kept, set(names) - kept


_UNIT = r"\s*(?:%|％|percent|per\s*cent|ppm|mg/kg|g/100\s*g|w/w|w/v|g\b|pct)"


def _spellings(value):
    out = {repr(value) if value != int(value) else str(int(value))}
    out.add(str(value))
    for d in range(1, 7):
        s = f"{value:.{d}f}"
        if float(s) == value:
            out.add(s)
    for s in list(out):
        out.add(s.replace(".", ","))
        if s.startswith("0."):
            out.add(s[1:])
    return out


def states_limit(text, pct):
    """Python port of the contract's statesLimit(): the value with a unit next to it."""
    t = unicodedata.normalize("NFKC", text)
    for n in _spellings(pct):
        if re.search(r"(?<![\d.,])" + re.escape(n) + r"(?!\d)" + _UNIT, t, re.I):
            return True
    ppm = round(pct * 10000, 6)
    return any(re.search(r"(?<![\d.,])" + re.escape(n) + r"(?!\d)\s*(?:ppm|mg/kg|parts per million)", t, re.I)
               for n in _spellings(ppm))


def printed_aliases(card, index, dropped):
    """Keep the card's aliases that are printed in the sources; record the rest in `dropped`
    (card id, name). The target is the list's own text and is reported if it is not found."""
    kept, gone = printed_names(card.get("aliases", []), index)
    if len(kept) != len(card.get("aliases", [])):
        card["aliases"] = [a for a in card["aliases"] if a in kept]
    dropped.extend((card["id"], n) for n in sorted(gone, key=lambda x: (x.lower(), x)))
    if not index.has(card["target"]):
        dropped.append((card["id"], f"TARGET NOT IN SOURCE: {card['target']}"))


def limit_quotes(row_lines, pcts, source_flat, cols=(4, 5, 6)):
    """Short verbatim quotes that state each limit: for every band of the row, the line of the
    limit column (5) with the product-type line (4) printed beside it when the PDF text keeps
    them together, else the limit line alone, else the whole limit cell, else a condition line.
    Returns (quotes, pcts not found)."""
    cands = []
    for band in row_lines:
        types, lims = band.get(cols[0], []), band.get(cols[1], [])
        for i, line in enumerate(lims):
            if i < len(types):
                cands.append(f"{types[i]} {line}")
            cands.append(line)
        if lims:
            cands.append(" ".join(lims))
        for k in cols[2:]:
            cands += band.get(k, [])
        # Last resort: a line cut before a subscript printed on its own line ("6% (以 NH" + "3 計)").
        for line in lims:
            words = line.split()
            cands += [" ".join(words[:i]) for i in range(len(words) - 1, 0, -1)]
    quotes, missing = [], []
    for p in pcts:
        if any(states_limit(q, p) for q in quotes):
            continue
        hit = next((c for c in cands if states_limit(c, p) and flat(c) in source_flat), None)
        if hit is None:
            missing.append(p)
        else:
            quotes.append(hit)
    return quotes, missing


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
