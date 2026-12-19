#!/usr/bin/env python3
"""Build India (IN_CDSCO) restricted-ingredient rule cards from BIS IS 4707 (Part 2) : 2025, Annex B.

Annex B: "List of substances which cosmetic products must not contain except subject to restrictions
and conditions laid down" (Fifth Revision, August 2025), adopted by the Cosmetics Rules 2020,
rule 39(2)-(3). Amendment No. 1 (October 2026) substitutes Sl No 66-89, corrects two cross-references
in column (5) of Sl No 300 and 301, and deletes Sl No 303 and 304.

Sources (data/sources/india/bis/, local only, git-ignored):
  is4707-part2-2025.pdf        Annex B on PDF pages 58-200, Sl No 1-313 plus 8a-8c, 10a-10b, 15a, 99a.
  is4707-part2-2025-amd1.pdf   Amendment No. 1.

Columns: (1) Sl No, (2) Chemical Name, (3) Field of Application and/or Use, (4) Maximum Authorized
Concentration in the Finished Cosmetic Product, (5) Other Limitations and Requirements, (6) Condition
of Use and Warnings which must be Printed on the Label.

Reading: the table is ruled. Rules that cross the Sl No column split rows; the left edges of the rule
segments give the columns (scripts/china_stsc_tables.py, scripts/taiwan_pdf_tables.py). A band with no
Sl No continues the row above (rows run across pages). Every page carries a download watermark (a
line naming the downloader); every such line is dropped before anything is read, and nothing from it
is written anywhere.

Rules (see data/rules/india/is4707-part2b-review.md):
  * Every entry is RESTRICTED (the Annex title).
  * Column (3) is mapped to app product categories only when every part of it is a known phrase
    (FIELDS below); then the entry is authorised only in those categories (FAIL elsewhere).
  * Column (4) becomes a structured limit only when each part holds exactly one "N percent" of the
    ingredient itself. "Calculated as" / "as X" another moiety, "after mixing", sums, sub-numbered
    general/professional limits and anything else stay as text (WARN with the official wording).
  * Column (5) goes into the card text after "Other limitations:", column (6) after "Label warnings:".
  * Entries whose footnote sends preservative use to IS 4707 (Part 3) stay text-only (WARN), as for
    Taiwan's 註 entries: a field restriction here could fail a permitted preservative use.
  * Hair-dye entries whose substance is also a Part 1 colourant: the hair-dye limit applies in hair
    dyes; elsewhere the card WARNs (colourant use follows Part 1), as for Taiwan.
  * Names: only names printed in column (2). The cell is split at CAS numbers and ";"; a shorter
    name inside a segment is taken only when another market's card with the same CAS number uses it
    and it is printed in the cell. Words broken across lines keep both spellings.

Run: python3 -I scripts/ingest_india_is4707_part2b.py
"""
import glob
import html
import json
import pathlib
import re
import subprocess
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from china_stsc_tables import col_index, segments  # noqa: E402
from taiwan_pdf_tables import layout  # noqa: E402

SRC = ROOT / "data/sources/india/bis"
PDF = SRC / "is4707-part2-2025.pdf"
AMD = SRC / "is4707-part2-2025-amd1.pdf"
OUT = ROOT / "data/rules/india/is4707-part2-annex-b-restricted.json"
REVIEW = ROOT / "data/rules/india/is4707-part2b-review.md"
PART1 = ROOT / "data/rules/india/is4707-part1-colourants.json"
PAGES = (58, 200)
AMD_PAGES = (1, 9)
CITE = "India IS 4707 Part 2 Annex B"
ID = "in-is4707-p2b-"
URL = "https://standardsbis.bsbedge.com/BIS_SearchStandard.aspx?Standard_Number=IS+4707&id=0"
EFFECTIVE = "2025-08-01"  # the standard prints "August 2025"
AMD_EFFECTIVE = "2026-10-01"  # Amendment No. 1 prints "October 2026"
VERIFIED = "2026-12-18"
AMD_REPLACED = [str(n) for n in range(66, 90)]
AMD_DELETED = ["303", "304"]
AMD_TEXT_FIXES = {  # [Page 194, Annex B, Sl No. 300/301, Col (5)]; the 2025 text prints "Sr. No"
    "300": (r"\(Sr\. No\.? 304\)", "(Sl No 301)"),
    "301": (r"\(Sr\. No\.? 303\)", "(Sl No 300)"),
}
EXPECTED = [str(n) for n in range(1, 314) if n not in (8, 10, 15)] + ["8a", "8b", "8c", "10a", "10b", "15a", "99a"]

# Footnotes printed after the table ("NOTES"), by number. Markers "( n )" in the cells point to them.
NOTES = {
    1: "These substances may be used singly or in combination provided that the sum of the ratios of the "
       "levels of each of them in the cosmetic product expressed with reference to the maximum level "
       "authorized for each of them does not exceed 1.",
    2: "Only if the concentration exceeds 0.05 percent.",
    3: "These substances may be used singly or in combination provided that the sum of the ratios of the "
       "levels of each of them in the cosmetic product expressed with reference to the maximum level "
       "authorized for each of them does not exceed 2.",
    4: "The quantity of sodium, potassium or lithium hydroxide is expressed as weight of sodium hydroxide. "
       "In cases of mixtures, should not exceed the limits given in col (4).",
    5: "These substances may be used singly or in combination provided that the sum of the ratios of the "
       "levels of each of them in the cosmetic product expressed with reference to the maximum level "
       "authorized for each of them does not exceed 1.",
    6: "The concentration of sodium, potassium or lithium hydroxide is expressed as weight of sodium "
       "hydroxide. In case of mixtures, the sum not exceed the limits given in col (4).",
    7: "As a preservative, see IS 4707 (Part 3), Item 4.",
    8: "Solely for products which might be used for children under three years of age and which remain "
       "in prolonged contact with the skin.",
    9: "As a preservative, see IS 4707 (Part 3), Item 9.",
    10: "As a preservative, See IS 4707 (Part 3), Item 22.",
    11: "As a preservative, see IS 4707 (Part 3), Item 8.",
    12: "As a preservative, see IS 4707 (Part 3), Item 33.",
    13: "This limit applies to the substance and not to the finished cosmetic product.",
    14: "The sum of those substances used in combination should not exceed the limits given in column 4.",
    15: "The free base and salts of this hair colouring ingredient, unless prohibited under Annex A, are "
        "permitted for use.",
    16: "For use as a preservative, see IS 4707 (Part 3), Item 56.",
    17: "For use as a preservative, see IS 4707 (Part 3), Item 6.",
    18: "For other use of Potassium hydroxide, see Annex B, Item 14.",
    19: "For other use of Potassium hydroxide, see Annex B, Item 15a.",
    20: "For use as a preservative, see IS 4707 (Part 3), Item 41.",
    21: "For use as a preservative, see IS 4707 (Part 3), Item 42.",
    22: "For use as a preservative, see IS 4707 (Part 3), Item 48.",
}
PRESERVATIVE_NOTES = {7, 9, 10, 11, 12, 16, 17, 20, 21, 22}
# Entries where "(1)", "(2)", "(3)" number the parts of a mixture, not footnotes.
NOT_NOTE_ENTRIES = {"274"}

