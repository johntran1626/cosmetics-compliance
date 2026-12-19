#!/usr/bin/env python3
"""
Parse ASEAN Cosmetic Directive Annex II (prohibited substances) into rule cards.

Usage: python3 -I scripts/ingest_asean_annex_ii.py <annexes.pdf> <out.json> <review.md>

Reads table cells with `pdftotext -bbox-layout`, so each cell arrives as one block
with coordinates. Rows are rebuilt by matching each Ref No cell to the Substance and
CAS cells that overlap it vertically. Only the Python standard library is used.
"""
import html
import json
import re
import subprocess
import sys
import unicodedata
from datetime import date

SOURCE_URL = "https://go.gov.sg/annexes-of-the-asean-cosmetic-directive"
VERSION = "2026-1"
EFFECTIVE_DATE = "2026-06-22"
ANNEX_II_PAGES = (1, 101)

BLOCK_RE = re.compile(
    r'<block xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</block>',
    re.S,
)
WORD_RE = re.compile(r"<word[^>]*>(.*?)</word>")
LINE_RE = re.compile(r'<line xMin="[\d.]+" yMin="([\d.]+)" xMax="[\d.]+" yMax="([\d.]+)">(.*?)</line>', re.S)
RECT_RE = re.compile(r'<path[^>]*d="M ([\d.]+) ([\d.]+) L ([\d.]+) ([\d.]+) L ([\d.]+) ([\d.]+) L ([\d.]+) ([\d.]+) Z')
PAGE_RE = re.compile(r"<page [^>]*>(.*?)</page>", re.S)
REF_RE = re.compile(r"^A?\d+[a-z]?$")
# Kept for the review report wording only.
CONDITIONAL_RE = re.compile(
    r"\b(when|except|exception|unless|other than|if |provided|in concentrations?|as a)\b",
    re.I,
)
MARKERS_RE = re.compile(r"\s*\((INN|ISO|INCI|IUPAC)\)", re.I)


