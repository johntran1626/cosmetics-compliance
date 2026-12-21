"""Build rule cards for China STSC 2015 Tables 3–7 (restricted substances, preservatives,
UV filters, colorants, hair dyes) and the later NMPA revisions to them.

Usage: python3 -I scripts/ingest_china_stsc_limits.py data/sources/china/stsc-2015.pdf \
           data/rules/china/iecic.json data/rules/china/stsc-tables-3-7.json data/rules/china/stsc-tables-3-7-review.md

Rows come from china_stsc_tables.py (ruled cells). Structured limits are produced only when
unambiguous, as for ASEAN Annex III/VI/VII: one percentage per part whose scope is exactly
"驻留类产品" (leave-on) or "淋洗类产品" (rinse-off), or one percentage with no scope. Entries whose
limit depends on purpose (Table 3 note 1, Table 4 note 2, Table 5 note 2: preservative or not,
UV filter or colorant) get no structured limit, except the curated pairs in DUAL_CAPS, whose
cap is the highest limit across both purposes (above it, every purpose is exceeded).
Everything else is RESTRICTED with the full official conditions (WARN).
"""

import json
import os
import re
import sys
import unicodedata
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import china_stsc_tables as tables  # noqa: E402

SOURCE_URL = "https://www.nmpa.gov.cn/directory/web/nmpa/images/MjAxNcTqtdoyNji6xbmruOa4vbz+LnBkZg==.pdf"
TODAY = date.today().isoformat()
PCT_RE = re.compile(r"(\d+(?:\.\d+)?)\s*%")
PART_RE = re.compile(r"\(([a-h])\)")
FOOTNOTE_RE = re.compile(r"\s*\(\s*\d\s*\)?\s*$|^\s*\(\d\)\s*")
TABLE_NAMES = {3: "restricted substance", 4: "permitted preservative", 5: "permitted UV filter",
               6: "permitted colorant", 7: "permitted hair dye"}
PURPOSE_NOTE = {3: "(1)", 4: "(2)", 5: "(2)"}
PURPOSE_TEXT = {
    3: "When used as a preservative, Table 4 applies; for other uses the ingredient and its function must be on the label (Table 3 note 1).",
    4: "When not used as a preservative, Table 3 applies (Table 4 note 2).",
    5: "When used as a colorant, Table 6 applies; total use in sunscreen products must not exceed 25% (Table 5 note 2).",
}

# Dual-listed substances: the highest limit across both purposes, per product type.
DUAL_CAPS = {
    (3, 8): [{"appliesTo": "LEAVE_ON", "maxPct": 2.0}, {"appliesTo": "RINSE_OFF", "maxPct": 3.0}],
    (4, 42): [{"appliesTo": "LEAVE_ON", "maxPct": 2.0}, {"appliesTo": "RINSE_OFF", "maxPct": 3.0}],
    (3, 21): [{"appliesTo": "LEAVE_ON", "maxPct": 0.1}, {"appliesTo": "RINSE_OFF", "maxPct": 1.5}],
    (4, 51): [{"appliesTo": "LEAVE_ON", "maxPct": 0.1}, {"appliesTo": "RINSE_OFF", "maxPct": 1.5}],
    (3, 4): [{"appliesTo": "LEAVE_ON", "maxPct": 0.5}, {"appliesTo": "RINSE_OFF", "maxPct": 2.5}],
    (4, 7): [{"appliesTo": "LEAVE_ON", "maxPct": 0.5}, {"appliesTo": "RINSE_OFF", "maxPct": 2.5}],
    (3, 6): [{"appliesTo": "RINSE_OFF", "maxPct": 2.0}],
    (4, 38): [{"appliesTo": "RINSE_OFF", "maxPct": 2.0}],
}
DUAL_PARTNER = {(3, 8): (4, 42), (4, 42): (3, 8), (3, 21): (4, 51), (4, 51): (3, 21),
                (3, 4): (4, 7), (4, 7): (3, 4), (3, 6): (4, 38), (4, 38): (3, 6)}
DUAL_PRODUCT_TYPES = {(3, 6): ["RINSE_OFF"], (4, 38): ["RINSE_OFF"]}

