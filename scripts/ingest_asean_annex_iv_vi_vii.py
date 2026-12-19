#!/usr/bin/env python3
"""
Parse ASEAN Cosmetic Directive Annex IV (colouring agents), VI (preservatives) and
VII (UV filters) into rule cards.

Usage: python3 -I scripts/ingest_asean_annex_iv_vi_vii.py <annexes.pdf> <out_dir>
Writes <out_dir>/annex-iv.json, annex-vi.json, annex-vii.json and annex-iv-vi-vii-review.md.

Cells come from the table rules drawn in the PDF (read with `pdftocairo -svg`) and the
words inside them (read with `pdftotext -bbox`): vertical rules give the columns, and in
Annexes IV and VII the horizontal rules give the rows. Annex VI rows are not ruled, so a
row starts at each reference number (its rows are top-aligned).

Structured limits are kept only when they are safe:
- a plain percentage (or several labelled a), b)... plain percentages) is an upper bound
  in every product, so the highest one becomes a cap: above it is FAIL;
- "Rinse-off products only" scopes the cap to rinse-off products;
- an entry whose limit depends on purpose gets no structured limit (WARN with the text):
  Annex VI entries marked (+) or footnoted "For non-preservative usage see Annex III",
  and UV filters that are also colouring agents (zinc oxide, titanium dioxide).
Only the Python standard library is used.
"""
import html
import json
import os
import re
import subprocess
import sys
from datetime import date

SOURCE_URL = "https://go.gov.sg/annexes-of-the-asean-cosmetic-directive"
CITE = "ASEAN Cosmetic Directive Annex"
TODAY = date.today().isoformat()

WORD_RE = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>'
)
PAGE_RE = re.compile(r"<page [^>]*>(.*?)</page>", re.S)
RECT_RE = re.compile(
    r'<path fill-rule="evenodd"[^>]*d="M ([\d.]+) ([\d.]+) L ([\d.]+) ([\d.]+) '
    r'L ([\d.]+) ([\d.]+) L ([\d.]+) ([\d.]+) Z'
)
REF_RE = re.compile(r"^A?\d+[a-z]?$")


# ---------------------------------------------------------------- PDF reading

def page_words(pdf, first, last):
    out = subprocess.run(["pdftotext", "-bbox", "-f", str(first), "-l", str(last), pdf, "-"],
                         check=True, capture_output=True, text=True).stdout
    pages = {}
    for page_no, page in enumerate(PAGE_RE.findall(out), start=first):
        words = [
            {"x0": float(m.group(1)), "y0": float(m.group(2)), "x1": float(m.group(3)),
             "y1": float(m.group(4)), "text": html.unescape(m.group(5)), "page": page_no}
            for m in WORD_RE.finditer(page)
        ]
        # Pages are portrait or landscape: the footer starts at its own "Version No.:" line.
        footer = min((w["y0"] for w in words if w["text"] == "Version"), default=float("inf"))
        pages[page_no] = [w for w in words if w["y0"] < footer - 1]
    return pages


def page_rules(pdf, page):
    """(vertical x positions, horizontal rules as (x0, x1, y)) drawn on one page."""
    svg = subprocess.run(["pdftocairo", "-svg", "-f", str(page), "-l", str(page), pdf, "-"],
                         check=True, capture_output=True, text=True).stdout
    body = svg.split("</defs>", 1)[-1]
    verticals, horizontals = [], []
    for m in RECT_RE.finditer(body):
        xs = [float(m.group(i)) for i in (1, 3, 5, 7)]
        ys = [float(m.group(i)) for i in (2, 4, 6, 8)]
        w, h = max(xs) - min(xs), max(ys) - min(ys)
        if w < 1.5 and h > 5:
            verticals.append(min(xs))
        elif h < 1.5 and w > 20:
            horizontals.append((min(xs), max(xs), min(ys)))
    xs = []
    for x in sorted(verticals):
        if not xs or x - xs[-1] > 2:
            xs.append(x)
    return xs, horizontals