WORD_RE = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
PAGE_RE = re.compile(r"<page [^>]*>(.*?)</page>", re.S)
WATERMARK = re.compile(r"BSB|@|\d+\.\d+\.\d+\.\d+")
CAS_RE = re.compile(r"\b\d{2,7}-\d{2}-\d\b")
NOTE_RE = re.compile(r"(?<![\d,])\(\s*(\d{1,2})\s*\)")
PCT = r"(\d+(?:[.,]\d+)?)\s*percent"

HAIR = ["HAIR_CARE"]
DYES = ["HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"]
WAVING = ["HAIR_WAVING_STRAIGHTENING"]
NAIL = ["NAIL_PRODUCT", "ARTIFICIAL_NAIL_SYSTEM"]
DEO = ["DEODORANT_ANTIPERSPIRANT"]
ORAL = ["ORAL_HYGIENE"]


# ---------------------------------------------------------------- reading the table


def page_words(pdf, page):
    out = subprocess.run(["pdftotext", "-bbox", "-f", str(page), "-l", str(page), str(pdf), "-"],
                         check=True, capture_output=True, text=True).stdout
    xml = PAGE_RE.findall(out)[0]
    ws = [(float(m.group(1)), float(m.group(2)), float(m.group(3)), float(m.group(4)),
           re.sub(r"[\x00-\x1f]", "", html.unescape(m.group(5))))
          for m in WORD_RE.finditer(xml)]
    ws = [w for w in ws if w[4]]
    # Watermark: drop every word on a line that carries the download stamp.
    bad = [w[1] for w in ws if WATERMARK.search(w[4])]
    return [w for w in ws if not any(abs(w[1] - y) < 3 for y in bad)]


def lines_of(ws):
    lines = []
    for w in sorted(ws, key=lambda w: (w[1], w[0])):
        if lines and abs(lines[-1][0] - w[1]) <= 3:
            lines[-1][1].append(w)
        else:
            lines.append([w[1], [w]])
    return [(y, " ".join(x[4] for x in sorted(lw, key=lambda w: w[0]))) for y, lw in lines]


def drop_headers(ws):
    """Running page header, the column heading block (Sl No ... (6)) and the page number."""
    out = list(ws)
    for y, text in lines_of(ws):
        if re.fullmatch(r"(AMENDMENT NO\. 1 TO )?IS 4707 \((Part|PART) 2\) : 2025", text.strip()) or \
                re.fullmatch(r"\d{1,3}( Price group \d+)?", text.strip()) and y > 520:
            out = [w for w in out if abs(w[1] - y) > 3]
    six = [w for w in out if w[4] == "(6)"]
    if six:
        bottom = max(w[3] for w in six) + 2
        head = [w for w in out if re.fullmatch(r"[‘']?(Sl|Chemical|Field|Maximum|Other|Condition)", w[4])
                and bottom - 75 < w[1] < bottom]
        top = min(w[1] for w in head) - 2
        out = [w for w in out if not top <= (w[1] + w[3]) / 2 <= bottom]
    return out


def read_table(pdf, first, last):
    rows = []
    for page in range(first, last + 1):
        segs = segments(str(pdf), page)
        if not segs:
            continue
        ws = drop_headers(page_words(pdf, page))
        cols, ys = layout(segs)
        if len(cols) == 5:  # a page with one tall continued row draws no Sl No column rules
            cols = [cols[0] - 31.3] + cols
        ws = [w for w in ws if ys[0] - 1 <= (w[1] + w[3]) / 2 <= ys[-1] + 1]
        for top, bottom in zip(ys, ys[1:]):
            band = [w for w in ws if top - 1 <= (w[1] + w[3]) / 2 <= bottom + 1]
            if not band:
                continue
            cells = {}
            for w in band:
                cells.setdefault(col_index((w[0] + w[2]) / 2, cols), []).append(w)
            lines = {i: [t for _, t in lines_of(c)] for i, c in cells.items()}
            c0 = " ".join(lines.get(0, []))
            m = re.match(r"^(\d+)\s*\.?\s*([a-c])?\s*\.?$", c0.strip())
            if m:
                rows.append({"n": m.group(1) + (m.group(2) or ""), "page": page,
                             "lines": {k: [] for k in range(1, 6)}})
            elif c0.strip() or not rows:
                raise SystemExit(f"page {page}: unexpected Sl No cell {c0!r}")
            for k in range(1, 6):
                rows[-1]["lines"][k].extend(lines.get(k, []))
    return rows


def clean(s):
    """Garbled glyphs from a symbol font: "(1)"-style markers that print as boxes; drop them."""
    s = re.sub("΀\u0004?[ϭ-ϰ]΁", "", s)
    s = s.replace("ďͿ", "b)").replace("\u0003", " ").replace("\u0004", "")
    return s


def join(lines):
    """Cell lines -> one string. A line ending in "-" continues without a space."""
    out = ""
    for line in (clean(x).strip() for x in lines):
        if not line:
            continue
        out = out + line if out.endswith("-") or not out else f"{out} {line}"
    return re.sub(r"\s+", " ", out).strip()