# Revisions published after 2015 that replace a row. The new card applies from `effective`
# (WARN with the date before then); the old card is superseded on that date.
REVISIONS = [
    {"t": 3, "n": 8, "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att11.txt",
     "quote": "体用产品、接触粘膜的产品", "limits": DUAL_CAPS[(3, 8)], "limit_quotes": ["(a) 3.0%", "(b) 2.0%"],
     "text": "Salicylic acid (revised): (a) rinse-off hair products 3.0%; (b) leave-on and rinse-off skin products other than body, mucous-membrane-contact (e.g. eye shadow, mascara, eyeliner, lipstick) and deodorant products 2.0%; (c) body, mucous-membrane-contact and deodorant products 0.5%. Not for products for children under 3 or with an inhalation risk. Label: contains salicylic acid; not for children under 3."},
    {"t": 4, "n": 16, "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att12.txt",
     "quote": "Climbazole",
     "text": "Climbazole (revised): (a) 0.5% in rinse-off hair products; (b) 0.2% in face (including neck), eye, lip and leave-on hair products."},
    {"t": 4, "n": 31, "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att13.txt",
     "quote": "Methylisothiazolinone", "limit_quotes": ["0.0015%"], "limits": [{"appliesTo": "RINSE_OFF", "maxPct": 0.0015}], "productTypes": ["RINSE_OFF"],
     "text": "Methylisothiazolinone (revised): 0.0015%, rinse-off products only."},
    {"t": 4, "n": 40, "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att14.txt",
     "quote": "Polyaminopropyl biguanide", "limit_quotes": ["0.1%"], "limits": [{"maxPct": 0.1}],
     "text": "Polyaminopropyl biguanide (revised): 0.1%; not for products with an inhalation risk."},
    {"t": 5, "n": 3, "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att15.txt",
     "quote": "Benzophenone-3", "limit_quotes": ["(a) 面部（含颈部）产品、眼部产品、口唇产品和手部产品6%"], "limits": [{"maxPct": 6.0}],
     "text": "Benzophenone-3 (revised): (a) face (including neck), eye, lip and hand products 6%, not for products with an inhalation risk; (b) body products 2.2%; (c) other products 0.5%. Label: contains benzophenone-3."},
    {"t": 5, "n": 17, "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att16.txt",
     "quote": "Homosalate", "limit_quotes": ["面部（含颈部）产品、眼部产品、口唇产品 7.34%"], "limits": [{"maxPct": 7.34}],
     "text": "Homosalate (revised): face (including neck), eye and lip products only, 7.34%; not for products with an inhalation risk."},
    {"t": 5, "n": 20, "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att17.txt",
     "quote": "Octocrylene", "limit_quotes": ["(a) 气雾产品9% (b) 其他产品10%"], "limits": [{"maxPct": 10.0}],
     "text": "Octocrylene (revised): (a) aerosol products 9%; (b) other products 10%."},
    {"t": 7, "n": 73, "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att18.txt",
     "quote": "Toluene-2,5-diamine", "limit_quotes": ["2.0%"], "dye": ("2.0", None),
     "text": "Toluene-2,5-diamine (revised): oxidative hair dye products 2.0%. Label: contains phenylenediamines."},
    {"t": 7, "n": 74, "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att19.txt",
     "quote": "Toluene-2,5-diamine sulfate", "limit_quotes": ["2.0%（以游离基计）"], "dye": ("2.0", None),
     "text": "Toluene-2,5-diamine sulfate (revised): oxidative hair dye products 2.0% (as free base). Label: contains phenylenediamines."},
    {"t": 4, "n": 34, "notice": "NMPA 2026 No.48", "effective": "2028-06-01", "file": "amendments/2026-48-att2.txt",
     "quote": "Biphenyl-2-ol and its salts", "limit_quotes": ["(a)总量0.2%（以苯酚计）", "(b)总量0.15%（以苯酚计）"],
     "limits": [{"appliesTo": "RINSE_OFF", "maxPct": 0.2}, {"appliesTo": "LEAVE_ON", "maxPct": 0.15}],
     "text": "o-Phenylphenol and its salts (revised): (a) rinse-off products 0.2% total (as phenol); (b) leave-on products 0.15% total (as phenol); not for products with an inhalation risk. Label (rinse-off): avoid contact with eyes."},
    {"t": 7, "n": 37, "notice": "NMPA 2026 No.48", "effective": "2028-06-01", "file": "amendments/2026-48-att3.txt",
     "quote": "Acid Violet 43", "limit_quotes": ["0.5%"], "dye": (None, "0.5"),
     "text": "Acid Violet 43 (CI 60730) (revised): non-oxidative hair dye products 0.5%; dye purity at least 80% with impurity limits."},
]
# Rows a later notice abolishes or turns into a ban (Table 1), from the given date.
SUPERSEDED = {
    (4, 43): ("2026-07-01", "NMPA 2026 No.48 abolished this mercury preservative entry; mercury compounds are banned (Table 1 #888)."),
    (4, 47): ("2026-07-01", "NMPA 2026 No.48 abolished this mercury preservative entry; mercury compounds are banned (Table 1 #888)."),
    (5, 2): ("2027-01-01", "NMPA 2026 No.6 moves 4-methylbenzylidene camphor to the banned list (Table 1 #1291)."),
    (7, 34): ("2027-01-01", "NMPA 2026 No.6 moves 6-amino-m-cresol to the banned list (Table 1 #1292)."),
    (3, 21): ("2028-01-01", "NMPA 2026 No.6 moves zinc pyrithione to the banned list (Table 1 #1297)."),
    (4, 51): ("2028-01-01", "NMPA 2026 No.6 moves zinc pyrithione to the banned list (Table 1 #1297)."),
}
# New hair dye rows (NMPA 2026 No.113, in force on publication).
NEW_DYES = [
    {"n": 76, "cn": "酸性黄23号", "inci": "Acid Yellow 23", "ci": "CI 19140", "dye": (None, "0.5"),
     "file": "amendments/2026-113-att5.txt", "quote": "ACID YELLOW 23", "limit_quotes": ["0.5%"], "note": "Dye purity at least 87% with impurity limits."},
    {"n": 77, "cn": "酸性蓝9号", "inci": "Acid Blue 9", "ci": "CI 42090", "dye": (None, "0.5"),
     "file": "amendments/2026-113-att3.txt", "quote": "ACID BLUE 9", "limit_quotes": ["0.5%"], "note": "Dye purity at least 85% with impurity limits."},
    {"n": 78, "cn": "碱性紫2号", "inci": "Basic Violet 2", "ci": "CI 42520", "dye": ("1.0", "0.5"),
     "file": "amendments/2026-113-att4.txt", "quote": "BASIC VIOLET 2", "limit_quotes": ["1.0%", "0.5%"], "note": ""},
]
NOTES = {
    (6, 44): "NMPA 2026 No.113 revised the impurity requirements of this entry (in force on publication).",
}