def column_index(x_center, xs):
    for i in range(len(xs) - 1):
        if xs[i] - 1 <= x_center < xs[i + 1] + 1:
            return i
    return None


def group_lines(words):
    lines = []
    for w in sorted(words, key=lambda w: (w["page"], w["y0"], w["x0"])):
        if lines and lines[-1]["page"] == w["page"] and abs(lines[-1]["y0"] - w["y0"]) <= 3:
            lines[-1]["words"].append(w)
        else:
            lines.append({"page": w["page"], "y0": w["y0"], "words": [w]})
    for line in lines:
        line["words"].sort(key=lambda w: w["x0"])
        line["text"] = " ".join(w["text"] for w in line["words"])
    return lines


def join_text(lines):
    text = ""
    for line in lines:
        t = line["text"].strip()
        if not t:
            continue
        text = text + t if (text.endswith("-") and not text.endswith(" -")) or not text else f"{text} {t}"
    return re.sub(r"\s+", " ", text).strip()


def cell_text(words):
    return join_text(group_lines(words))


def ruled_rows(pdf, first, last, ncols):
    """Rows between horizontal rules that cross column 0; a row with no ref continues the last."""
    pages = page_words(pdf, first, last)
    rows = []
    for page in range(first, last + 1):
        xs, horizontals = page_rules(pdf, page)
        if len(xs) < ncols + 1:
            continue  # no table on this page (e.g. a preamble)
        xs = xs[: ncols + 1]  # a stray rule right of the table (page 263) is not a column
        ys = sorted({round(y, 1) for x0, x1, y in horizontals if x0 <= xs[0] + 3 and x1 >= xs[1] - 3})
        for top, bottom in zip(ys, ys[1:]):
            cells = [[] for _ in range(ncols)]
            for w in pages[page]:
                yc = (w["y0"] + w["y1"]) / 2
                if top < yc < bottom:
                    col = column_index((w["x0"] + w["x1"]) / 2, xs)
                    if col is not None and col < ncols:
                        cells[col].append(w)
            texts = [cell_text(c) for c in cells]
            if (not any(cells) or re.search(r"(?i)^(reference|colour index)", texts[0])
                    or all(t in "abcde" and len(t) <= 1 for t in texts)):
                continue  # empty, or the column header / column letters repeated on each page
            rows.append({"page": page, "cells": cells})
    return rows


# ---------------------------------------------------------------- shared name/limit helpers

CAS_RE = re.compile(r"\d{2,7}-\d{2}-\d")
CAS_MENTION_RE = re.compile(r"(?i)\(?\s*CAS\s*(?:No\.?)?\s*:?\s*[\d\-–/,\s]*\d\s*\)?|\(\s*\d{2,7}-\d{2}-\d\s*\)")
FOOTNOTE_RE = re.compile(r"\(\s*(\+|\*+|\d{1,2})\s*\)")
NAME_MARKERS_RE = re.compile(r"\((INN|INCI|IUPAC|ISO)\)", re.I)


def cas_numbers(text):
    return sorted(set(CAS_RE.findall(re.sub(r"(\d)-\s+(\d)", r"\1-\2", text))))


CONTINUES_RE = re.compile(r"(?i)(\b(and|or|of|with|its|their|in|on|for|to)|[-,(\[{])$")


GENERIC_WORDS = {"sodium", "potassium", "calcium", "magnesium", "ammonium", "zinc", "piroctone", "olamine"}


def clean_piece(piece):
    piece = re.sub(r"\s+", " ", piece).strip(" ,.’'“”\"")
    piece = re.sub(r"^(and|or)\s+", "", piece).strip()
    piece = re.sub(r"\s*\(and\)$", "", piece).strip()
    if piece.endswith(")") and piece.count(")") > piece.count("("):
        piece = piece[:-1].strip()
    if piece.lower() in GENERIC_WORDS:
        return None
    if (len(piece) < 3 or re.search(r"(?i)entry (deleted|moved)|intentionally blank", piece)
            or re.match(r"(?i)(and )?(its|their)\b", piece)  # "its sodium salt": not a name on its own
            or piece.endswith("-") or len(piece) <= 4 and " " not in piece):
        return None
    return piece