def flat(t):
    """No whitespace or control characters (the PDF text has stray \\x03 between words)."""
    return re.sub(r"[\s\x00-\x1f]+", "", unicodedata.normalize("NFKC", t))


def source_text(pdf):
    raw = subprocess.run(["pdftotext", "-raw", str(pdf), "-"], check=True, capture_output=True, text=True).stdout
    return flat("\n".join(l for l in raw.splitlines() if not WATERMARK.search(l)))


def contract_norm(t):
    """The rule contract's matching form (src/lib/evals/contract/source-text.ts, norm)."""
    t = unicodedata.normalize("NFKC", t).lower()
    t = re.sub(r"[‘’ʼ′]", "'", t)
    t = re.sub(r"[“”″]", '"', t)
    t = re.sub(r"[-‐‑‒–—―−]", "", t)
    t = re.sub(r"[\x00-\x1f\x7f\xad\u200b-\u200d\ufeff]", "", t)
    return re.sub(r"\s+", "", t)


def printed_text(*pdfs):
    """The PDF text as the rule contract reads it (-layout and -raw, the line carrying the download
    stamp dropped), in contract_norm form. Used only to test whether a name is printed; never saved."""
    parts = []
    for pdf in pdfs:
        for mode in ("-layout", "-raw"):
            raw = subprocess.run(["pdftotext", mode, str(pdf), "-"], check=True, capture_output=True, text=True).stdout
            raw = raw.replace("\uf061", "α").replace("\uf062", "β")
            parts.append(contract_norm("\n".join(l for l in re.split(r"\r?\n|\f", raw) if not re.search(r"BSB Edge", l, re.I))))
    return "\x01".join(parts)


# ---------------------------------------------------------------- names


NAME_MARKETS = ["asean", "china", "eu", "indonesia", "japan", "korea", "taiwan", "us"]


def known_names():
    """CAS number -> names used for it by other markets' cards (only to recognise a printed name)."""
    by_cas = {}
    # A fixed list, so that a new market's names (e.g. Turkish spellings such as "İsoamyl") never change India's.
    for f in sorted(f for m in NAME_MARKETS for f in glob.glob(str(ROOT / f"data/rules/{m}/*.json"))):
        try:
            cards = json.loads(pathlib.Path(f).read_text())
        except json.JSONDecodeError:
            continue
        if not isinstance(cards, list):
            continue
        for c in cards:
            if not isinstance(c, dict) or c.get("kind") != "INGREDIENT":
                continue
            cas = set(CAS_RE.findall(c.get("text", "")))
            if not cas or len(cas) > 2:
                continue
            for n in cas:
                by_cas.setdefault(n, set()).update([c["target"], *c.get("aliases", [])])
    return by_cas


def unwrap(s):
    """Undo hyphens of words broken across lines: "Resorc-inol" -> "Resorcinol"."""
    return re.sub(r"(?<=[a-z]{2})- ?(?=[a-z]{2})", "", s)


def tidy(s):
    s = re.sub(r"(?<=[\w)\]])- (?=[\w(\[])", "-", s)  # "2-methoxy- 4-(2-" -> "2-methoxy-4-(2-"
    return re.sub(r"\s+", " ", s).strip(" ,;:.")


def name_segments(cell, entry, split_notes=False):
    """Column (2) -> printed name segments (CAS numbers and footnote markers removed). With
    split_notes a footnote marker also ends a segment ("...chlorobenzene(15)1,5-Di-...")."""
    t = cell
    if entry not in NOT_NOTE_ENTRIES:
        t = NOTE_RE.sub(" | " if split_notes else " ", t)
    t = re.sub(r"\(?\s*CAS\s*(No\.?)?\s*:?\s*(\(\d\)\s*)?[\d\s\-/,;.]*(\(\d\)\s*[\d\s\-/,;.]*)*\)*", " | ", t)
    t = re.sub(r"\(\s*\d{2,7}-\s*\d{2}-\s*\d\s*\)", " | ", t)  # "(8002-03-7)" without "CAS"
    t = re.sub(r"\((INN|INCI|IUPAC)\)", " ", t)
    parts = []
    t = re.sub(r"(?:^|\s)[a-c]\)\s*", " | ", t)  # "a)Alkali sulphides b) Alkaline earth sulphides"
    for p in re.split(r"\s*[|;]\s*", t):
        p = tidy(re.sub(r"^[a-c]\)\s*", "", tidy(p)))
        p = re.sub(r"^and\s+", "", p)
        if len(p) > 2 and re.search(r"[A-Za-z]{2}", p):
            parts.append(p)
    return parts


GENERIC = re.compile(r"(?i)^(sodium|potassium|sulphate|sulfate|extracts?|oils?|hcl|salts?|esters?|hexahydrate|"
                     r"hemihydrate|methoxymethyl|and|its|the)$")


def printed_as_name(name, cell):
    """Is this name printed in the cell as a whole name (ignoring spaces, case and line-break
    hyphens), not as part of a longer chemical name?"""
    chars = [re.escape(c) for c in re.sub(r"[\s\-‐]", "", unicodedata.normalize("NFKC", name))]
    if not chars:
        return False
    body = r"[\s\-‐]*".join(chars)
    # A name glued to a systematic name by a line-break hyphen ("3-phenyl-Cinnamal") starts upper-case.
    pat = r"(?:(?<![A-Za-z0-9(\[\-])(?i:" + body + r")|(?<=-)(?=[A-Z])(?i:" + body + r"))(?![A-Za-z0-9)\]\-(\[])"
    return re.search(pat, unicodedata.normalize("NFKC", cell)) is not None


def tail_name(seg):
    """'3,7-Dimethyl-2,6-octadienal Citral' -> 'Citral': a capitalised last word after a systematic
    chemical name (a token with a digit, ')' or a trailing '-')."""
    m = re.fullmatch(r"(.*\S)\s+([A-Z][a-z]{4,})", seg)
    if m and re.search(r"(\d|\))\S*$|-$", m.group(1)) and not GENERIC.match(m.group(2)):
        return m.group(2), m.group(1).strip()
    return None