def nfkc(s):
    s = unicodedata.normalize("NFKC", (s or "").replace("\uf061", "α").replace("\uf062", "β"))
    s = re.sub(r"\s+", " ", s).strip()
    # PDF text puts spaces between spaced-out Chinese characters ("羟 基 酸"); Chinese has none.
    return re.sub(r"(?<=[\u4e00-\u9fff，、：；（）])\s+(?=[\u4e00-\u9fff，、：；（）])", "", s)


def squash(s):
    """Matching form used by the rule contract: NFKC, lower case, no hyphens or whitespace."""
    s = unicodedata.normalize("NFKC", s).lower().replace("\u2019", "'")
    s = re.sub(r"[\-\u2010-\u2015\u2212]", "", s)
    return re.sub(r"[\s\x00-\x1f\x7f\u00ad\u200b-\u200d\ufeff]+", "", s)


def source_corpus(pdf):
    """The saved source as the rule contract reads it (pdftotext -layout and -raw), squashed."""
    import subprocess
    out = [subprocess.run(["pdftotext", mode, pdf, "-"], check=True, capture_output=True, text=True).stdout
           for mode in ("-layout", "-raw")]
    return squash("\n".join(out).replace("\uf061", "α").replace("\uf062", "β"))


def row_quotes(row, corpus):
    """Verbatim quotes for a row: each printed line of its cells (name, scope, limits, conditions,
    warnings), kept only where that line is found as printed in the source text."""
    out = []
    for band in row["cells"]:
        for col, lines in sorted(band.get("_lines", {}).items(), key=lambda kv: int(kv[0])):
            if int(col) == 0:
                continue  # serial number
            for line in lines:
                words = re.sub(r"\s+", " ", line.replace("\uf061", "α").replace("\uf062", "β")).strip().split(" ")
                # The whole line, or else its longest leading part printed as such (a subscript
                # such as the 3 of NH3 is read at the end of the line).
                for k in range(len(words), 0, -1):
                    q = " ".join(words[:k])
                    if (len(squash(q)) >= 4 or "%" in q) and squash(q) in corpus:
                        out.append(q)
                        break
    return list(dict.fromkeys(out))