def normalise_name_text(text):
    text = re.sub(r"(\d)-\s+(\d)", r"\1-\2", text)
    text = re.sub(r"\)\s*\d{1,2}\s+(?=[A-Z])", ") | ", text)  # superscript footnote between two names
    text = CAS_MENTION_RE.sub(" | ", text)
    text = FOOTNOTE_RE.sub(" ", text)
    text = re.sub(r"\(\s*\)", " ", text)
    text = NAME_MARKERS_RE.sub(" | ", text)
    text = re.sub(r"(?i)INCI Name\s*:", " | ", text)
    return re.sub(r"(?<=\s)\d(?=\s)", " ", f" {text} ")


def split_names(lines):
    """
    Column b lines -> (names, footnote markers). Explicit separators (/ ; : CAS numbers,
    (INN)/(INCI)) always split. A new line also starts a new name when it begins with a
    capital and the line before does not end mid-name ("and", "-", "(", ","...); the
    joined reading is kept too, but a one-word line on its own is not a name.
    CAS numbers are dropped.
    """
    raw = join_text(lines)
    footnotes = FOOTNOTE_RE.findall(raw)
    names = []

    def add(piece):
        piece = clean_piece(piece)
        if piece and piece not in names:
            names.append(piece)

    # Line-aware reading first: it gives the cleanest primary name.
    units, prev = [], ""
    for line in lines:
        t = line["text"].strip()
        short_tail = bool(re.fullmatch(r"[A-Z][a-z]+( \(nano\))?", t))  # "Piperazine (nano)" ends the name above
        if units and t[:1].isupper() and prev and not CONTINUES_RE.search(prev) and not short_tail:
            units.append(t)
        elif units:
            units[-1] = units[-1] + t if units[-1].endswith("-") else f"{units[-1]} {t}"
        else:
            units.append(t)
        prev = t
    for unit in units:
        for piece in re.split(r"[|/;:]", normalise_name_text(unit)):
            add(piece)
    for piece in re.split(r"[|/;:]", normalise_name_text(raw)):
        add(piece)
    return names, footnotes


def expand_aliases(names):
    out = []

    def add(n):
        n = clean_piece(n)
        if n and n not in out:
            out.append(n)

    for n in names:
        add(n)
        add(re.sub(r"(?i)\s+and (its|their) .*$", "", n))  # "X and its salts" -> "X"
        m = re.match(r"^(.*?)\s+\(([^()]+)\)\s*$", n)  # "Long name (Short name)"; "Poly(...)" is one name
        if m and not re.fullmatch(r"(?i)nano", m.group(2)):  # "X (nano)" is not the same entry as "X"
            add(m.group(1))
            if re.search(r"[A-Za-z]{3}", m.group(2)):
                add(m.group(2))
        m = re.match(r"^(.*?)\s+\(([^()]+)\)\s+(and (its|their) .*)$", n)  # "X (Y) and its salts"
        if m:
            add(m.group(1))
            add(m.group(2))
    return out


QUALIFIER_RE = re.compile(r"(?i)\(?\s*(?:as |of |expressed as )acid\s*\)?|\(\s*acid\s*\)|(?<=%)\s*\(\s*\d\s*\)")
PLAIN_PART_RE = re.compile(r"^(?:\(?[a-h]\)\s*)?(?:[A-Za-z][A-Za-z ,\-]*[;:]\s*)?(\d+(?:[.,]\d+)?)\s*%$")


def cap_limit(c_text):
    """Highest percentage when column c holds only percentages (optionally labelled or scoped); else None."""
    if not c_text:
        return None
    t = QUALIFIER_RE.sub(" ", c_text)
    parts = [p.strip() for p in re.split(r"(?<=%)", t) if p.strip()]
    pcts = []
    for p in parts:
        m = PLAIN_PART_RE.match(p)
        if not m:
            return None
        pcts.append(float(m.group(1).replace(",", ".")))
    return max(pcts) if pcts else None