# Subscripts the word-position reader puts after the formula (the PDF text prints them in place).
SUBSCRIPT_FIXES = [
    (r"Al Zr\(OH\) Cl x y z", "AlxZr(OH)yClz"),  # Sl No 50
    (r"C -alkyltrimethy 16 lammonium", "C16-alkyltrimethylammonium"),  # Sl No 266
    (r"C -alkyltrimethyl 18 ammonium", "C18-alkyltrimethylammonium"),  # Sl No 266
]


def name_cell(row):
    cell = join(row["lines"][1])
    for old, new in SUBSCRIPT_FIXES:
        cell = re.sub(old, new, cell)
    return cell


def names_for(row, by_cas):
    cell = name_cell(row)
    cas = sorted(set(CAS_RE.findall(re.sub(r"(?<=\d)\s*-\s*(?=\d)", "-", cell))))
    segs = name_segments(cell, row["n"])
    known = {k for k in KNOWN_EXTRA.get(row["n"], []) if printed_as_name(k, cell)}
    for n in cas:
        for k in by_cas.get(n, ()):
            if (len(k) > 3 and not GENERIC.match(k) and re.search(r"[A-Za-z]{3}", k)
                    and not re.search(r"[^\x00-\u024f\u0370-\u03ff‘’′]", k) and printed_as_name(k, cell)):
                known.add(k)
    extra = set()
    for s in segs:
        t = tail_name(s)
        if t:
            known.add(t[0])
            extra.add(t[1])
        # A known name ending a segment: what comes before it is the chemical name.
        for k in list(known):
            pat = r"[\s\-‐]*".join(re.escape(c) for c in re.sub(r"[\s\-‐]", "", k))
            ms = list(re.finditer(pat, s, re.I))
            if ms and ms[-1].end() == len(s) and ms[-1].start() > 3:
                extra.add(tidy(s[:ms[-1].start()]))
    names = []
    for x in [*sorted(known, key=lambda k: (len(k), k)), *segs, *sorted(extra)]:
        for v in (x, unwrap(x)):
            if v and len(v) > 2 and not GENERIC.match(v) and v.lower() not in {n.lower() for n in names}:
                names.append(v)
    # Target: the recognised name (INCI / common name) that ends the first segment, else the first
    # segment when it is short, else the shortest recognised name.
    def ends(k, seg):
        pat = r"[\s\-‐]*".join(re.escape(c) for c in re.sub(r"[\s\-‐]", "", k))
        return re.search(r"(?:^|[\s\-])" + pat + r"$", seg, re.I) is not None
    words = [k for k in known if re.search(r"[a-z]", k) and len(k) >= 5]
    ending = [k for k in words if segs and ends(k, segs[0])]
    if ending:
        target = max(ending, key=lambda k: (len(k), k))
    elif segs and len(segs[0]) <= 40:
        target = segs[0]
    elif known:
        target = min(words or known, key=lambda k: (len(k), k))
    else:
        target = segs[0] if segs else cell
    if row["n"] in TARGETS:
        target = TARGETS[row["n"]]
        if not find_printed(target, cell):
            raise SystemExit(f"Sl No {row['n']}: target {target!r} is not printed in the name cell")
    target = tidy(target)
    for x in list(names):
        for v in (tidy(x), unwrap(tidy(x))):
            if v.lower() not in {n.lower() for n in names}:
                names.append(v)
    # Of the spellings of the target, prefer the one without line-break hyphens ("Ar-ginate").
    key = lambda s: re.sub(r"[\s\-‐]", "", s).lower()
    same = [x for x in [target, *names] if key(x) == key(target)]
    target = min(same, key=lambda x: (x.count("- "), x.count("-"), x != target, len(x)))
    names = [x for x in names if x.lower() != target.lower() and not re.search(r"\s(and|or)$|[,/]$", x)]
    return target, names, cas, cell


NOT_A_NAME = re.compile(r"(?i)\b(exception|reference|annex|cas)\b")


def printed_names(row, target, names, printed, review):
    """Keep the aliases that are printed as such in the PDF text. A name that is not (two names of
    one cell glued across a footnote marker, e.g. "...chlorobenzene(15)1,5-Di-...") is dropped and
    the cell's segments split at footnote markers are taken instead, when printed."""
    keep = [x for x in names if contract_norm(x) in printed]
    dropped = [x for x in names if x not in keep]
    if not dropped:
        return names
    seen = {k.lower() for k in keep} | {target.lower()}
    added = []
    for seg in name_segments(name_cell(row), row["n"], split_notes=True):
        for v in dict.fromkeys((tidy(seg), unwrap(tidy(seg)))):
            if (len(v) > 2 and not GENERIC.match(v) and not NOT_A_NAME.search(v) and v.lower() not in seen
                    and not re.search(r"\s(and|or)$|[,/]$", v) and contract_norm(v) in printed):
                seen.add(v.lower())
                keep.append(v)
                added.append(v)
    review["names"].append((row["n"], dropped, added))
    return keep


def find_printed(name, cell):
    key = lambda s: re.sub(r"[\s\-‐]", "", unicodedata.normalize("NFKC", s)).lower()
    return key(name) in key(cell)


# Names recognised in the cell on 2026-12-18 through other markets' cards (same CAS number), pinned
# so that later edits to those cards do not change India's names. Each must be printed in the cell.
KNOWN_EXTRA = {
    "162": ["l-Limonene", "Limonene"],
    "163": ["dl-Limonene", "Limonene"],
    "207": ["m-Aminophenol"],
    "281": ["Picramic Acid", "Sodium Picramate"],
}

# Main name where the automatic choice reads badly (each must be printed in the entry's name cell).
TARGETS = {
    "9": "Methylphenylenediamines, their N-substituted derivatives and their salts",
    "23": "Alkali sulphides",
    "24": "Water-soluble zinc salts",
    "58": "Talc",
    "64": "Benzalkonium chloride",
    "77": "Anisyl alcohol",
    "84": "Hexyl cinnamaldehyde",
    "85": "Limonene",
    "152": "cis-Rose ketone-1",
    "162": "l-Limonene",
    "185": "Acid Blue 9",
    "193": "2-[3-(methylamino)-4-nitrophenoxy]ethanol",
    "207": "m-Aminophenol",
    "196": "2-Chloro-6-ethylamino-4-nitrophenol",
    "210": "p-Methylaminophenol",
    "222": "2,4-Diaminophenoxyethanol",
    "232": "4-Chlororesorcinol",
    "263": "Disperse Red 17",
    "274": "Disperse Blue 377",
    "298": "Peanut oil",
}