def clean(s):
    s = nfkc(s)
    s = re.sub(r"\s*\(\d\)", "", s)          # footnote markers
    s = re.sub(r"\s*\((INN|INCI)\)", "", s)
    return s.strip(" ,;")


def repair(name, known):
    """Undo a line-wrap space ("dioxan e") when the joined name is a known IECIC name."""
    if name.lower() in known:
        return name
    parts = name.split(" ")
    for i in range(1, len(parts)):
        cand = " ".join(parts[:i - 1] + [parts[i - 1] + parts[i]] + parts[i + 1:])
        if cand.lower() in known:
            return cand
    return name


def split_parts(text):
    """'(a) X (b) Y' -> {'a': 'X', 'b': 'Y'}; no markers -> {'': text}."""
    marks = list(PART_RE.finditer(text))
    if not marks:
        return {"": text.strip()}
    out = {}
    for m, nxt in zip(marks, marks[1:] + [None]):
        out.setdefault(m.group(1), (text[m.end(): nxt.start() if nxt else len(text)]).strip())
    return out


def single_pct(text):
    pcts = PCT_RE.findall(text or "")
    return float(pcts[0]) if len(pcts) == 1 else None


SCOPE_TYPES = {"驻留类产品": "LEAVE_ON", "淋洗类产品": "RINSE_OFF"}


def structured(scope, conc):
    """Limits from scope/concentration cells, or None when not unambiguous."""
    scopes, concs = split_parts(nfkc(scope).replace(" ", "")), split_parts(nfkc(conc))
    if set(scopes) != set(concs) and not (len(concs) == 1 and set(scopes) == {""}):
        if not (scopes == {"": ""} and len(concs) == 1):
            return None, None
    limits, types = [], []
    for key, c in concs.items():
        pct = single_pct(c)
        s = scopes.get(key, "")
        if pct is None:
            return None, None
        if not s:
            limits.append({"maxPct": pct})
        elif s in SCOPE_TYPES:
            limits.append({"appliesTo": SCOPE_TYPES[s], "maxPct": pct})
            types.append(SCOPE_TYPES[s])
        else:
            return None, None
    return limits, (sorted(set(types)) if types and len(set(types)) == 1 else [])


def row_cells(row):
    """Merge a row's bands: text per column, continuation bands appended."""
    merged = {}
    for band in row["cells"]:
        for k, v in band.items():
            if str(k).startswith("_") or not v:
                continue
            k = str(k)
            merged[k] = f"{merged[k]} {v}" if k in merged else v
    return merged


def names_for(cells, t, known):
    if t == 6:
        ci = clean(cells.get("1", ""))
        names = [n for n in [ci, clean(cells.get("2", "")).title() if cells.get("2") else "", clean(cells.get("4", ""))] if n]
        if ci:
            names.append(ci.replace(" ", ""))
        return names
    if t == 7:
        cn, inci = clean(cells.get("1", "")), repair(clean(cells.get("2", "")), known)
        m = re.search(r"\((CI \d+)\)", cn)
        return [n for n in [inci, re.sub(r"\(CI \d+\)", "", cn).strip(), cn, m.group(1) if m else ""] if n]
    cn, en, inci = clean(cells.get("1", "")), clean(cells.get("2", "")), clean(cells.get("3", ""))
    inci, en = repair(inci, known), repair(en, known)
    names = [n for n in [inci, en, cn] if n]
    for x in (inci, en):
        base = re.sub(r"\s+and (its|their) (salts|esters)( and (salts|esters))?$", "", x).strip()
        if base and base != x:
            names.append(base)
    return names


CATIONS = ["Sodium", "Potassium", "Calcium", "Magnesium", "Ammonium", "MEA", "DEA", "TEA"]
ESTERS = ["Methyl", "Ethyl", "Propyl", "Isopropyl", "Butyl", "Isobutyl", "Phenyl"]