RINSE_ONLY_RE = re.compile(
    r"(?i)^(rinse[- ]off products( only)?|only for rinse[- ]off products|rinse[- ]off products only)\b\.?"
)


# ---------------------------------------------------------------- source checks (rule contract)

# Names whose parsed text is not what the source prints (checked against the PDF on every run).
PRINTED_NAMES = {
    # The lone "1" was taken for a footnote marker and dropped.
    "VI/1a": "Salts of benzoic acid other than that listed under reference number 1 and esters of benzoic acid",
    # The next line (the INCI-style name) was read as a continuation of the first name.
    "VI/35": "1-Hydroxy-4-methyl-6-(2,4,4-trimethylpentyl)-2 pyridon and its monoethanolamine salt",
    # The subscript "12-22" sits on its own line.
    "VI/44": "Alkyl (C12-22) trimethyl ammonium bromide and chloride",
}
CI_NAME_RE = re.compile(r"^CI ?\d{5}(:\d)?( \(nano\))?$")  # built from the CI number cell (contract nameForm)


def printed(name, src, key):
    """The target as printed: a PRINTED_NAMES correction (verified) or the parsed name."""
    if key in PRINTED_NAMES:
        name = PRINTED_NAMES[key]
        if not src.has(name):
            sys.exit(f"PRINTED_NAMES[{key!r}] is not in the source: {name}")
    return name


def source_names(names, src, key, dropped):
    """Keep names printed in the source (or CI names, see CI_NAME_RE); record the rest."""
    out = []
    for n in names:
        if src.has(n) or CI_NAME_RE.match(n):
            out.append(n)
        else:
            dropped.append((key, n))
    return out


# ---------------------------------------------------------------- Annex IV

IV_FIELDS = {
    1: "Colouring agents allowed in all cosmetic products",
    2: ("Colouring agents allowed in all cosmetic products except those intended to be applied "
        "in the vicinity of eyes, in particular eye make-up and eye make-up remover"),
    3: ("Colouring agents allowed exclusively in cosmetic products intended not to come into "
        "contact with the mucous membranes"),
    4: ("Colouring agents allowed exclusively in cosmetic products intended to come into contact "
        "only briefly with the skin"),
}
IV_LIMIT_RE = re.compile(r"(?i)^(\d+(?:\.\d+)?)\s*% max\. concentration in the finished products?\.?$")


def iv_names(raw):
    """CI cell -> (target, aliases, id slug)."""
    t = re.sub(r"\(\s*\d?\s*\)", "", raw)  # footnote markers (2), ( ), (3)
    t = re.sub(r"\s+\d$", "", t).strip()  # a superscript footnote read as a separate word
    m = re.match(r"^(\d{5}(?::\d)?)\s*(?:\((Mica|nano)\))?$", t)
    if m:
        ci, extra = m.group(1), m.group(2)
        if extra == "nano":
            target = f"CI {ci} (nano)"
            return target, [f"CI{ci} (nano)"], f"ci-{ci.replace(':', '-')}-nano"
        aliases = [f"CI{ci}"] + ([extra] if extra else [])
        return f"CI {ci}", aliases, f"ci-{ci.replace(':', '-')}"
    name = re.sub(r"\s+", " ", t).strip()
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    if "stearates" in name.lower():
        salts = ["Aluminium stearate", "Aluminum stearate", "Zinc stearate", "Magnesium stearate", "Calcium stearate"]
        return name, salts, slug
    if "," in name:
        parts = [p.strip() for p in name.split(",")]
        return parts[0], parts[1:] + ["/".join(parts)], slug
    return name, [], slug