# ---------------------------------------------------------------- fields and limits

FIELDS = [  # (pattern on the lower-cased part, categories, product type, "other products" fallback)
    (r"hair dye sub ?stances? in oxidative hair dye products?( hair dye products)?", ["HAIR_DYE_OXIDATIVE"], None, False),
    (r"hair dye sub ?stances?( substance)? in non- ?oxidative hair dye( product ?s?)?", ["HAIR_DYE_NON_OXIDATIVE"], None, False),
    (r"(solvent in )?oxidative hair dye products", ["HAIR_DYE_OXIDATIVE"], None, False),
    (r"(solvent in )?non- ?oxidative hair dye products", ["HAIR_DYE_NON_OXIDATIVE"], None, False),
    (r"solvent in hair dye products", DYES, None, False),
    (r"(products intended (for|to) (colou?ring|coluring) eye ?lashes|solely for products intended for colouring eyelashes and eyebrows)",
     ["EYE_PRODUCT"], None, False),
    (r"(oral products?|tooth ?paste)", ORAL, None, False),
    (r"(other products|other uses)", [], None, True),
    (r"hair( care)? products?", HAIR + DYES + WAVING, None, False),
    (r"(rinse[- ]?off hair( \(head\))?|hair rinse[- ]?off) products", HAIR + DYES + WAVING, "RINSE_OFF", False),
    (r"other hair rinse[- ]?off products", HAIR + DYES + WAVING, "RINSE_OFF", False),
    (r"(leave[- ]?on hair|hair leave[- ]?on) products", HAIR, "LEAVE_ON", False),
    (r"hair lotions and shampoos", HAIR, None, False),
    (r"leave[- ]?on products", [], "LEAVE_ON", False),
    (r"rinse[- ]?off products", [], "RINSE_OFF", False),
    (r"nail products", NAIL, None, False),
    (r"artificial nail systems?", ["ARTIFICIAL_NAIL_SYSTEM"], None, False),
    (r"depilatories", ["DEPILATORY"], None, False),
    (r"hair waving or straightening products", WAVING, None, False),
    (r"hair straighteners?", WAVING, None, False),
    (r"(anti-? ?perspirants|deodorants, anti-? ?per- ?spirants and astringent lotions)", DEO, None, False),
    (r"(rinse-off )?anti-? ?dandruff shampoos?", HAIR, "RINSE_OFF", False),
]


def labelled(text):
    """'a) X b) Y' -> [('a','X'),('b','Y')]; unlabelled -> [(None, text)]."""
    t = text.strip()
    parts = re.split(r"(?:^|\s)\(?([a-h])\)\s*", " " + t)
    if len(parts) == 1:
        return [(None, t)] if t else []
    head = parts[0].strip()
    out = [(parts[i], parts[i + 1].strip(" ;,.")) for i in range(1, len(parts) - 1, 2)]
    if head:
        out.insert(0, (None, head))
    return out


def field_scope(text):
    t = re.sub(r"\s+", " ", text.lower()).strip(" .;,:")
    t = re.sub(r"[;,]?\s*(and)$", "", t).strip(" .;,:")
    for pat, cats, pt, other in FIELDS:
        if re.fullmatch(pat, t):
            return cats, pt, other
    return None


def own_moiety(moiety, names):
    """'(as calcium hydroxide)' for calcium hydroxide: the limit is the ingredient's own %."""
    m = re.sub(r"[\s\-.()]", "", moiety.lower())
    if m in ("anhydroussubstance", "percentofanhydroussubstance"):
        return True
    return any(re.sub(r"[\s\-.()]", "", n.lower()) == m for n in names)


PLAIN = re.compile(
    rf"^{PCT}\s*(?:\(?\s*(?:calculated as|as)\s+([^()]+?)\s*\)?)?\s*[;.,]?\s*(?:and)?\s*$", re.I)


def structure(field, maxc, names):
    """-> ((fields, limits, productTypes) or None, note). None: keep the entry as text.
    When the field of use maps but the limit cannot be read, the field is still checked
    (FAIL outside it) and the limit stays as text (WARN inside it)."""
    s, why = structure_limits(field, maxc, names)
    if s is not None or not field or why.startswith("field not mapped"):
        return s, why
    scopes = [field_scope(t) for _, t in labelled(field)]
    if any(sc is None or sc[2] or not sc[0] for sc in scopes):
        return None, why
    pts = {sc[1] for sc in scopes}
    fields = sorted({c for sc in scopes for c in sc[0]})
    return (fields, [], sorted(pts) if len(pts) == 1 and None not in pts else []), f"field checked; {why}"