def salts_and_esters(en, known):
    """Table 4 note 1c: 'salts' = Na, K, Ca, Mg, ammonium and alkanolamine salts; 'esters' = methyl,
    ethyl, propyl, isopropyl, butyl, isobutyl and phenyl esters. Only names IECIC lists are kept."""
    m = re.match(r"^(.*?)(\w+)ic acid,? (?:and )?its (salts|salts and esters)$", en, re.I)
    if not m:
        return []
    stem = f"{m.group(1)}{m.group(2)}ate"
    names = [f"{c} {stem}" for c in CATIONS]
    if "esters" in m.group(3):
        names += [f"{e} {stem}" for e in ESTERS]
    return [n for n in names if n.lower() in known]


def build(pdf, known):
    cards, review, unstructured = [], [], []
    corpus = source_corpus(pdf)
    quotes = {}
    for t in (3, 4, 5, 6, 7):
        for row in tables.read_table(pdf, t):
            quotes[(t, row["n"])] = row_quotes(row, corpus)
            n = row["n"]
            c = row_cells(row)
            raw = " ".join(c.get(k, "") for k in ("1", "2", "3", "4"))
            purpose = t in PURPOSE_NOTE and PURPOSE_NOTE[t] in nfkc(raw).replace(" ", "")
            subs = [b["_sub"] for b in row["cells"] if b.get("_sub")]
            if subs and t in (3, 4, 5):
                # A row that lists several substances ((1), (2)): names per substance, not merged.
                names = [x for sub in subs[0] for x in names_for({str(k): v for k, v in sub.items()}, t, known)]
            else:
                names = names_for(c, t, known)
            if t == 4:
                names += salts_and_esters(clean(c.get("2", "")), known)
            names = list(dict.fromkeys(names))
            if not names:
                review.append(f"T{t}#{n}: no name")
                continue
            card = {"id": f"cn-stsc-{t}-{n}", "markets": ["CN_NMPA"], "kind": "INGREDIENT",
                    "target": names[0], "aliases": names[1:], "ruleStatus": "RESTRICTED",
                    "citation": f"China STSC 2015 Table {t}/{n}", "sourceUrl": SOURCE_URL, "lastVerified": TODAY}
            label = names[0]
            parts = [f"{label} is a {TABLE_NAMES[t]} in China (STSC 2015 Table {t} #{n})."]
            if t == 3:
                scope, conc, other, warn = c.get("4", ""), c.get("5", ""), c.get("6", ""), c.get("7", "")
            elif t == 4:
                conc, scope, warn, other = c.get("4", ""), c.get("5", ""), c.get("6", ""), ""
            elif t == 5:
                conc, other, warn, scope = c.get("4", ""), c.get("5", ""), c.get("6", ""), ""
            if t in (3, 4, 5):
                for label_, v in (("Field of use", scope), ("Maximum concentration", conc),
                                  ("Other limits", other), ("Label warnings", warn)):
                    if v:
                        parts.append(f"{label_}: {nfkc(v)}.")
                if (t, n) in DUAL_CAPS:
                    card["limits"] = DUAL_CAPS[(t, n)]
                    if (t, n) in DUAL_PRODUCT_TYPES:
                        card["productTypes"] = DUAL_PRODUCT_TYPES[(t, n)]
                    parts.append("Cap checked: the highest limit across its preservative and non-preservative uses.")
                elif not purpose:
                    if t == 4 and scope and scope.replace(" ", "") not in SCOPE_TYPES:
                        limits, types = (None, None)
                        pct = single_pct(conc) if not PART_RE.search(conc) else None
                        if pct is not None:  # scope column holds conditions, not a product type
                            limits, types = [{"maxPct": pct}], []
                    else:
                        limits, types = structured(scope, conc)
                    if limits:
                        card["limits"] = limits
                        if types:
                            card["productTypes"] = types
                if purpose:
                    parts.append(PURPOSE_TEXT[t])
            elif t == 6:
                cols = [k for k in ("5", "6", "7", "8") if c.get(k)]
                other = nfkc(c.get("9", ""))
                field = {"5": 1, "6": 2, "7": 3, "8": 4}.get(cols[0]) if len(cols) == 1 else None
                if field == 2:
                    card["excludedFields"] = ["EYE_PRODUCT"]
                elif field == 3:
                    card["excludedFields"] = ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"]
                elif field == 4:
                    card["productTypes"] = ["RINSE_OFF"]
                desc = {1: "all cosmetics", 2: "all cosmetics except eye products",
                        3: "only cosmetics not in contact with mucous membranes",
                        4: "only cosmetics in brief contact with skin (rinse-off)"}.get(field, "see the source")
                parts.append(f"Field of use: column {field} ({desc}).")
                if other:
                    parts.append(f"Other limits: {other}.")
                if field == 1 and not other:
                    card["ruleStatus"] = "ALLOWED"
                if "(3)" in nfkc(c.get("1", "")).replace(" ", ""):
                    parts.append("When used as a UV filter, Table 5 applies (Table 6 note 3).")
                if field is None:
                    review.append(f"T6#{n}: field columns {cols}")
            else:  # t == 7
                ox, nonox, other, warn = (nfkc(c.get(k, "")) for k in ("3", "4", "5", "6"))
                if (n == 75):
                    card["ruleStatus"] = "ALLOWED"
                    parts.append("Other colorants permitted in hair dye products must meet Table 6.")
                else:
                    set_dye(card, ox, nonox)
                    if ox:
                        parts.append(f"Oxidative hair dye products: {ox}.")
                    if nonox:
                        parts.append(f"Non-oxidative hair dye products: {nonox}.")
                    if other:
                        parts.append(f"Other limits: {other}.")
                    if warn:
                        parts.append(f"Label warnings: {warn}.")
                    if "(3)" in nfkc(c.get("1", "")).replace(" ", ""):
                        parts.append("Table 7 note 3: these substances may be combined; the sum of each one's concentration divided by its limit must not exceed 1.")
            if (t, n) in NOTES:
                parts.append(NOTES[(t, n)])
            if (t, n) in SUPERSEDED:
                when, why = SUPERSEDED[(t, n)]
                card["supersededOn"] = when
                parts.append(f"From {when}: {why}")
            card["text"] = " ".join(parts)
            card["sourceQuotes"] = quotes[(t, n)]
            if card["ruleStatus"] == "RESTRICTED" and not card.get("limits") and t != 6:
                unstructured.append(card["citation"])
            cards.append(card)
    # A dual-listed cap comes from both rows (Table 3 note 1, Table 4 note 2): quote the partner row too.
    by_key = {(int(c["citation"].split("Table ")[1].split("/")[0]), int(c["citation"].rsplit("/", 1)[1])): c for c in cards}
    for (t, n), partner in DUAL_PARTNER.items():
        by_key[(t, n)]["sourceQuotes"] = list(dict.fromkeys(by_key[(t, n)]["sourceQuotes"] + quotes[partner]))
    return cards, review, unstructured