def parse_annex_iv(pdf, src, dropped):
    rows = ruled_rows(pdf, 259, 265, 7)
    cards, notes = [], []
    for row in rows:
        ci_raw = cell_text(row["cells"][0])
        colour = cell_text(row["cells"][1]).replace("Ultramari ne", "Ultramarine")
        marks = [i for i in range(1, 5) if any(w["text"] == "X" for w in row["cells"][i + 1])]
        other = cell_text(row["cells"][6])
        if not marks or not ci_raw or re.search(r"(?i)colour index|denomination", ci_raw):
            if ci_raw and not re.search(r"(?i)colour index|denomination|field of", ci_raw):
                notes.append(f"Annex IV row without a field mark skipped: {ci_raw!r}")
            continue
        target, aliases, slug = iv_names(ci_raw)
        aliases = source_names(aliases, src, f"IV/{target}", dropped)
        if not (src.has(target) or CI_NAME_RE.match(target)):
            dropped.append((f"IV/{target}", f"{target} (target: not printed as one string)"))
        quotes = src.name_quotes(f"{ci_raw} {colour}") + (src.fragments(other, min_chars=2) if other else [])
        fields_text = "; ".join(IV_FIELDS[i] for i in marks)
        parts = [f"{target} ({colour}) is a colouring agent allowed in ASEAN (Annex IV Part 1, field of application column {', '.join(map(str, marks))}: {fields_text})."]
        if other:
            parts.append(f"Other limitations and requirements: {other}.")
        card = {
            "id": f"asean-iv-{slug}",
            "markets": ["ASEAN_ACD"],
            "kind": "INGREDIENT",
            "target": target,
            "aliases": aliases,
            "ruleStatus": "ALLOWED" if marks == [1] and not other else "RESTRICTED",
            "citation": f"{CITE} IV/{target}",
            "text": " ".join(parts),
            "sourceQuotes": list(dict.fromkeys(quotes)),
            "sourceUrl": SOURCE_URL,
            "effectiveDate": "2026-06-22",
            "lastVerified": TODAY,
        }
        m = IV_LIMIT_RE.match(other)
        if m:
            card["limits"] = [{"maxPct": float(m.group(1))}]
        # Approved mapping (2026-12-18): column 2 -> not eye products; column 3 (no mucous
        # membranes) -> not lip, eye or oral products; column 4 (brief skin contact) -> rinse-off only.
        if len(marks) == 1 and marks[0] == 2:
            card["excludedFields"] = ["EYE_PRODUCT"]
        elif len(marks) == 1 and marks[0] == 3:
            card["excludedFields"] = ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"]
        elif len(marks) == 1 and marks[0] == 4:
            card["productTypes"] = ["RINSE_OFF"]
        elif len(marks) > 1:
            notes.append(f"{target}: several field columns {marks}; no category rule applied")
        cards.append(card)
    return cards, notes


# ---------------------------------------------------------------- Annex VI

# Footnotes that send other uses to Annex III (the VI limit then depends on purpose).
VI_NON_PRESERVATIVE_FOOTNOTES = {"1", "3", "4", "5", "6", "7", "8", "10", "11", "12", "13", "15"}
VI_FOOTNOTE_TEXT = {
    "1": "For non-preservative usage see Annex III. Part 1, entry 98",
    "3": "For non-preservative usage see Annex III. Part 1, entry 101",
    "4": "For non-preservative usage see Annex III. Part 1, entry 99",
    "5": "For non-preservative usage see Annex III. Part 1, entry 100",
    "6": "For non-preservative usage see Annex III. Part 1, entry 207",
    "7": "For non-preservative usage see Annex III. Part 1, entry 13",
    "8": "For non-preservative usage see Annex III. Part 1, entry 45",
    "10": "For non-preservative usage see Annex III. Part 1, entry 54",
    "11": "For use other than as a preservative, see Annex III, No 287",
    "12": "For use other than as a preservative, see Annex III, No 286",
    "13": "For non-preservative usage see Annex III. Part 1, entry 65",
    "15": "For use other than as a preservative, see Annex III, Part 1, entry 326",
    "+": ("The substances marked with the symbol (+) may also be added to cosmetic products in "
          "concentration other than those laid down in this ANNEX for other purposes apparent "
          "from the presentation of the products"),
}