def structure_limits(field, maxc, names):
    fsegs = labelled(field) if field else []
    whole_moiety = re.search(r"The above mentioned percentages are calculated as (.+)$", maxc)
    maxc_core = re.sub(r"The above mentioned percentages are calculated as .+$", "", maxc).strip()
    msegs = labelled(maxc_core) if maxc_core else []
    lim_by = {}
    if any(l is None for l, _ in msegs) and len(msegs) > 1:
        return None, "unlabelled text beside labelled limits"
    for lab, txt in msegs:
        txt = NOTE_RE.sub("", txt).strip()
        m = PLAIN.match(txt)
        if not m:
            return None, f"limit not a plain percent: {txt[:60]}"
        moiety = m.group(2) or (whole_moiety.group(1) if whole_moiety else None)
        if moiety and not own_moiety(moiety.strip(" ."), names):
            lim_by[lab] = ("moiety", moiety)
        else:
            lim_by[lab] = float(m.group(1).replace(",", "."))
    scopes = []
    for lab, txt in fsegs:
        sc = field_scope(txt)
        if sc is None:
            return None, f"field not mapped: {txt[:60]}"
        scopes.append((lab, sc))
    if not fsegs:
        if not msegs:
            return None, "no field and no limit"
        if set(lim_by) != {None}:
            return None, "labelled limits without labelled fields"
        v = lim_by[None]
        if isinstance(v, tuple):
            return None, f"limit calculated as {v[1]}"
        return ([], [{"maxPct": v}], []), None
    labels = [lab for lab, _ in scopes]
    if set(lim_by) - set(labels) - {None}:
        return None, "limit labels do not match field labels"
    if None in lim_by:
        if len(scopes) != 1 and not all(l is None for l in labels):
            # one unlabelled limit for several labelled fields
            lim_by = {lab: lim_by[None] for lab in labels}
        else:
            lim_by = {labels[0]: lim_by[None]}
    limits, fields, any_cat, moieties = [], set(), False, []
    unlimited = [lab for lab in labels if lab not in lim_by]
    single = len(scopes) == 1
    for lab, (cats, pt, other) in scopes:
        if other or not cats:
            any_cat = True
        fields.update(cats)
        v = lim_by.get(lab)
        if v is None:
            if other or not cats:
                return None, "a part without a limit beside an all-products part"
            continue
        if isinstance(v, tuple):
            moieties.append(v[1])
            continue
        if single or not cats or other:
            lim = {"maxPct": v}
            if pt:
                lim["appliesTo"] = pt
            if other:
                lim["otherwise"] = True
            limits.append(lim)
        else:
            for c in cats:
                lim = {"maxPct": v, "whenCategory": c}
                if pt:
                    lim["appliesTo"] = pt
                limits.append(lim)
    if unlimited and any(not l.get("whenCategory") for l in limits):
        return None, "a part without a limit beside an all-products limit"
    keys = [(l.get("whenCategory"), l.get("appliesTo"), l.get("otherwise")) for l in limits]
    if len(keys) != len(set(keys)):
        return None, "two limits for the same category and product type"
    product_types = []
    pts = {pt for _, (cats, pt, other) in scopes}
    if moieties and not limits and len(pts) == 1 and None not in pts:
        product_types = sorted(pts)
    return ([] if any_cat else sorted(fields), limits, product_types), ("calculated as " + ", ".join(moieties) if moieties else None)


# ---------------------------------------------------------------- cards


def notes_in(row):
    if row["n"] in NOT_NOTE_ENTRIES:
        return []
    found = []
    for k in range(1, 6):
        for m in NOTE_RE.finditer(join(row["lines"][k])):
            n = int(m.group(1))
            if n in NOTES and n not in found:
                found.append(n)
    return found


def cell_quotes(cell_lines, source, min_len=6):
    """One cell as short verbatim quotes: whole, or line by line, as found in the PDF text."""
    lines = [clean(l).strip() for l in cell_lines if clean(l).strip()]
    whole = " ".join(lines)
    if lines and flat(whole) in source and len(whole) <= 300:
        return [whole]
    out = []
    for l in lines:
        if len(l) >= min_len and flat(l) in source and l not in out:
            out.append(l)
    return out


def quotes_for(row, source):
    """Short verbatim quotes: the name cell, then column (4), the cell stating the maximum
    concentration (so every structured limit's "N percent" is quoted)."""
    out = cell_quotes(row["lines"][1], source)
    for q in cell_quotes(row["lines"][3], source, min_len=3):
        if q not in out:
            out.append(q)
    return out


def build(row, by_cas, source, printed, amended, review):
    n = row["n"]
    target, names, cas, cell = names_for(row, by_cas)
    names = printed_names(row, target, names, printed, review)
    col = {k: join(row["lines"][k]) for k in range(2, 6)}
    if n in AMD_TEXT_FIXES:
        old, new = AMD_TEXT_FIXES[n]
        if not re.search(old, col[4]):
            raise SystemExit(f"Sl No {n}: amendment text {old!r} not found in column (5)")
        col[4] = re.sub(old, new, col[4])
    notes = notes_in(row)
    cite = f"{CITE}/{n}" + (" (Amd. 1)" if amended else "")
    card = {
        "id": f"{ID}{n}",
        "markets": ["IN_CDSCO"],
        "kind": "INGREDIENT",
        "target": target,
        "aliases": names,
        "ruleStatus": "RESTRICTED",
        "citation": cite,
        "sourceUrl": URL,
        "effectiveDate": AMD_EFFECTIVE if amended else EFFECTIVE,
        "lastVerified": VERIFIED,
        "sourceQuotes": quotes_for(row, source),
    }
    excluded = []
    if re.search(r"with the exception of oral products|not to be used in oral products", col[2], re.I):
        excluded = ORAL
        field = re.sub(r"(?i)\s*all cosmetic products, with the exception of oral products\.?", "", col[2])
        field = re.sub(r"(?i)\s*not to be used in oral products\.?", "", field).strip()
    else:
        field = col[2]
    product_types = []
    m = re.fullmatch(r"(?i)rinse[- ]?off products only\.?", field.strip())
    if m:
        product_types, field = ["RINSE_OFF"], ""
    if set(notes) & PRESERVATIVE_NOTES:
        # Preservative use follows IS 4707 Part 3: no field, product-type or % check here.
        s, why, excluded, product_types = None, "preservative footnote (Part 3 governs preservative use)", [], []
    else:
        s, why = structure(field, col[3], names)
    if s is None and product_types and not field:
        # "Rinse off products only" with a limit we can read
        pass
    if s is not None:
        fields, limits, pts = s
        if product_types:
            pts = product_types
            limits = [dict(l, appliesTo="RINSE_OFF") if "appliesTo" not in l else l for l in limits]
        for key, val in (("fields", fields), ("limits", limits), ("productTypes", pts), ("excludedFields", excluded)):
            if val:
                card[key] = val
        if why:
            review["scope_only"].append((n, target, why))
        else:
            review["structured"].append(n)
    else:
        if excluded:
            card["excludedFields"] = excluded
        if product_types:
            card["productTypes"] = product_types
        review["text_only"].append((n, target, why))
    parts = [f"{target}{' (CAS ' + ', '.join(cas) + ')' if cas else ''} is restricted in cosmetics in India: "
             f"IS 4707 Part 2, Annex B, Sl No {n}{' as substituted by Amendment No. 1 (2026)' if amended else ''}."]
    if tidy(NOTE_RE.sub(" ", cell)).lower() != target.lower():
        parts.append(f"Entry: {tidy(NOTE_RE.sub(' ', cell)) if n not in NOT_NOTE_ENTRIES else cell}.")
    parts.append(f"Field of application: {col[2] or 'not stated (any product)'}.")
    parts.append(f"Maximum concentration: {col[3] or 'not stated'}.")
    if col[4]:
        parts.append(f"Other limitations: {col[4]}.")
    if col[5]:
        parts.append(f"Label warnings: {col[5]}.")
    for k in notes:
        parts.append(f"Note {k}: {NOTES[k]}")
    if n in AMD_TEXT_FIXES:
        parts.append("Column (5) cross-reference as corrected by Amendment No. 1 (2026).")
    parts.append(f"[{cite}]")
    card["text"] = re.sub(r"\.\.", ".", " ".join(parts))
    if not card["sourceQuotes"]:
        review["no_quote"].append(n)
    return card