def set_dye(card, ox, nonox):
    fields, limits = [], []
    for cat, v in (("HAIR_DYE_OXIDATIVE", ox), ("HAIR_DYE_NON_OXIDATIVE", nonox)):
        if v:
            fields.append(cat)
            pct = PCT_RE.search(v)
            if pct:
                limits.append({"whenCategory": cat, "maxPct": float(pct.group(1))})
    card["fields"] = fields
    if limits:
        card["limits"] = limits


def revisions(by_key, src_dir):
    out = []
    for r in REVISIONS:
        old = by_key[(r["t"], r["n"])]
        source = nfkc(open(os.path.join(src_dir, r["file"]), encoding="utf-8").read())
        for q in [r["quote"], *r.get("limit_quotes", [])]:
            if nfkc(q) not in source:
                raise SystemExit(f"quote {q!r} for T{r['t']}#{r['n']} not in {r['file']}")
        old["supersededOn"] = r["effective"]
        old["text"] += f" Replaced from {r['effective']} by the revision in {r['notice']}."
        card = {k: old[k] for k in ("markets", "kind", "target", "aliases", "citation", "sourceUrl", "lastVerified")}
        card.update({"id": f"{old['id']}-rev-{r['effective'][:4]}", "ruleStatus": "RESTRICTED",
                     "effectiveDate": r["effective"], "sourceQuotes": [r["quote"], *r.get("limit_quotes", [])],
                     "text": f"{r['text']} ({r['notice']}, in force from {r['effective']}; replaces the 2015 entry.) "
                             f"Source file: data/sources/china/{r['file']}."})
        if r.get("limits"):
            card["limits"] = r["limits"]
        if r.get("productTypes"):
            card["productTypes"] = r["productTypes"]
        if r.get("dye"):
            ox, nonox = r["dye"]
            set_dye(card, f"{ox}%" if ox else "", f"{nonox}%" if nonox else "")
        out.append(card)
    for d in NEW_DYES:
        source = nfkc(open(os.path.join(src_dir, d["file"]), encoding="utf-8").read())
        for q in [d["quote"], *d.get("limit_quotes", [])]:
            if nfkc(q) not in source:
                raise SystemExit(f"quote {q!r} for T7#{d['n']} not in {d['file']}")
        card = {"id": f"cn-stsc-7-{d['n']}", "markets": ["CN_NMPA"], "kind": "INGREDIENT",
                "target": d["inci"], "aliases": [d["cn"], d["ci"], d["ci"].replace(" ", "")],
                "ruleStatus": "RESTRICTED", "citation": f"China STSC 2015 Table 7/{d['n']}",
                "effectiveDate": "2026-11-29", "sourceQuotes": [d["quote"], *d.get("limit_quotes", [])], "sourceUrl": SOURCE_URL,
                "lastVerified": TODAY}
        ox, nonox = d["dye"]
        set_dye(card, f"{ox}%" if ox else "", f"{nonox}%" if nonox else "")
        dyes = "; ".join(x for x in [f"oxidative hair dye products {ox}%" if ox else "",
                                     f"non-oxidative hair dye products {nonox}%" if nonox else ""] if x)
        card["text"] = (f"{d['inci']} ({d['ci']}, {d['cn']}) is a permitted hair dye in China (STSC 2015 Table 7 #{d['n']}, "
                        f"added by NMPA 2026 No.113): {dyes}. {d['note']} Source file: data/sources/china/{d['file']}.").replace("  ", " ")
        out.append(card)
    return out