def vi_rows(pdf):
    """
    Annex VI: columns from the vertical rules, rows from the reference numbers. A line
    belongs to the last ref printed at or above it (refs sit up to 5pt below their row's
    first line). Where the source prints a row's "CAS No." line on top of the next row's
    first line (VI/53 over VI/54), that CAS line goes back to the earlier row.
    """
    first, last = 267, 279
    pages = page_words(pdf, first, last)
    rows = []
    for page in range(first, last + 1):
        xs, _ = page_rules(pdf, page)
        if len(xs) != 6:
            continue
        letters = [w for w in pages[page] if w["text"] in "abcde" and len(w["text"]) == 1 and w["y0"] < 200]
        header_bottom = max((w["y1"] for w in letters), default=100) + 2
        words = []
        for w in pages[page]:
            if w["y0"] < header_bottom:
                continue
            col = column_index((w["x0"] + w["x1"]) / 2, xs)
            if col is not None:
                words.append({**w, "col": col})
        footnote_top = min((w["y0"] for w in words if w["col"] == 0
                            and re.match(r"^\((\d+(\.\d)?|\*+)\)$", w["text"])), default=float("inf"))
        refs = sorted((w for w in words if w["col"] == 0 and REF_RE.match(w["text"])
                       and w["y0"] < footnote_top), key=lambda w: w["y0"])
        page_rows = [{"ref": r["text"], "y": r["y0"], "page": page, "cells": [[] for _ in range(5)]} for r in refs]
        for w in words:
            if w["col"] == 0 or w["y0"] >= footnote_top:
                continue
            owner = None
            for r in page_rows:
                if r["y"] <= w["y0"] + 5:
                    owner = r
            if owner is None:
                if rows:
                    rows[-1]["cells"][w["col"]].append(w)  # continues the previous page's last row
                continue
            owner["cells"][w["col"]].append(w)
        # Overlapping print: a "CAS" line sitting on top of the ref's first line belongs above.
        for i, r in enumerate(page_rows):
            b = r["cells"][1]
            cas = [w for w in b if w["text"] == "CAS" and w["y0"] < r["y"] - 0.5]
            for c in cas:
                line = [w for w in b if abs(w["y0"] - c["y0"]) < 0.3]
                others = [w for w in b if w not in line and abs(w["y0"] - c["y0"]) < 3]
                overlaps = any(o["x0"] < l["x1"] and l["x0"] < o["x1"] for o in others for l in line)
                prev = page_rows[i - 1] if i > 0 else (rows[-1] if rows else None)
                if overlaps and prev is not None:
                    r["cells"][1] = [w for w in b if w not in line]
                    prev["cells"][1].extend(line)
        rows.extend(page_rows)
    return rows


def parse_annex_vi(pdf, src, dropped):
    cards, notes, purpose_dependent, structured = [], [], [], 0
    for row in vi_rows(pdf):
        b, c, d, e = (cell_text(row["cells"][i]) for i in range(1, 5))
        names, footnotes = split_names(group_lines(row["cells"][1]))
        if not names:
            notes.append(f"VI/{row['ref']} skipped (deleted or no name): {b[:60]!r}")
            continue
        aliases = expand_aliases(names)
        key = f"VI/{row['ref']}"
        target = printed(aliases[0], src, key)
        aliases = source_names([a for a in aliases[1:] if a != target], src, key, dropped)
        if not src.has(target):
            dropped.append((key, f"{target} (target: not printed as one string)"))
        quotes = src.name_quotes(target) + (src.fragments(c, min_chars=2) if c else [])
        cas = cas_numbers(b)
        purpose = [f for f in footnotes if f in VI_NON_PRESERVATIVE_FOOTNOTES or f == "+"]
        parts = [f"{target} is a preservative allowed in ASEAN (Annex VI){f' (CAS {', '.join(cas)})' if cas else ''}."]
        if c:
            parts.append(f"Maximum authorized concentration: {c}.")
        if d:
            parts.append(f"Limitations and requirements: {d}.")
        if e:
            parts.append(f"Label warnings: {e}.")
        for f in sorted(set(purpose)):
            parts.append(f"Note: {VI_FOOTNOTE_TEXT[f]}.")
        card = {
            "id": f"asean-vi-{row['ref'].lower()}",
            "markets": ["ASEAN_ACD"],
            "kind": "INGREDIENT",
            "target": target,
            "aliases": aliases,
            "ruleStatus": "RESTRICTED",
            "citation": f"{CITE} VI/{row['ref']}",
            "text": " ".join(parts),
            "sourceQuotes": list(dict.fromkeys(quotes)),
            "sourceUrl": SOURCE_URL,
            "effectiveDate": "2026-06-22",
            "lastVerified": TODAY,
        }
        cap = cap_limit(c)
        if purpose:
            purpose_dependent.append(row["ref"])
        elif cap is not None:
            # Any other scope text in column d stays in the WARN message; the cap still holds.
            scope = {"appliesTo": "RINSE_OFF"} if RINSE_ONLY_RE.match(d) else {}
            card["limits"] = [{**scope, "maxPct": cap}]
            structured += 1
        cards.append(card)
    return cards, notes, purpose_dependent, structured