def shared_fields(cards, review):
    """One substance in several entries (8a / 8b: PPD in oxidative hair dyes / in eyelash dyes): a
    use covered by one entry must not FAIL on the other's field list. Each card keeps its own limits
    (tied to its own categories) and takes the union of the group's fields."""
    key = lambda s: re.sub(r"[\s\-‐]", "", s).lower()
    by = {}
    for c in cards:
        for x in {key(c["target"]), *map(key, c["aliases"])}:
            by.setdefault(x, []).append(c)
    for c in cards:
        group = {id(o): o for x in {key(c["target"]), *map(key, c["aliases"])} for o in by[x]}
        others = [o for o in group.values() if o is not c]
        if not others or not c.get("fields"):
            continue
        if any(not o.get("fields") for o in others):
            union = None  # another entry for this substance applies to any product
        else:
            union = sorted(set(c["fields"]).union(*(o["fields"] for o in others)))
        if union == c["fields"]:
            continue
        own = c["fields"]
        c["limits"] = [lim if lim.get("whenCategory") or lim.get("otherwise") else dict(lim, whenCategory=f)
                       for lim in c.get("limits", []) for f in ([None] if lim.get("whenCategory") or lim.get("otherwise") else own)]
        if not c["limits"]:
            c.pop("limits")
        if union is None:
            c.pop("fields")
        else:
            c["fields"] = union
        review["shared"].append((c["citation"], c["target"], ", ".join(o["citation"] for o in others)))


def colourant_overlap(cards, review, by_cas):
    """A hair-dye entry whose substance is also a Part 1 colourant: the Annex B cap applies in hair
    dyes; outside them its use as a colourant follows Part 1, so the card WARNs (no field FAIL)."""
    if not PART1.exists():
        return
    try:
        part1 = json.loads(PART1.read_text())
    except json.JSONDecodeError:
        return
    key = lambda s: re.sub(r"[\s\-‐,’'′]", "", unicodedata.normalize("NFKC", s)).lower().replace("sulph", "sulf")
    by_name, by_ci = {}, {}
    for c in part1:
        m = re.fullmatch(r"CI (\d{5})", c["target"])
        if m and c.get("ruleStatus") != "BANNED":
            by_ci[m.group(1)] = c["citation"]
        if c.get("ruleStatus") == "BANNED":
            continue
        for x in [c["target"], *c.get("aliases", [])]:
            if len(x) > 4:
                by_name[key(x)] = c["citation"]
    for c in cards:
        if not c.get("fields") or not set(c["fields"]) <= set(DYES + ["EYE_PRODUCT"]):
            continue
        hit = next((by_name[key(x)] for x in [c["target"], *c["aliases"]] if key(x) in by_name), None)
        if not hit:
            # Same CAS number as a colour index number other markets give this substance.
            cis = sorted({m for n in CAS_RE.findall(c["text"].split(" is restricted")[0])
                          for k in by_cas.get(n, ()) for m in re.findall(r"^CI ?(\d{5})$", k.strip())})
            hit = next((by_ci[x] for x in cis if x in by_ci), None)
        if not hit:
            continue
        fields = c.pop("fields")
        c["limits"] = [lim if lim.get("whenCategory") else dict(lim, whenCategory=f)
                       for lim in c.get("limits", []) for f in ([None] if lim.get("whenCategory") else fields)]
        if not c["limits"]:
            c.pop("limits")
        c["text"] = c["text"].replace(f" [{c['citation']}]", f" Also a permitted colourant ({hit}): outside the "
                                      f"fields above its use as a colourant follows Part 1. [{c['citation']}]")
        review["colourant"].append((c["citation"], c["target"], hit))


def main():
    rows = read_table(PDF, *PAGES)
    ns = [r["n"] for r in rows]
    # Sl No 99a is printed "99 a" on its own line.
    assert sorted(ns, key=lambda x: (int(re.match(r"\d+", x).group()), x)) == sorted(EXPECTED, key=lambda x: (int(re.match(r"\d+", x).group()), x)), \
        f"Annex B entries: got {len(ns)}, missing {set(EXPECTED) - set(ns)}, extra {set(ns) - set(EXPECTED)}"
    amd = read_table(AMD, *AMD_PAGES)
    assert [r["n"] for r in amd] == AMD_REPLACED, [r["n"] for r in amd]
    source = source_text(PDF) + source_text(AMD)
    printed = printed_text(PDF, AMD)
    by_cas = known_names()
    review = {"structured": [], "text_only": [], "scope_only": [], "colourant": [], "no_quote": [], "changed": [], "shared": [], "names": []}
    amd_by = {r["n"]: r for r in amd}
    cards = []
    for r in rows:
        if r["n"] in AMD_DELETED:
            continue
        if r["n"] in amd_by:
            new = amd_by[r["n"]]
            old_t = {k: flat(join(r["lines"][k])) for k in range(1, 6)}
            new_t = {k: flat(join(new["lines"][k])) for k in range(1, 6)}
            review["changed"].append((r["n"], [k + 1 for k in range(1, 6) if old_t[k] != new_t[k]]))
            cards.append(build(new, by_cas, source, printed, True, review))
        else:
            cards.append(build(r, by_cas, source, printed, r["n"] in AMD_TEXT_FIXES, review))
    shared_fields(cards, review)
    colourant_overlap(cards, review, by_cas)
    for c in cards:
        blob = json.dumps(c, ensure_ascii=False)
        assert "BSB" not in blob and "@" not in blob, c["id"]
    OUT.write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    write_review(cards, review, rows)
    print(f"{len(rows)} rows read; {len(cards)} cards; structured {len(review['structured'])}; "
          f"scope only {len(review['scope_only'])}; text-only {len(review['text_only'])}; "
          f"colourant overlap {len(review['colourant'])}; no quote {review['no_quote']}")


