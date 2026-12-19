#!/usr/bin/env python3
"""
Parse ASEAN Cosmetic Directive Annex III (restricted substances) into rule cards.

Usage: python3 -I scripts/ingest_asean_annex_iii.py <annexes.pdf> <out.json> <review.md>

Annex III is a 6-column table (A Ref, B Substance/CAS, C Field of application,
D Max concentration, E Other limitations, F Label warnings) whose rows split into
parts (a), (b)... and run across pages. Words are read with `pdftotext -bbox`,
assigned to columns by x position and to rows by the Ref No in column A.

Structured concentration limits are produced only when they are unambiguous:
one percentage for the whole entry, or one percentage per line where each line's
field of application says "leave-on" or "rinse-off". Everything else stays as text,
so the verdict is WARN with the full official conditions.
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
VERSION = "2026-1"
EFFECTIVE_DATE = "2026-06-22"
PAGES = (103, 258)

# Column boundaries (x, points). Header letters A-F sit at x≈89/208/355/479/600/740 on
# every Annex III page; substance names start left of B's centre, hence 120 not 148.
BOUNDS = [120, 292, 415, 540, 662]
COLS = "ABCDEF"
HEADER_BOTTOM = 115
TITLE_BOTTOM = 50  # pages without a column header start right under the running title
FOOTER_TOP = 548

WORD_RE = re.compile(
    r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>'
)
PAGE_RE = re.compile(r"<page [^>]*>(.*?)</page>", re.S)
REF_RE = re.compile(r"^A?\d+[a-z]?$")
PCT_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*%")
MARKERS_RE = re.compile(r"\s*\((INN|ISO|INCI|IUPAC)\)", re.I)
COUNTRY_RE = re.compile(
    r"\b(Brunei|Cambodia|Indonesia|Lao|Laos|Malaysia|Myanmar|Philippines|Singapore|Thailand|Vietnam|Viet Nam)\b"
)


def column_of(x_center: float) -> str:
    for i, bound in enumerate(BOUNDS):
        if x_center < bound:
            return COLS[i]
    return COLS[-1]


def read_words(pdf: str):
    first, last = PAGES
    out = subprocess.run(
        ["pdftotext", "-bbox", "-f", str(first), "-l", str(last), pdf, "-"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    in_footnotes = False
    for page_no, page in enumerate(PAGE_RE.findall(out), start=first):
        raw = [
            (*(float(m.group(i)) for i in range(1, 5)), html.unescape(m.group(5)))
            for m in WORD_RE.finditer(page)
        ]
        # The header ends at the row of column letters A-F; rows can start right below it.
        # Text like "calculated as F" also yields lone letters, so require 4+ on one line.
        by_y = {}
        for w in raw:
            if w[4] in COLS and w[1] < 160:
                by_y.setdefault(round(w[1]), set()).add(w[4])
        letter_rows = [y for y, letters in by_y.items() if len(letters) >= 4]
        header_bottom = (min(letter_rows) + 6) if letter_rows else TITLE_BOTTOM
        # The annex's footnotes ("(1) These substances may be used singly...") follow the last
        # row (page 257) and run on to the next page: they are not part of any row.
        notes_top = next((w[1] for w in raw if w[4] == "(1)" and any(
            v[4] == "These" and abs(v[1] - w[1]) < 1 and 0 < v[0] - w[2] < 40 for v in raw)), None)
        if in_footnotes:
            notes_top = header_bottom
        if notes_top is not None:
            in_footnotes = True
        words = []
        for x0, y0, x1, y1, text in raw:
            if y0 < header_bottom or y0 > FOOTER_TOP or (notes_top is not None and y0 >= notes_top - 1):
                continue
            words.append({"page": page_no, "x0": x0, "y0": y0, "x1": x1, "y1": y1,
                          "text": text, "col": column_of((x0 + x1) / 2)})
        yield page_no, words


def group_lines(words):
    """Words → lines (same page, y within 3pt), each sorted left to right."""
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
        text = text + t if text.endswith("-") or not text else f"{text} {t}"
    return re.sub(r"\s+", " ", text).strip()


CAS_FRAGMENT_RE = re.compile(r"^\d{2,7}-")


def is_ref_line(line):
    a_words = [w for w in line["words"] if w["col"] == "A"]
    return bool(a_words) and bool(REF_RE.match(a_words[0]["text"])) and not (
        len(a_words) > 1 and a_words[1]["text"] not in ("to",)
    )


def build_rows(pdf: str):
    """
    Split lines into rows at each Ref No. The Ref is sometimes printed beside a row's
    second name line (e.g. ref 8 at a page top), so tightly spaced name lines just above
    it (gap <= 13pt) move into the new row when the ref line itself carries name text and
    a clear gap (> 15pt) or the page top separates them from the row before. CAS lines
    never move: rows like 95 and 186 print their own name below the ref instead.
    """
    rows, current = [], None
    for _page_no, words in read_words(pdf):
        page_lines = group_lines(words)
        for i, line in enumerate(page_lines):
            if is_ref_line(line):
                moved = []
                j = i
                while j > 0 and len(moved) < 3:
                    prev = page_lines[j - 1]
                    if is_ref_line(prev) or page_lines[j]["y0"] - prev["y0"] > 13:
                        break
                    b_text = " ".join(w["text"] for w in prev["words"] if w["col"] == "B")
                    if not b_text or CAS_FRAGMENT_RE.match(b_text) or b_text.startswith("CAS"):
                        break
                    moved.insert(0, prev)
                    j -= 1
                gap_above = j == 0 or page_lines[j]["y0"] - page_lines[j - 1]["y0"] > 15
                has_b = moved and any(w["col"] == "B" for w in moved[0]["words"])
                ref_has_b = any(w["col"] == "B" for w in line["words"])
                if moved and gap_above and has_b and ref_has_b and current is not None:
                    moved_ids = {id(w) for l in moved for w in l["words"]}
                    current["words"] = [w for w in current["words"] if id(w) not in moved_ids]
                else:
                    moved = []
                current = {"ref": line["words"][0]["text"] if line["words"][0]["col"] == "A" else
                           next(w["text"] for w in line["words"] if w["col"] == "A"),
                           "page": line["page"], "words": [w for l in moved for w in l["words"]]}
                rows.append(current)
            if current is not None:
                current["words"].extend(line["words"])
    return rows


def column_lines(row, col):
    return group_lines([w for w in row["words"] if w["col"] == col])


def substance_names(row):
    """Column B: names stacked with gaps, plus a 'CAS No' line."""
    groups, last = [], None
    for line in column_lines(row, "B"):
        is_cas = bool(re.match(r"(?i)cas\b", line["text"].strip()))
        if last is None or is_cas or line["page"] != last["page"] or line["y0"] - last["y0"] > 15:
            groups.append([])
        groups[-1].append(line)
        last = line
    names, cas_lines = [], []
    for g in groups:
        text = join_text(g)
        if re.match(r"(?i)cas\b", text):
            cas_lines.append(re.sub(r"(?i)^CAS\s*No\.?\s*", "", text))
            continue
        # Some names carry their own CAS number inline: keep the name, record the number.
        m = re.search(r"(?i)\s*CAS\s*No\.?\s*([\d-]+.*)$", text)
        if m:
            cas_lines.append(m.group(1))
            text = text[: m.start()].strip()
        if text and not re.search(r"(?i)intentionally blank|entry deleted", text):
            names.append(text)
    return names, " / ".join(cas_lines) or "-", len(cas_lines)


TRAILING_FOOTNOTE_RE = re.compile(r"\s*\(\s*\d{0,2}\s*\)?\s*$")


def clean_name(name: str) -> str:
    """Drop a trailing footnote marker: 'Benzyl alcohol(' / '... glutamate (20)'."""
    return TRAILING_FOOTNOTE_RE.sub("", name).strip()


def aliases_for(names):
    candidates = set()
    for name in names:
        base = clean_name(MARKERS_RE.sub("", name).strip())
        candidates.add(base)
        for part in base.split(";"):
            part = part.strip()
            candidates.add(re.sub(r"\s+and its salts( and esters)?$", "", part).strip())
            m = re.match(r"^(.*?)\s*\(([^()]+)\)\s*$", part)
            if m:
                candidates.add(m.group(1).strip())
                if len(m.group(2)) > 3 and not re.search(r"\d", m.group(2)):
                    candidates.add(m.group(2).strip())
    for c in list(candidates):
        # A plain list of short names ("Zinc acetate, zinc chloride, zinc gluconate") names each one.
        pieces = [p.strip() for p in c.split(",")]
        if len(pieces) >= 3 and all(re.fullmatch(r"[A-Za-z][A-Za-z\- ]{2,40}", p) and len(p.split()) <= 4 for p in pieces):
            candidates.update(pieces)
    return sorted(c for c in candidates if len(c) > 2 and not re.match(r"(?i)\(?CAS\b", c))


def product_type(text: str):
    t = text.lower()
    leave, rinse = "leave-on" in t or "leave on" in t, "rinse-off" in t or "rinse off" in t
    if leave == rinse:
        return None
    return "LEAVE_ON" if leave else "RINSE_OFF"


# A D-column segment that is only a concentration of the ingredient itself.
PLAIN_PCT_RE = re.compile(
    r"^\(?[a-z]?\)?\s*(\d+(?:[.,]\d+)?)\s*%\s*[’']?\s*"
    r"(calculated as [^()]{1,40}?|\(as [^()]{1,40}\))?\s*(in the ready[- ]for[- ]use preparation)?\s*$",
    re.I,
)
# Fields of use this checker can't verify from leave-on/rinse-off alone.
SPECIAL_FIELD_RE = re.compile(r"dye|nail|eyelash|eyebrow|eye|lip|child|bath|talc|oral|teeth|tooth|depilat|perm|wav|straighten|deodor|sun", re.I)
SCOPE_RE = re.compile(r"leave[- ]on|rinse[- ]off", re.I)


def split_parts(text: str):
    """'(a) 0.1% (b) 0.2%' -> ['(a) 0.1%', '(b) 0.2%']; no labels -> [text]."""
    parts = re.split(r"\s(?=\(?[a-h]\)\s)", " " + text)
    return [p.strip() for p in parts if p.strip()]


def structured_limits(row):
    """Only unambiguous cases; anything else returns [] and the conditions stay as text."""
    return limits_from_text(join_text(column_lines(row, "C")), join_text(column_lines(row, "D")))


def limits_from_text(c_text: str, d_text: str):
    """Field of application (C) and maximum concentration (D) as text -> structured limits or []."""
    if not PCT_RE.search(d_text):
        return []
    # "• Prohibited in X" bullets narrow the field further; they don't change the limit.
    c_core = re.sub(r"•\s*Prohibited in[^•]*", "", c_text).replace("•", " ").strip()
    if SPECIAL_FIELD_RE.search(c_core):
        return []
    d_parts = split_parts(d_text)
    if len(d_parts) == 1 and len(PCT_RE.findall(d_text)) > 1:
        d_parts = [p for p in re.split(r"(?<=%)\s+", d_text) if p]  # "0.1% 1.0%" (unlabelled, one per line)
    if not d_parts or not all(PLAIN_PCT_RE.match(p) for p in d_parts):
        return []
    pcts = [float(PLAIN_PCT_RE.match(p).group(1).replace(",", ".")) for p in d_parts]
    scopes = [m.group(0) for m in SCOPE_RE.finditer(c_core)]

    def to_type(scope: str):
        return "LEAVE_ON" if scope.lower().startswith("leave") else "RINSE_OFF"

    if not scopes:
        # No product-type split: one limit, and only if the field is "all products" or blank.
        if len(pcts) == 1 and (not c_core or re.fullmatch(r"(?i)(all )?(cosmetic )?products?", c_core)):
            return [{"maxPct": pcts[0]}]
        return []
    # Every leave-on / rinse-off scope needs exactly one limit, in order.
    if len(scopes) != len(pcts) or len({to_type(s) for s in scopes}) != len(scopes):
        return []
    leftover = SCOPE_RE.sub("", c_core)
    leftover = re.sub(r"(?i)\(?[a-h]\)|products?|hair|care|preparations?|only|professional use|\s", "", leftover)
    if leftover:
        return []  # some other qualifier we don't model
    return [{"appliesTo": to_type(sc), "maxPct": p} for sc, p in zip(scopes, pcts)]


# Field-of-application phrases -> product categories. A part must match a phrase in full.
FIELD_PHRASES = [
    (r"hair dye substance in oxidative hair dye products?", "HAIR_DYE_OXIDATIVE"),
    (r"hair dye substance in non-?oxidative hair dye products?", "HAIR_DYE_NON_OXIDATIVE"),
    (r"(products for )?oral hygiene products?( \(except mouthwash\))?|products for oral hygiene|mouthwash|toothpaste", "ORAL_HYGIENE"),
    (r"artificial nail systems?", "ARTIFICIAL_NAIL_SYSTEM"),
    (r"nail (care )?products|nail hardening products", "NAIL_PRODUCT"),
    (r"hair (care )?products|shampoos?|hair lotions( and shampoos)?|anti-?dandruff shampoo", "HAIR_CARE"),
    (r"depilatory products|depilatories", "DEPILATORY"),
    (r"hair waving or straightening products|hair straighteners?", "HAIR_WAVING_STRAIGHTENING"),
    (r"deodorants, antiperspirants and astringent lotions|anti-?perspirants", "DEODORANT_ANTIPERSPIRANT"),
]


def field_categories(c_text: str):
    """All parts recognised -> their categories; anything else -> [] (not limited by category)."""
    t = c_text.lower()
    t = re.sub(r"use for dyeing eyelashes and eyebrows is not permitted\.?", "", t)
    t = re.sub(r"1\. general use 2\. professional use", "", t)
    t = re.sub(r"\bnon- oxidative", "non-oxidative", t).replace("harden ing", "hardening")
    t = re.sub(r"\s+", " ", t).strip(" .")
    if not t:
        return []
    parts = [p.strip(" .:;") for p in re.split(r"\(?\b[a-h]\)\s*", t) if p.strip(" .:;")]
    categories = []
    for part in parts:
        match = next((cat for rx, cat in FIELD_PHRASES if re.fullmatch(rx, part)), None)
        if not match:
            return []
        if match not in categories:
            categories.append(match)
    return categories


# Names whose parsed text is not what the source prints (checked against the PDF on every run):
# III/50 prints its formula with subscripts (AlxZr (OH)yClz) that the line grouping split off.
PRINTED_NAMES = {
    "50": ("Aluminium zirconium chloride hydroxide complexes AlxZr (OH)yClz and the aluminium zirconium "
           "chloride hydroxide glycine complexes"),
}


def main(pdf: str, out_path: str, review_path: str):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ingest_asean_annex_ii import SourceText  # the rule contract's reading of the source

    src = SourceText(pdf)
    dropped_aliases, unsourced_targets = [], []
    rows = build_rows(pdf)
    cards, skipped, no_name, countries, seen, merged_suspects = [], [], [], [], set(), []
    structured = 0
    fields_count = {True: 0, False: 0}
    for row in rows:
        names, cas, cas_count = substance_names(row)
        if cas_count > 2:
            merged_suspects.append(f"{row['ref']} ({cas_count} CAS lines: {names[0][:50] if names else '?'})")
        cols = {c: join_text(column_lines(row, c)) for c in "CDEF"}
        joined = " ".join([*names, *cols.values()])
        # A note like "Except Indonesia" in the substance column belongs in the card text, not the names.
        notes = [n for n in names if re.match(r"^Except\b", n)]
        names = [n for n in names if n not in notes]
        if not names or re.search(r"intentionally (left )?blank|entry deleted|^deleted", names[0], re.I):
            (skipped if names else no_name).append(row["ref"])
            continue
        if row["ref"] in seen:
            no_name.append(f"{row['ref']} (duplicate ref)")
            continue
        seen.add(row["ref"])
        if COUNTRY_RE.search(joined):
            countries.append((row["ref"], names[0], COUNTRY_RE.findall(joined)))
        limits = structured_limits(row)
        structured += bool(limits)
        parts = [f"{clean_name(names[0])} is restricted in ASEAN (CAS {cas})."]
        if cols["C"]:
            parts.append(f"Field of application: {cols['C']}.")
        if cols["D"]:
            parts.append(f"Maximum concentration: {cols['D']}.")
        if cols["E"]:
            parts.append(f"Other limitations: {cols['E']}.")
        if cols["F"]:
            parts.append(f"Label warnings: {cols['F']}.")
        if notes:
            parts.append(f"Note in the source: {'; '.join(notes)}.")
        target = clean_name(names[0])
        aliases = [a for a in aliases_for(names) if a != target]
        if row["ref"] in PRINTED_NAMES:
            target = PRINTED_NAMES[row["ref"]]
            if not src.has(target):
                sys.exit(f"PRINTED_NAMES[{row['ref']!r}] is not in the source: {target}")
            parts[0] = parts[0].replace(clean_name(names[0]), target, 1)
        # Only names printed in the source (derived joins are listed in the review file).
        dropped_aliases.extend((row["ref"], a) for a in aliases if not src.has(a))
        aliases = [a for a in aliases if src.has(a)]
        if not src.has(target):
            unsourced_targets.append((row["ref"], target))
        quotes = src.name_quotes(target) + (src.fragments(cols["D"], min_chars=2) if cols["D"] else [])
        card = {
            "id": f"asean-iii-{row['ref'].lower()}",
            "markets": ["ASEAN_ACD"],
            "kind": "INGREDIENT",
            "target": target,
            "aliases": aliases,
            "ruleStatus": "RESTRICTED",
            "citation": f"ASEAN Cosmetic Directive Annex III/{row['ref']}",
            "text": " ".join(parts),
            "sourceQuotes": list(dict.fromkeys(quotes)),
            "sourceUrl": SOURCE_URL,
            "effectiveDate": EFFECTIVE_DATE,
            "lastVerified": date.today().isoformat(),
        }
        if limits:
            card["limits"] = limits
        fields = field_categories(cols["C"])
        fields_count[bool(fields)] += 1
        if fields:
            card["fields"] = fields
        cards.append(card)

    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=1)
    with open(review_path, "w", encoding="utf-8") as f:
        f.write(f"# ASEAN Annex III parse report (version {VERSION}, {EFFECTIVE_DATE})\n\n")
        f.write(f"- Cards: {len(cards)} ({structured} with structured concentration limits; the rest WARN with full conditions)\n")
        f.write(f"- Cards limited to product categories (field of application recognised): {fields_count[True]}\n")
        f.write(f"- Blank/deleted refs skipped: {', '.join(skipped) or 'none'}\n")
        f.write(f"- Rows with no substance name: {', '.join(no_name) or 'none'}\n")
        f.write(f"- Rows that may be two rows merged (>2 CAS lines): {', '.join(merged_suspects) or 'none'}\n\n")
        f.write("## Corrections (rule contract, 2026-12-18)\n\n")
        f.writelines(f"- {r}: target printed as '{n}'\n" for r, n in PRINTED_NAMES.items())
        f.write("- 346: the annex footnotes after the last row are no longer read into it (text and two junk aliases removed)\n\n")
        f.write(f"## Names not printed in the source as parsed ({len(unsourced_targets)})\n\n")
        f.writelines(f"- {r}: {n}\n" for r, n in unsourced_targets) if unsourced_targets else f.write("None.\n")
        f.write(f"\n## Derived aliases dropped: not printed in the source ({len(dropped_aliases)})\n\n")
        f.writelines(f"- {r}: {a}\n" for r, a in dropped_aliases) if dropped_aliases else f.write("None.\n")
        f.write("\n## Entries mentioning specific ASEAN countries (possible national differences)\n\n")
        f.writelines(f"- {r}: {n} ({', '.join(sorted(set(c)))})\n" for r, n, c in countries)
    print(f"merged suspects: {merged_suspects}")
    print(f"fields recognised on {fields_count[True]} cards")
    print(f"{len(cards)} cards, {structured} structured, {len(skipped)} blank, {len(no_name)} unnamed, {len(countries)} country-specific")


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