# ---------------------------------------------------------------- Annex VII

# Also colouring agents (Annex IV CI 77947 / CI 77891): the UV-filter limit depends on purpose.
VII_ALSO_COLOURANT = {"A29": "CI 77947", "A29A": "CI 77947", "27": "CI 77891", "27A": "CI 77891"}


def parse_annex_vii(pdf, src, dropped):
    rows = ruled_rows(pdf, 281, 290, 5)
    merged = []
    for row in rows:
        ref_words = [w["text"] for w in row["cells"][0] if REF_RE.match(w["text"])]
        if ref_words:
            merged.append({"ref": ref_words[0], "cells": [list(c) for c in row["cells"]]})
        elif merged:
            for i, c in enumerate(row["cells"]):
                merged[-1]["cells"][i].extend(c)
    cards, notes, structured = [], [], 0
    for row in merged:
        b, c, d, e = (cell_text(row["cells"][i]) for i in range(1, 5))
        names, _footnotes = split_names(group_lines(row["cells"][1]))
        if not names:
            notes.append(f"VII/{row['ref']} skipped (deleted or no name): {b[:60]!r}")
            continue
        aliases = expand_aliases(names)
        key = f"VII/{row['ref']}"
        target = printed(aliases[0], src, key)
        aliases = source_names([a for a in aliases[1:] if a != target], src, key, dropped)
        if not src.has(target):
            dropped.append((key, f"{target} (target: not printed as one string)"))
        quotes = src.name_quotes(target) + (src.fragments(c, min_chars=2) if c else [])
        cas = cas_numbers(b)
        parts = [f"{target} is a UV filter allowed in ASEAN (Annex VII){f' (CAS {', '.join(cas)})' if cas else ''}."]
        if c:
            parts.append(f"Maximum authorised concentration: {c}.")
        if d:
            parts.append(f"Other limitations and requirements: {d}.")
        if e:
            parts.append(f"Label warnings: {e}.")
        colourant = VII_ALSO_COLOURANT.get(row["ref"].upper())
        if colourant:
            parts.append(f"Note: this limit applies to use as a UV filter (checked for sunscreens); as a colouring agent see Annex IV, {colourant}.")
        card = {
            "id": f"asean-vii-{row['ref'].lower()}",
            "markets": ["ASEAN_ACD"],
            "kind": "INGREDIENT",
            "target": target,
            "aliases": aliases,
            "ruleStatus": "RESTRICTED",
            "citation": f"{CITE} VII/{row['ref']}",
            "text": " ".join(parts),
            "sourceQuotes": list(dict.fromkeys(quotes)),
            "sourceUrl": SOURCE_URL,
            "effectiveDate": "2025-12-12",
            "lastVerified": TODAY,
        }
        cap = cap_limit(c)
        if cap is not None:
            # Also a colourant: the UV-filter cap binds only in sunscreens (approved 2026-12-18).
            card["limits"] = [{"maxPct": cap, **({"whenCategory": "SUNSCREEN"} if colourant else {})}]
            structured += 1
        cards.append(card)
    return cards, notes, structured