def main(pdf, iecic_path, out_path, review_path):
    known = set()
    for e in json.load(open(iecic_path, encoding="utf-8")):
        known.update(n.lower() for n in [e["target"], *e["aliases"]])
    cards, review, unstructured = build(pdf, known)
    by_key = {(int(c["citation"].split("Table ")[1].split("/")[0]), int(c["citation"].rsplit("/", 1)[1])): c for c in cards}
    src_dir = os.path.dirname(os.path.abspath(pdf))
    cards += revisions(by_key, src_dir)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=1)
    structured_n = sum(1 for c in cards if c.get("limits"))
    not_in_iecic = [c["citation"] + " " + c["target"] for c in cards
                    if not any(n.lower() in known for n in [c["target"], *c["aliases"]])]
    with open(review_path, "w", encoding="utf-8") as f:
        f.write("# China STSC Tables 3–7 parse report\n\n")
        for t in (3, 4, 5, 6, 7):
            f.write(f"- Table {t}: {sum(1 for c in cards if f'Table {t}/' in c['citation'] and '-rev-' not in c['id'])} cards\n")
        f.write(f"- Revision cards (WARN until in force, then replace the 2015 entry): {len(REVISIONS)}; new hair dyes (2026 No.113): {len(NEW_DYES)}\n")
        f.write(f"- Superseded rows: {', '.join(f'T{t}#{n} on {d}' for (t, n), (d, _) in SUPERSEDED.items())}\n")
        f.write(f"- Cards with structured limits: {structured_n}\n")
        f.write(f"- Restricted with no structured limit (WARN with full conditions): {len(unstructured)}\n")
        f.write(f"- Parse notes: {'; '.join(review) or 'none'}\n")
        f.write("- Quotes: every printed line of the row's cells that pdftotext prints the same way (else its longest "
                "leading part); dual-listed caps also quote the partner row; revisions and new dyes quote their notice "
                "attachment, including the cell stating each limit.\n")
        f.write("- Name forms (contract): Table 5 #25 and Table 6 #119 Chinese names break across PDF pages "
                "(128-129, 145-146), so only the part before the page break is matched.\n\n")
        f.write(f"## Names not found in IECIC ({len(not_in_iecic)}): check spelling or add curated aliases\n\n")
        f.writelines(f"- {x}\n" for x in not_in_iecic)
        f.write("\n## Every card\n\n")
        for c in cards:
            f.write(f"- {c['citation']}{' (rev ' + c['effectiveDate'] + ')' if '-rev-' in c['id'] else ''}: {c['target']} | "
                    f"{c.get('limits', '')} {c.get('productTypes', '')} {c.get('fields', '')} {c.get('excludedFields', '')}\n")
    print(f"{len(cards)} cards, {structured_n} structured, {len(unstructured)} unstructured, notes {review}, "
          f"{len(not_in_iecic)} not in IECIC")


if __name__ == "__main__":
    main(*sys.argv[1:5])