def write_review(cards, review, rows):
    lines = [
        "# India IS 4707 Part 2 Annex B (restricted): review notes",
        "",
        "Source: IS 4707 (Part 2) : 2025 (Fifth Revision, BIS, August 2025), Annex B \"List of substances which "
        "cosmetic products must not contain except subject to restrictions and conditions laid down\", with "
        "Amendment No. 1 (October 2026). Built by `scripts/ingest_india_is4707_part2b.py`.",
        "",
        "## Counts",
        "",
        f"- Entries in the source: {len(rows)} rows: Sl No 1-313 plus 8a, 8b, 8c, 10a, 10b, 15a and 99a "
        "(last Sl No 313; 99a is printed \"99 a\").",
        f"- Amendment No. 1 deletes Sl No {', '.join(AMD_DELETED)} (menthol; camphor): no card.",
        f"- Cards: {len(cards)} (one per entry; no entry split).",
        f"- Structured (field and/or % checked): {len(review['structured'])}.",
        f"- Field or product type checked, % kept as text (limit counted as another moiety): {len(review['scope_only'])}.",
        f"- Kept as text (WARN with the official wording): {len(review['text_only'])}.",
        f"- effectiveDate {EFFECTIVE} (the standard prints \"August 2025\"); amended entries {AMD_EFFECTIVE} "
        "(the amendment prints \"October 2026\").",
        "",
        "## Amendment No. 1 (October 2026)",
        "",
        "- Sl No 66-89 substituted: cards built from the amendment's rows, cited \"(Amd. 1)\". Columns that differ "
        "from the 2025 text (by column number; whitespace ignored):",
        *[f"  - {n}: {', '.join(f'({k})' for k in ks) or 'no text change'}" for n, ks in review["changed"]],
        "- Sl No 300 and 301: column (5) cross-references corrected ('(Sl No 301)' for '(Sl No 304)'; "
        "'(Sl No 300)' for '(Sl No 303)'); cited \"(Amd. 1)\", effective 2026-10-01.",
        "- Sl No 303 and 304 deleted.",
        "",
        "## Mapping",
        "",
        "Column (3) phrases -> app categories: hair dye substance in (non-)oxidative hair dye products -> that hair "
        "dye category; products for colouring eyelashes (and eyebrows) -> eye products; oral products / toothpaste "
        "-> oral hygiene; hair (care) products -> hair care, hair dyes, waving/straightening; rinse-off hair products "
        "-> the same, rinse-off; leave-on hair products -> hair care, leave-on; leave-on / rinse-off products -> that "
        "product type; nail products -> nail products and artificial nails; artificial nail systems; depilatories; "
        "hair waving or straightening / hair straighteners; antiperspirants / deodorants -> deodorants and "
        "antiperspirants; antidandruff shampoos -> hair care, rinse-off; other products / other uses -> fallback "
        "limit. 'All cosmetic products, with the exception of oral products' and 'Not to be used in oral products' "
        "-> excluded from oral hygiene. Any other phrase keeps the whole entry as text.",
        "",
        f"## Kept as text (WARN): {len(review['text_only'])}",
        "",
        *[f"- {n} {t}: {why}" for n, t, why in review["text_only"]],
        "",
        f"## Field or product type checked, % kept as text (limit counted as another moiety): {len(review['scope_only'])}",
        "",
        *[f"- {n} {t}: {why}" for n, t, why in review["scope_only"]],
        "",
        f"## Hair-dye entries that are also Part 1 colourants (WARN outside the hair-dye fields): {len(review['colourant'])}",
        "",
        *[f"- {cit} {t} <-> {p1}" for cit, t, p1 in review["colourant"]],
        "",
        f"## Same substance in several entries: fields joined, each entry's limits kept to its own fields: "
        f"{len(review['shared'])}",
        "",
        *[f"- {cit} {t} (also {o})" for cit, t, o in review["shared"]],
        "",
        "## Entries without a usable quote",
        "",
        f"- {', '.join(review['no_quote']) or 'none'}",
        "",
        "## Rule contract (2026-12-18)",
        "",
        "- Quotes: each card quotes its name cell and its column (4) cell (maximum concentration), so every "
        "structured limit's \"N percent\" is quoted.",
        "- Subscripts the word-position reader put after the formula are read in place: Sl No 50 "
        "\"AlxZr(OH)yClz\" (target corrected from \"... Al Zr(OH) Cl x y z ...\"), Sl No 266 "
        "\"C16-/C18-alkyltrimethylammonium chloride\".",
        "- Names recognised through other markets' cards (same CAS) are pinned for Sl No 162, 163, 207 and 281 "
        "(KNOWN_EXTRA), so that later edits to those cards do not change India's names; targets of 162 and 207 "
        "are pinned in TARGETS.",
        f"- Names not printed as such in the PDF text (two names of a cell glued across a footnote marker): "
        f"dropped, and the cell's segments split at footnote markers taken instead when printed: "
        f"{len(review['names'])} entries.",
        "",
        *[f"  - {n}: dropped {'; '.join(d)}" + (f" | added {'; '.join(a)}" if a else "") for n, d, a in review["names"]],
        "",
    ]
    REVIEW.write_text("\n".join(lines))


if __name__ == "__main__":
    main()