# ---------------------------------------------------------------- main

def main(pdf, out_dir):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ingest_asean_annex_ii import SourceText  # the rule contract's reading of the source

    src, dropped = SourceText(pdf), []
    iv, iv_notes = parse_annex_iv(pdf, src, dropped)
    vi, vi_notes, vi_purpose, vi_structured = parse_annex_vi(pdf, src, dropped)
    vii, vii_notes, vii_structured = parse_annex_vii(pdf, src, dropped)
    for name, cards in (("annex-iv.json", iv), ("annex-vi.json", vi), ("annex-vii.json", vii)):
        ids = [c["id"] for c in cards]
        dupes = sorted({i for i in ids if ids.count(i) > 1})
        if dupes:
            sys.exit(f"duplicate ids in {name}: {dupes}")
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            json.dump(cards, f, ensure_ascii=False, indent=1)
    cols = {}
    for c in iv:
        m = re.search(r"column ([\d, ]+):", c["text"])
        cols[m.group(1) if m else "?"] = cols.get(m.group(1) if m else "?", 0) + 1
    with open(os.path.join(out_dir, "annex-iv-vi-vii-review.md"), "w", encoding="utf-8") as f:
        f.write("# ASEAN Annex IV / VI / VII parse report\n\n")
        f.write("Sources: Annex IV and VI version 2026-1 (22 June 2026); Annex VII version 2025-2 (12 December 2025).\n\n")
        f.write(f"## Annex IV (colouring agents): {len(iv)} cards\n\n")
        f.write(f"- By field-of-application column: {dict(sorted(cols.items()))}\n")
        f.write(f"- ALLOWED (column 1, no other limitation): {sum(c['ruleStatus'] == 'ALLOWED' for c in iv)}\n")
        f.write(f"- With a structured % limit: {sum(bool(c.get('limits')) for c in iv)}\n")
        f.write("- Column 2 cards FAIL in eye products; column 3 FAIL in lip, eye and oral products; column 4 FAIL in leave-on products (approved 2026-12-18). Unlisted CI numbers FAIL (market positive list).\n")
        f.writelines(f"- {n}\n" for n in iv_notes)
        f.write(f"\n## Annex VI (preservatives): {len(vi)} cards\n\n")
        f.write(f"- With a structured cap: {vi_structured}\n")
        f.write(f"- Purpose-dependent (marked (+) or footnoted to Annex III), so no FAIL from the VI limit: {', '.join(vi_purpose)}\n")
        f.writelines(f"- {n}\n" for n in vi_notes)
        f.write(f"\n## Annex VII (UV filters): {len(vii)} cards\n\n")
        f.write(f"- With a structured cap: {vii_structured}\n")
        f.write(f"- Also colouring agents (UV limit applies in sunscreens only): {', '.join(sorted(VII_ALSO_COLOURANT))}\n")
        f.writelines(f"- {n}\n" for n in vii_notes)
        f.write("\n## Name corrections (rule contract, 2026-12-18)\n\n")
        f.writelines(f"- {k}: target printed as '{n}'\n" for k, n in PRINTED_NAMES.items())
        f.write(f"\n## Names not printed in the source ({len(dropped)}): aliases dropped, targets kept\n\n")
        f.writelines(f"- {k}: {n}\n" for k, n in dropped) if dropped else f.write("None.\n")
        f.write("\n## Every card (target | aliases | limits)\n\n")
        for c in [*iv, *vi, *vii]:
            f.write(f"- {c['citation']}: {c['target']} | {'; '.join(c['aliases'])} | {c.get('limits', '')}{' | excluded: ' + ','.join(c['excludedFields']) if c.get('excludedFields') else ''}\n")
    print(f"IV {len(iv)} cards; VI {len(vi)} cards ({vi_structured} capped, {len(vi_purpose)} purpose-dependent); VII {len(vii)} cards ({vii_structured} capped)")
    for n in [*iv_notes, *vi_notes, *vii_notes]:
        print(" ", n)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