def blocks_by_page(pdf: str):
    first, last = ANNEX_II_PAGES
    out = subprocess.run(
        ["pdftotext", "-bbox-layout", "-f", str(first), "-l", str(last), pdf, "-"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    for page_no, page in enumerate(PAGE_RE.findall(out), start=first):
        blocks = []
        for m in BLOCK_RE.finditer(page):
            lines = [
                {
                    "y0": float(lm.group(1)),
                    "y1": float(lm.group(2)),
                    "text": " ".join(html.unescape(w) for w in WORD_RE.findall(lm.group(3))),
                }
                for lm in LINE_RE.finditer(m.group(5))
            ]
            text = join_lines(l["text"] for l in lines)
            blocks.append(
                {
                    "x0": float(m.group(1)),
                    "y0": float(m.group(2)),
                    "x1": float(m.group(3)),
                    "y1": float(m.group(4)),
                    "text": re.sub(r"\s+", " ", text).strip(),
                    "lines": lines,
                }
            )
        yield page_no, blocks


def join_lines(lines):
    """Join wrapped lines; a line ending in '-' was split mid-word (chemical names, CAS numbers)."""
    text = ""
    for line in lines:
        line = line.strip()
        if not line:
            continue
        text = text + line if text.endswith("-") or not text else f"{text} {line}"
    return text


def split_multi_ref_blocks(names, refs):
    """pdftotext can merge two tightly spaced rows into one block: split it line by line."""
    out = []
    for block in names:
        centers = [(r["y0"] + r["y1"]) / 2 for r in refs if overlaps(block, (r["y0"] + r["y1"]) / 2)]
        if len(centers) < 2 or len(block["lines"]) < 2:
            out.append(block)
            continue
        groups, current = [], None
        for line in block["lines"]:
            starts_row = any(line["y0"] - 2 <= c <= line["y1"] + 2 for c in centers)
            if starts_row and current and any(current["y0"] - 2 <= c <= current["y1"] + 2 for c in centers):
                current = None  # this line has its own Ref: start a new cell
            if current is None:
                current = {"x0": block["x0"], "x1": block["x1"], "y0": line["y0"], "y1": line["y1"], "parts": [], "lines": []}
                groups.append(current)
            current["parts"].append(line["text"])
            current["lines"].append(line)
            current["y1"] = line["y1"]
        for g in groups:
            g["text"] = re.sub(r"\s+", " ", join_lines(g.pop("parts"))).strip()
            out.append(g)
    return out


def merge_split_cells(names, anchored_ids):
    """Attach name blocks no Ref lines up with to the adjacent cell they continue (gap < 5pt)."""
    for orphan in [n for n in names if id(n) not in anchored_ids]:
        above = [n for n in names if id(n) in anchored_ids and 0 <= orphan["y0"] - n["y1"] < 5]
        below = [n for n in names if id(n) in anchored_ids and 0 <= n["y0"] - orphan["y1"] < 5]
        if above:
            target = above[0]
            target["text"] = join_lines([target["text"], orphan["text"]])
        elif below:
            target = below[0]
            target["text"] = join_lines([orphan["text"], target["text"]])
        else:
            continue
        target["y0"], target["y1"] = min(target["y0"], orphan["y0"]), max(target["y1"], orphan["y1"])
        orphan["merged"] = True


def column_edges(blocks):
    """Find the CAS and Ref column x-positions from this page's header row."""
    cas = next((b for b in blocks if b["text"].startswith("CAS Number")), None)
    ref = next((b for b in blocks if b["text"].startswith("Ref. No")), None)
    if not cas or not ref:
        return None
    return cas["x0"] - 15, ref["x0"] - 10


def overlaps(cell, y_center):
    return cell["y0"] - 1 <= y_center <= cell["y1"] + 1


# Category entries banned by contaminant level (no label name to match); covered by notCovered.
GROUP_REFS = {"1539", "1540", "1541", "1542"}
# Where a condition starts inside an entry, e.g. "X, when used as a fragrance ingredient".
CONDITION_START_RE = re.compile(
    r"\s*[,(]?\s*\b(when|except|with the exception|unless|other than|if|provided|in concentrations?|as a)\b",
    re.I,
)


def split_condition(name: str):
    """'Hydroquinone, with the exception of ...' -> ('Hydroquinone', True)."""
    m = CONDITION_START_RE.search(name)
    if not m or m.start() < 3:
        return name, False
    return name[: m.start()].strip(" ,;("), True


def split_combined(part: str):
    """'Ergocalciferol and Cholecalciferol' -> both names. Skips 'X and its salts' and lists."""
    pieces = [p.strip() for p in re.split(r"\s+and\s+(?!its\b|their\b|the\b)", part)]
    generic = re.compile(r"^(crude|refined|secondary|salts?|derivatives?|esters?|material|preparations?|compounds?)\b|\b(salts? of|category)\b|\[\d+\]|-$", re.I)
    if len(pieces) != 2 or any(
        "," in p or len(p) < 4 or p.count("(") != p.count(")") or p.count("[") != p.count("]") or generic.search(p)
        for p in pieces
    ):
        return []
    return pieces


def aliases_for(name: str, ref_no: str):
    """Names to match on. Conditional entries match on the name before the condition."""
    if ref_no in GROUP_REFS or re.search(r"\b(mixture|reaction mass)\b", name, re.I):
        return []
    base, _ = split_condition(name)
    base = MARKERS_RE.sub("", base).strip()
    base = re.sub(r"\s*\[\d+\]", "", base).strip().strip('"').strip()  # "[1]" links a name to its CAS number
    candidates = {base}
    # "Isobutyl 4-hydroxybenzoate (INCI: Isobutylparaben)": the INCI name is what labels carry.
    candidates.update(m.strip() for m in re.findall(r"\(INCI:\s*([^()]+)\)", base))
    for part in re.split(r";", base):
        part = part.strip()
        if re.fullmatch(r"\[[A-Za-z0-9-]+\]", part):  # bracketed abbreviation, e.g. "[NMA]"
            part = part[1:-1]
        if part.startswith("(") and part.endswith(")"):
            part = part[1:-1].strip()
        if not part:
            continue
        part = re.sub(r"\s+and its salts( and esters)?$", "", part).strip()
        candidates.add(part)
        m = re.match(r"^(.*?)\s+\(([^()]+)\)\s*$", part)  # "Long name (Short)", not "Nickel bis(phosphinate)"
        if m:
            outer, inner = m.group(1).strip(), re.sub(r"^INCI:\s*", "", m.group(2).strip())
            candidates.add(outer)
            if len(inner) > 3 and not re.search(r"\d", inner):
                candidates.add(inner)
        for piece in split_combined(m.group(1).strip() if m else part):
            candidates.add(piece)
    candidates.discard(name)
    return sorted(c for c in candidates if len(c) > 2)


def row_bands(pdf: str, page: int, ref_x: float):
    """Row boundaries (y) from the horizontal rules drawn across the Ref column."""
    svg = subprocess.run(["pdftocairo", "-svg", "-f", str(page), "-l", str(page), pdf, "-"],
                         check=True, capture_output=True, text=True).stdout
    ys = set()
    for m in RECT_RE.finditer(svg.split("</defs>", 1)[-1]):
        xs = [float(m.group(i)) for i in (1, 3, 5, 7)]
        yv = [float(m.group(i)) for i in (2, 4, 6, 8)]
        if max(yv) - min(yv) < 1.5 and max(xs) - min(xs) > 20 and min(xs) <= ref_x + 5 < max(xs):
            ys.add(round(min(yv), 1))
    return sorted(ys)


def band_of(y: float, bands):
    for top, bottom in zip(bands, bands[1:]):
        if top <= y < bottom:
            return (top, bottom)
    return None


# Cells whose parsed text is not what the source prints: the cell's text block took in the
# CAS/EC column ("87-62-7/1300-"), or its lines were joined with "; " where the source has a
# line break. The value is the cell as printed (pdftotext -raw); every run checks it is there.
PRINTED_NAMES = {
    "33": "Xylidines, their isomers, salts and halogenated and sulphonated derivatives",
    "451": ("Methyleugenol (CAS No 93-15-2) except for normal content in the natural essences used and "
            "provided that the concentration does not exceed: (a) 0.01 % in fine fragrance (b) 0.004 % in "
            "eau de toilette (c) 0.002 % in fragrance cream (d) 0.001 % in rinse-off products (e) 0.0002 % "
            "in other leave-on products and oral hygiene products"),
    "665": "2-Methoxyethanol [Ethylene glycol monomethyl ether (EGMME)]",
    "666": "2-Ethoxyethanol [Ethylene glycol monoethyl ether (EGMEE)]",
    "1333": ("4',5'-Dibromo-3',6'-dihydroxyspiro[isobenzofuran-1(3H),9'-[9H]xanthene]-3-one; "
             "4',5'-Dibromofluorescein; (Solvent Red 72) and its sodium salt (CI 45370) when used as a "
             "substance in hair dye products"),
    "1412": ('"Reaction mass of: dimethyl (2-(hydroxymethylcarbamoyl)ethyl)phosphonate; diethyl '
             '(2-(hydroxymethylcarbamoyl)ethyl)phosphonate; methyl ethyl (2-(hydroxymethylcarbamoyl)ethyl)phosphonate"'),
    "1457": "Nickel diarsenide [1] Nickel arsenide [2]",
    "1461": ("Nickel(II) sulfite [1] Nickel tellurium trioxide [2] Nickel tellurium tetraoxide [3] "
             "Molybdenum nickel hydroxide oxide phosphate [4]"),
    "1463": ("Dialuminium nickel tetraoxide [1] Nickel titanium trioxide [2] Nickel titanium oxide [3] "
             "Nickel divanadium hexaoxide [4] Cobalt dimolybdenum nickel octaoxide [5] Nickel zirkonium "
             "trioxide [6] Molybdenum nickel tetraoxide [7] Nickel tungsten tetraoxide [8] Olivine, nickel "
             "green [9] Lithium nickel dioxide [10] Molybdenum nickel oxide [11]"),
    "1507": ('"Diaminotoluene, methyl-phenylenediamine, technical product-reaction mass of '
             '[4-methyl-m-phenylenediamine and 2-methyl-m-phenylenediamine] Methyl-phenylene diamine; diaminotoluene"'),
    "1603": "9,10-anthraquinone Anthraquinone",
    "1708": "6-[(C10-C13)-alkyl-(branched, unsaturated)-2,5-dioxopyrrolidin-1-yl]hexanoic acid",
    "1711": "Fluopicolide (ISO); 2,6-dichloro-N-[3-chloro- 5-(trifluoromethyl)-2-pyridylmethyl]benzamide",
    "1713": ("N-(5-chloro-2-isopropylbenzyl)-N-cyclopropyl- 3-(difluoromethyl)-5-fluoro-1-methyl-1H-pyrazole- "
             "4-carboxamide; isoflucypram"),
    "1714": ("Reaction mass of 3-(difluoromethyl)-1-methyl-N-[(1RS,4SR,9RS)-1,2,3,4-tetrahydro- "
             "9-isopropyl-1,4-methanonaphthalen-5-yl]pyrazole- 4-carboxamide and 3-(difluoromethyl)-1-methyl-N- "
             "[(1RS,4SR,9SR)-1,2,3,4-tetrahydro-9-isopropyl-1,4-methanonaphthalen-5-yl]pyrazole- 4-carboxamide "
             "[≥ 78 % syn isomers ≤ 15 % anti isomers relative content]; isopyrazam"),
    "1720": "Bentazone (ISO); 3-isopropyl-2,1,3-benzothiadiazine- 4-one-2,2-dioxide",
}
# Cells that run across a page break (1460, 1462, 1626) or whose lines interleave with the CAS
# and Ref columns in both reading orders (1375): no printed string holds the whole cell, so the
# target is the cell's first name; the whole cell stays in the card text.
SPLIT_CELLS = {"1375", "1460", "1462", "1626"}
CAS_TAIL_RE = re.compile(r"\s+\d{2,7}-[\d-]*$")
# Names in a cell that the row parse lost at a page break (printed in the source; checked on every run).
MISSED_NAMES = {"1460": ["Nickel(II) neoundecanoate"], "1626": ["Phenol, 4-dodecyl-, branched"]}


# ---------------------------------------------------------------- source quotes (rule contract)
# The rule contract (src/lib/evals/contract) checks every quote and name against the saved PDF
# read with `pdftotext -layout` and `-raw`, ignoring case, whitespace and hyphens. SourceText
# reads the PDF the same way, so the scripts only emit quotes and names the contract will find.

def contract_norm(text: str) -> str:
    """Same normalisation as norm() in src/lib/evals/contract/source-text.ts."""
    t = unicodedata.normalize("NFKC", text).lower()
    t = re.sub("[‘’ʼ′]", "'", t)
    t = re.sub("[“”″]", '"', t)
    t = re.sub("[-‐‑‒–—―−]", "", t)
    t = re.sub("[\u0000-\u001f\u007f­​-‍﻿]", "", t)
    return re.sub(r"\s+", "", t)


PDF_GLYPHS = {"": "α", "": "β"}  # Symbol-font alpha/beta, mapped as the contract does


def fix_glyphs(text: str) -> str:
    for k, v in PDF_GLYPHS.items():
        text = text.replace(k, v)
    return text


class SourceText:
    """The saved source PDF as the rule contract reads it (both pdftotext reading orders)."""

    def __init__(self, pdf: str):
        parts = []
        for mode in ("-layout", "-raw"):
            out = subprocess.run(["pdftotext", mode, pdf, "-"], check=True, capture_output=True, text=True).stdout
            parts.append(contract_norm(fix_glyphs(out)))
        self.text = "\x01".join(parts)

    def has(self, text: str) -> bool:
        n = contract_norm(text)
        return bool(n) and n in self.text

    def fragments(self, text: str, max_chars: int = 300, min_chars: int = 4):
        """
        Verbatim quotes covering `text`: the longest runs of whole words found in the source,
        left to right (a cell parsed from the table layout can interleave with a neighbouring
        column in both reading orders). Words not in the source are skipped; one-word scraps
        shorter than min_chars are dropped. Stops once the quotes reach max_chars.
        """
        words = text.split()
        out, i, total = [], 0, 0
        while i < len(words) and total < max_chars:
            if not self.has(words[i]):
                i += 1
                continue
            j = i + 1
            while j < len(words) and self.has(" ".join(words[i : j + 1])):
                j += 1
            frag = " ".join(words[i:j])
            if len(contract_norm(frag)) >= min_chars or (j - i > 1):
                out.append(frag)
                total += len(frag)
            i = j
        return out

    def name_quotes(self, text: str, max_chars: int = 300):
        """Quotes for a name cell: its verbatim fragments, without scraps like "[1];"."""
        frags = self.fragments(text, max_chars)
        return [f for f in frags if len(re.findall(r"[A-Za-z]", f)) >= 3] or frags


NOTE_RE = re.compile(r"^(Exception for\b|Except\b|\*\))", re.I)


def join_row(parts):
    """Join a row's name blocks (top to bottom): list items with '; ', wrapped text with a space."""
    out = ""
    for text in parts:
        if not out:
            out = text
        elif re.match(r"^[a-z]", text) and not re.search(r"[;\])]$", out):
            out = f"{out} {text}"
        else:
            out = f"{out.rstrip(' ;')}; {text}"
    return out


def main(pdf: str, out_path: str, review_path: str):
    cards, problems, conditional, deleted, orphans, attached, notes = [], [], [], [], [], [], []
    src = SourceText(pdf)
    dropped_aliases, unsourced_targets = [], []
    seen = {}
    rows = []  # {"page", "ref", "parts": [(y, text)], "notes": [], "cas"}
    for page_no, blocks in blocks_by_page(pdf):
        edges = column_edges(blocks)
        if not edges:
            continue
        cas_x, ref_x = edges
        names = [b for b in blocks if b["x0"] < 150 and b["x1"] < ref_x and 90 < b["y0"] < 790]
        cas_cells = [b for b in blocks if cas_x <= b["x0"] < ref_x]
        refs = [
            b for b in blocks if b["x0"] >= ref_x and REF_RE.match(b["text"]) and b["y0"] > 90 and b["y0"] < 790
        ]
        names = split_multi_ref_blocks(names, refs)
        anchored = {
            id(n) for n in names for r in refs if overlaps(n, (r["y0"] + r["y1"]) / 2)
        }
        merge_split_cells(names, anchored)
        names = [n for n in names if not n.get("merged")]
        claimed = {
            id(n) for n in names for r in refs if overlaps(n, (r["y0"] + r["y1"]) / 2)
        }
        used = set()
        page_rows = []
        for ref in refs:
            yc = (ref["y0"] + ref["y1"]) / 2
            name_cell = next((n for n in names if overlaps(n, yc)), None)
            cas_cell = next((c for c in cas_cells if overlaps(c, yc)), None)
            if not name_cell:
                # A tall CAS cell can push the Ref below the name: go through the CAS cell,
                # then fall back to the nearest unclaimed name just above the Ref.
                free = [n for n in names if id(n) not in claimed]
                if cas_cell:
                    name_cell = next(
                        (n for n in free if n["y0"] <= cas_cell["y1"] and n["y1"] >= cas_cell["y0"]),
                        None,
                    )
                if not name_cell:
                    above = [n for n in free if 0 <= ref["y0"] - n["y0"] < 30]
                    name_cell = max(above, key=lambda n: n["y0"], default=None)
                if name_cell:
                    claimed.add(id(name_cell))
            if name_cell and name_cell["text"] in ("Substances",):
                name_cell = None
            if name_cell:
                used.add(id(name_cell))
            # No cell lines up: the row's text is picked up below from the drawn row it sits in.
            row = {"page": page_no, "ref": ref["text"], "yc": yc,
                   "parts": [(name_cell["y0"], name_cell["text"])] if name_cell else [],
                   "notes": [], "cas": cas_cell["text"] if cas_cell else "-"}
            rows.append(row)
            page_rows.append(row)

        # Name blocks no Ref lines up with: put each in the table row (between drawn rules) it sits in.
        # A row with no Ref on this page continues the last row of the previous page.
        free = [n for n in names if id(n) not in used and n["text"] not in ("Substances",)
                and not n["text"].startswith("Ref")]
        bands = row_bands(pdf, page_no, ref_x) if free else []
        for n in free:
            band = band_of((n["y0"] + n["y1"]) / 2, bands)
            owner = None
            if band:
                owner = next((r for r in page_rows if band[0] <= r["yc"] < band[1]), None)
                if owner is None and band[0] <= 91 and not any(r["yc"] < band[0] for r in page_rows):
                    owner = next((r for r in reversed(rows) if r["page"] < page_no), None)
            if owner is None:
                orphans.append((page_no, round(n["y0"]), n["text"]))
                continue
            if NOTE_RE.match(n["text"]):
                owner["notes"].append(n["text"])
                notes.append((owner["ref"], n["text"]))
            else:
                key = n["y0"] if owner["page"] == page_no else 10_000 + n["y0"]
                owner["parts"].append((key, n["text"]))
                attached.append((owner["ref"], n["text"]))

    for row in rows:
        ref_no, page_no, cas = row["ref"], row["page"], row["cas"]
        if not row["parts"]:
            problems.append(f"p{page_no}: Ref {ref_no} has no substance cell")
            continue
        name = fix_glyphs(join_row([t for _, t in sorted(row["parts"])]))
        if ref_no in seen:
            problems.append(
                f"p{page_no}: Ref {ref_no} appears twice ('{seen[ref_no]}' and '{name}')"
            )
            continue
        seen[ref_no] = name
        if re.match(r"(entry deleted|moved or deleted)\b", name, re.I):
            deleted.append(ref_no)
            continue
        if ref_no in GROUP_REFS:
            problems.append(f"p{page_no}: Ref {ref_no} is a category entry; covered by the market's notCovered list")
            continue
        _, is_conditional = split_condition(name)
        if is_conditional:
            conditional.append((ref_no, name, page_no))
        note = f" Note in the source: {'; '.join(row['notes'])}." if row["notes"] else ""
        aliases = aliases_for(name, ref_no)
        if ref_no in PRINTED_NAMES:
            name = PRINTED_NAMES[ref_no]
            if not src.has(name):
                sys.exit(f"PRINTED_NAMES[{ref_no!r}] is not in the source: {name}")
            aliases = sorted(set(aliases) | set(aliases_for(name, ref_no)) - {name})
        target = name
        if ref_no in SPLIT_CELLS:
            target = re.sub(r"\s*\[\d+\]$", "", name.split(";")[0]).strip()
            aliases = [a for a in aliases if a != target]
        aliases += [a for a in MISSED_NAMES.get(ref_no, []) if a not in aliases]
        # Only names printed in the source; derived joins ("A; B" with the (INN) markers
        # removed, "X and its salts") are not label names and are listed in the review file.
        # A trailing CAS fragment picked up from the next column ("Nickel acetate 373-02") is cut.
        aliases = [a if src.has(a) else CAS_TAIL_RE.sub("", a) for a in aliases]
        dropped_aliases.extend((ref_no, a) for a in aliases if not src.has(a))
        aliases = list(dict.fromkeys(a for a in aliases if src.has(a) and a != target))
        if not src.has(target):
            unsourced_targets.append((ref_no, target))
        cards.append(
            {
                "id": f"asean-ii-{ref_no.lower()}",
                "markets": ["ASEAN_ACD"],
                "kind": "INGREDIENT",
                "target": target,
                "aliases": aliases,
                **({"condition": name} if is_conditional else {}),
                "ruleStatus": "BANNED",
                "citation": f"ASEAN Cosmetic Directive Annex II/{ref_no}",
                "text": f"{name} must not form part of the composition of cosmetic products in ASEAN (CAS {cas}).{note}",
                "sourceQuotes": src.name_quotes(" ".join(t for _, t in sorted(row["parts"])) if ref_no in SPLIT_CELLS else name),
                "sourceUrl": SOURCE_URL,
                "effectiveDate": EFFECTIVE_DATE,
                "lastVerified": date.today().isoformat(),
            }
        )

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=1)

    with open(review_path, "w", encoding="utf-8") as f:
        f.write(f"# ASEAN Annex II parse report (version {VERSION}, {EFFECTIVE_DATE})\n\n")
        f.write(f"- Cards: {len(cards)}\n- Parse problems: {len(problems)}\n")
        f.write(f"- Deleted entries skipped: {len(deleted)} ({', '.join(deleted)})\n")
        f.write(f"- Conditional entries (match on the base name, verdict WARN with the condition): {len(conditional)}\n\n")
        f.write("## Parse problems\n\n")
        f.writelines(f"- {p}\n" for p in problems) if problems else f.write("None.\n")
        f.write(f"\n## Name blocks attached by table row ({len(attached)})\n\n")
        f.writelines(f"- {r}: {t}\n" for r, t in attached)
        f.write(f"\n## Source notes kept in card text ({len(notes)})\n\n")
        f.writelines(f"- {r}: {t}\n" for r, t in notes)
        f.write("\n## Unattached name blocks\n\n")
        f.writelines(f"- p{p} y{y}: {t}\n" for p, y, t in orphans) if orphans else f.write("None.\n")
        f.write("\n## Name corrections (rule contract, 2026-12-18)\n\n")
        f.write("Targets now match the source as printed (each checked against the PDF on every run):\n\n")
        f.writelines(f"- {r}: printed as '{n}'\n" for r, n in PRINTED_NAMES.items())
        f.write("- 217: the PDF's Symbol-font alpha (U+F061) is written as 'α'\n")
        f.writelines(f"- {r}: cell runs across a page break or interleaves with the CAS column; target is its first name, the whole cell stays in the text\n" for r in sorted(SPLIT_CELLS))
        f.writelines(f"- {r}: names lost at a page break added as aliases: {', '.join(n)}\n" for r, n in MISSED_NAMES.items())
        f.write(f"\n## Names not printed in the source as parsed ({len(unsourced_targets)})\n\n")
        f.writelines(f"- {r}: {n}\n" for r, n in unsourced_targets) if unsourced_targets else f.write("None.\n")
        f.write(f"\n## Derived aliases dropped: not printed in the source ({len(dropped_aliases)})\n\n")
        f.writelines(f"- {r}: {a}\n" for r, a in dropped_aliases) if dropped_aliases else f.write("None.\n")
        f.write("\n## Conditional entries\n\n")
        f.writelines(f"- {r} (p{p}): {n}\n" for r, n, p in conditional)

    print(f"{len(attached)} name blocks attached by table row, {len(notes)} notes, {len(orphans)} unattached")
    print(f"{len(cards)} cards, {len(problems)} problems, {len(conditional)} conditional, {len(deleted)} deleted skipped")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
