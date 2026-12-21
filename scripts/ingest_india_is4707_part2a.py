#!/usr/bin/env python3
"""Build India (IN_CDSCO) rule cards from IS 4707 (Part 2) : 2025, Annex A.

Source (data/sources/india/bis/, not in git): is4707-part2-2025.pdf (BIS, Fifth Revision,
August 2025). Annex A: "List of substances which must not form part of the composition of
cosmetic products", Sl No 1-1614 (the EU Annex II numbering). Cosmetics Rules 2020 rule
39(2)-(3) adopt IS 4707. Amendment No. 1 (October 2026, is4707-part2-2025-amd1.pdf) changes
only Annex B (Sl No 66-89 substituted, 300-301 corrected, 303-304 deleted): no Annex A change.

Rules (see data/rules/india/is4707-part2a-review.md):
  * Every entry is BANNED (the Annex A title). An entry with an exception or a condition
    ("with the exception of", "except", "unless", "when used as a fragrance ingredient",
    "when used as a substance in hair dye products", "if it contains > x % ...") keeps the
    whole entry as its condition, so a match gives WARN (BANNED_WITH_EXCEPTION).
  * Footnote 2) (products of human origin, case by case by the Central Licensing Authority)
    makes entry 410 conditional. Footnote 6) (perborates in powder hair dyes until the last
    day of August 2025) has expired: entry 1403 stays a plain ban, the footnote is in the text.
  * Names are the entry's own text: the whole name, ";"-separated synonyms, "[n]" sub-entries,
    a trailing "(synonym)", the base of "X and its salts/esters/..." entries, the two halves
    of "X and Y", and examples after "for example"/"e.g.". INN asterisks "(*)" and "(ISO)"
    markers are dropped. No other names are added.
  * Name patterns (anchored regexes) for "X and its compounds" elements and for plant
    entries that cover a whole species or genus, or one part of a plant, as for Taiwan.
  * Rows are rebuilt from word positions (pdftotext -bbox): the Sl No column drifts a few
    points against the text, so each number is matched to its first text line by a
    monotone assignment that keeps the drift smooth.
  * The BIS download stamp on every page is dropped before parsing.

Run: python3 -I scripts/ingest_india_is4707_part2a.py
"""
import html
import json
import pathlib
import re
import subprocess
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
PDF = ROOT / "data/sources/india/bis/is4707-part2-2025.pdf"
AMD = ROOT / "data/sources/india/bis/is4707-part2-2025-amd1.pdf"
OUT = ROOT / "data/rules/india"
CITE = "India IS 4707 Part 2 Annex A"
URL = "https://standardsbis.bsbedge.com/BIS_SearchStandard.aspx?Standard_Number=IS+4707&id=0"
EFFECTIVE = "2025-08-01"  # the standard prints "August 2025" only
VERIFIED = "2026-12-18"
LAST_SL = 1614

PAGE_RE = re.compile(r"<page [^>]*>(.*?)</page>", re.S)
WORD_RE = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
CTRL = re.compile(r"[\x00-\x1f]")
# The per-page download stamp ("Free Standard provided by BIS via ..." + recipient details).
STAMP = re.compile(r"Free \w+ provided by BIS via \S+ \S+ Private Limited.*?\d{1,3}(?:\.\d{1,3}){3}\.?", re.S)
CAS_RE = re.compile(r"\b\d{2,7}-\d{2}-\d\b")

# Footnote markers printed after a name ("and its salts3)") and the footnotes they point to.
FOOTNOTE_MARK = {361: "3", 408: "4", 410: "2", 1352: "5", 1403: "6"}
CONDITIONAL_FOOTNOTE = {410: "2"}  # "may be permitted in case to case basis"
TEXT_FOOTNOTE = {1352: "5", 1403: "6"}

CONDITION_START = re.compile(
    r"(?:,\s*|\s+|^)(?=(?:when used as|with the exception|except\b|unless\b|if (?:it|they) contains?\b|"
    r"if the maximum|for traces level|provided\b))",
    re.I,
)
MARKERS = re.compile(r"\s*\((?:\*|INNM?|ISO|INCI)\)|\s*-\s*ISO\b|\s+\(\s*\*\s*\)", re.I)
GROUP_SUFFIX = re.compile(
    r"(?:,\s*|\s+)(?:and\s+)?(?:all\s+)?(?:its|their)\s+(?:normal\s+)?(?:salts?|esters?|ethers?|derivatives?|compounds|isomers|"
    r"preparations|galenical preparations|alkaloids|sulphate|complexes|halogenated)\b.*$"
    r"|,\s*(?:its\s+)?(?:alkaloids|salts|derivatives)\b.*$"
    r"|\s+and\s+salts\s+of\s+the\s+acid$",
    re.I,
)
EXAMPLE = re.compile(r",?\s*\(?\b(?:for example|e\.g\.)\s*,?\s*", re.I)
PART_WORDS = re.compile(
    r"^(leaves|roots?|seeds?|fruit|oil|essential oil|powder|bark|water|.*galenical.*|.*preparations.*|principal alkaloid.*|"
    r"‘?cherry laurel water’?|royle|.*\bspecies\b.*|stabilized|.*percent.*|\d[\d\s:.,]*|petroleum|coal|polymeric|"
    r"sodium salt|branched\b.*|.*\balkylated\b.*)$",
    re.I,
)
GENERIC = re.compile(r"^(salts?|esters?|derivatives?|compounds?|preparations?|isomers?|and|or|a mixture of:?|crude|refined)$"
                     r"|^.*\bsalts$|-$|bis$|^derivatives\b|^INNM?$", re.I)
# Plant authorities printed after a binomial ("Atropa belladonna L.").
AUTHOR = re.compile(r"\s+(?:L|Tul|Brot|Holmes|Juss|Steinh|Lind|Kunth|clarke)\.?(?=[\s,]|$)")

# Whole element and its compounds (any name starting with the element).
ELEMENT = {
    40: [r"^antimony(?=\s|$)"], 43: [r"^arsenic(?=\s|$)"], 46: [r"^barium(?=\s|$)"],
    54: [r"^beryllium(?=\s|$)"], 68: [r"^cadmium(?=\s|$)"],
    219: [r"^mercury(?=\s|$)", r"^(phenyl)?mercuric(?=\s|$)"], 287: [r"^lead(?=\s|$)"],
    295: [r"^selenium(?=\s|$)"], 310: [r"^tellurium(?=\s|$)"], 315: [r"^thallium(?=\s|$)"],
    387: [r"^zirconium(?=\s|$)"],
    # Cells, tissues or products of human origin; synthetic "human" peptides are not of human origin.
    410: [r"^human\b(?!.*peptide)"],
}
# A whole species: every part and preparation.
SPECIES = {
    11: "aconitum napellus", 13: "adonis vernalis", 15: "rauwolfia serpentina", 35: "ammi majus",
    41: "apocynum cannabinum", 44: "atropa belladonna", 97: "claviceps purpurea", 98: "conium maculatum",
    103: "colchicum autumnale", 209: "hyoscyamus niger", 213: "(cephaelis )?ipecacuanha",
    216: "lobelia inflata", 292: "juniperus sabina", 296: "solanum nigrum", 299: "datura stramonium",
    309: "pilocarpus jaborandi", 328: "urginea scilla", 330: "schoenocaulon officinale", 343: "pyrethrum album",
}
# A whole genus ("species", "spp.").
GENUS = {301: "strophan?thus", 303: "strychnos", 331: "veratrum", 362: "aristolochia", 371: "phytolacca"}
# One part or preparation only: the name must also carry that part.
PART = {
    76: ("chenopodium ambrosioides", ["oil"]), 105: ("anamirta cocculus", ["fruit"]),
    106: ("croton tiglium", ["oil"]), 289: ("prunus laurocerasus", ["water"]),
    316: ("thevetia neriifolia", ["extract"]), 356: ("laurus nobilis", ["seed", "oil"]),
    416: ("inula helenium", ["oil"]), 429: ("ficus carica", ["leaf", "absolute"]),
    443: ("lippia citriodora", ["oil"]), 1110: ("saussurea lappa", ["root", "oil"]),
}


def nfkc(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s)).strip()


def flat(s: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", s))


def pdf_text(pdf) -> str:
    """Plain text with the download stamp removed (for the quote check)."""
    t = subprocess.run(["pdftotext", "-raw", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    return STAMP.sub("", t)


def page_lines(page: str):
    words = []
    for m in WORD_RE.finditer(page):
        x0, y0, x1, y1 = map(float, m.groups()[:4])
        t = CTRL.sub("", html.unescape(m.group(5)))
        if t:
            words.append((x0, y0, x1, y1, t))
    words.sort(key=lambda w: (w[1] + w[3]) / 2)
    lines = []
    for w in words:
        yc = (w[1] + w[3]) / 2
        if lines and abs(lines[-1]["yc"] - yc) < 3:
            lines[-1]["w"].append(w)
        else:
            lines.append({"yc": yc, "w": [w]})
    for line in lines:
        line["w"].sort(key=lambda w: w[0])
        line["text"] = " ".join(w[4] for w in line["w"])
        line["y0"] = min(w[1] for w in line["w"])
    # Drop the download stamp (two lines at the top of every page).
    return [l for l in lines if "provided by BIS via" not in l["text"] and "@" not in l["text"]]


def cont_penalty(text: str) -> int:
    """A line that can only continue an entry (CAS tail, connective) should not start one."""
    if text.startswith("(CAS") or re.match(r"^[\d\s,/-]+(\[\d\])?\)?\.?$", text) or re.match(r"^\d+-\d\)", text):
        return 50
    if re.match(r"^(preparations|and|or|its|their|of|with|when|if|in|used|as|containing)\b", text):
        return 20
    return 0


def assign(anchors, lines):
    """Pick each Sl No's first text line, in order, keeping the number-to-text offset smooth."""
    n, m = len(anchors), len(lines)
    inf = float("inf")
    dy = lambda i, j: lines[j]["y0"] - anchors[i]["y0"]
    dp = [[inf] * m for _ in range(n)]
    back = [[-1] * m for _ in range(n)]
    for j in range(m):
        dp[0][j] = abs(dy(0, j)) + cont_penalty(lines[j]["text"])
    for i in range(1, n):
        for j in range(i, m):
            pen = cont_penalty(lines[j]["text"])
            for k in range(i - 1, j):
                if dp[i - 1][k] < inf:
                    c = dp[i - 1][k] + abs(dy(i, j) - dy(i - 1, k)) + pen
                    if c < dp[i][j]:
                        dp[i][j], back[i][j] = c, k
    j = min(range(m), key=lambda j: dp[n - 1][j])
    starts = [0] * n
    for i in range(n - 1, -1, -1):
        starts[i] = j
        j = back[i][j]
    return starts


def read_annex_a():
    """{sl: [lines]} and the footnotes {n: text} of Annex A."""
    out = subprocess.run(["pdftotext", "-bbox", "-f", "1", "-l", "70", str(PDF), "-"],
                         capture_output=True, text=True, check=True).stdout
    entries, notes = {}, {}
    started, expected, last, in_notes = False, 1, None, False
    for page in PAGE_RE.findall(out):
        lines = page_lines(page)
        if not started:
            if not any(l["text"] == "ANNEX A" for l in lines):
                continue
            started = True
        if any(l["text"] == "ANNEX B" for l in lines):
            break
        body, anchors = [], []
        for l in lines:
            t = l["text"]
            if re.fullmatch(r"IS 4707 \(Part 2\) : 2025", t) or (l["y0"] > 770 and re.fullmatch(r"\d+", t)):
                continue
            if re.match(r"(ANNEX A|\(Clause Foreword|LIST OF SUBSTANCES|COSMETIC PRODUCTS|\[Names followed)", t):
                continue
            if expected > LAST_SL and (in_notes or re.match(r"^1\)\s*(Traces|$)", t)):
                in_notes = True
                m = re.match(r"^(\d)\)\s*(.*)$", t)
                if m:
                    cur = m.group(1)
                    notes[cur] = m.group(2)
                else:
                    notes[cur] = (notes[cur] + " " + t).strip()
                continue
            first = l["w"][0]
            if re.fullmatch(r"\d+", first[4]) and int(first[4]) == expected and first[0] < 100:
                anchors.append({"sl": expected, "y0": first[1]})
                expected += 1
                rest = l["w"][1:]
                if rest:
                    body.append({"y0": min(w[1] for w in rest), "text": " ".join(w[4] for w in rest)})
                continue
            body.append({"y0": l["y0"], "text": t})
        if not anchors:
            if last is not None:
                entries[last] += [b["text"] for b in body]
            continue
        starts = assign(anchors, body)
        if starts[0] > 0 and last is not None:
            entries[last] += [b["text"] for b in body[: starts[0]]]
        for i, a in enumerate(anchors):
            end = starts[i + 1] if i + 1 < len(anchors) else len(body)
            entries[a["sl"]] = [b["text"] for b in body[starts[i]:end]]
            last = a["sl"]
    assert sorted(entries) == list(range(1, LAST_SL + 1)), "expected Sl No 1-%d" % LAST_SL
    return entries, notes


def join_lines(lines):
    """Join wrapped lines; a break after '-' inside a CAS number or word closes up."""
    text = ""
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if text.endswith("-") and re.match(r"^[\da-z]", line):
            text += line
        else:
            text = f"{text} {line}" if text else line
    return nfkc(text)


def strip_cas(text: str):
    """Entry text without its CAS parentheses, and the CAS numbers."""
    cas = []

    def take(m):
        cas.extend(CAS_RE.findall(re.sub(r"-\s+", "-", m.group(0))))
        return " "

    t = re.sub(r";?\s*\(?\s*CAS\s+No\.?[^()]*?(?:\([^()]*\)[^()]*?)*\)\.?", take, text, flags=re.I)
    t = re.sub(r"\((?:\s*\d{2,7}-\s?\d{2}-\s?\d\s*[/,]?)+\)", take, t)
    return nfkc(t).replace(" ,", ",").rstrip(" ;,"), sorted(set(cas), key=cas.index)


def split_condition(name: str):
    m = CONDITION_START.search(name)
    if not m or m.start() < 3:
        return name, ""
    return name[: m.start()].strip(" ,;("), name[m.start():].strip(" ,;")


def balanced(s: str) -> bool:
    return s.count("(") == s.count(")") and s.count("[") == s.count("]")


def names_of(base: str):
    """Names printed in the entry (see module docstring)."""
    base = MARKERS.sub("", base)
    base = re.sub(r"\s*\((?:\*)\)", "", base)
    out = set()
    parts = [p for p in re.split(r"\s*\[\d+\]\s*,?\s*|\s*;?\s*(?:and\s+)?\b[a-z]\)\s+", base) if p.strip()]
    for part in parts:
        for seg in re.split(r"\s*;\s*", part):
            seg = seg.strip(" ,.[]")
            if not seg:
                continue
            m = EXAMPLE.search(seg)
            examples = []
            if m:
                examples = [x.strip(" ()") for x in re.split(r",\s+|\s+and\s+", seg[m.end():].rstrip(")"))]
                seg = seg[: m.start()].strip(" ,(")
                out.update(examples)
            out.add(seg)
            bare = GROUP_SUFFIX.sub("", seg).strip(" ,")
            out.add(bare)
            for cand in {seg, bare}:
                pm = re.match(r"^(.*\S)\s+\(([^()]*(?:\([^()]*\)[^()]*)*)\)$", cand)
                if pm:
                    outer, inner = pm.group(1).strip(), pm.group(2).strip()
                    out.add(GROUP_SUFFIX.sub("", outer).strip(" ,"))
                    if not PART_WORDS.match(inner) and not AUTHOR.search(inner):
                        out.update(x.strip() for x in re.split(r"\s*[;,]\s+", inner) if not PART_WORDS.match(x.strip()))
                pieces = re.split(r"\s+and\s+(?!its\b|their\b|the\b|related\b)", cand)
                if len(pieces) == 2 and all(len(p) > 3 and "," not in p and balanced(p) and not p.endswith("-") for p in pieces):
                    out.update(GROUP_SUFFIX.sub("", p).strip(" ,") for p in pieces)
    out |= {AUTHOR.sub("", n) for n in out}
    clean = set()
    for n in out:
        n = nfkc(n).strip(" ,;.:")
        if re.fullmatch(r"\([^()]+\)", n):
            n = n[1:-1]
        if (len(n) >= 3 and balanced(n) and not GENERIC.search(n) and not re.fullmatch(r"[\d\W]+", n)
                and not PART_WORDS.match(n) and not AUTHOR.search(n)):
            clean.add(n)
    return clean


def patterns(sl: int):
    if sl in ELEMENT:
        return ELEMENT[sl]
    if sl in SPECIES:
        return [rf"^{SPECIES[sl]}\b"]
    if sl in GENUS:
        return [rf"^{GENUS[sl]}\b"]
    if sl in PART:
        sp, words = PART[sl]
        return [rf"^{sp}\b" + "".join(rf"(?=.*\b{w})" for w in words)]
    return []


def quote_of(lines, source: str):
    """The entry's first printed line (cut to 160 characters), as found in the PDF text."""
    q = nfkc(lines[0])
    for mark in FOOTNOTE_MARK.values():
        q = re.sub(rf"(?<=\S)\s?{mark}\)$", "", q)
    q = q[:160].rsplit(" ", 1)[0] if len(q) > 160 else q
    while q and flat(q) not in source:
        q = q.rsplit(" ", 1)[0] if " " in q else ""
    return q


def build():
    entries, notes = read_annex_a()
    source = flat(pdf_text(PDF))
    amd = pdf_text(AMD)
    assert "Annex A" not in amd and "ANNEX A" not in amd, "Amendment No. 1 now touches Annex A: apply it"
    cards = []
    review = {"conditional": [], "patterns": [], "no_cas": [], "footnotes": notes, "classes": []}
    for sl in range(1, LAST_SL + 1):
        raw = join_lines(entries[sl])
        if sl in FOOTNOTE_MARK:
            raw = re.sub(rf"(?<=\S)\s?{FOOTNOTE_MARK[sl]}\)(?=\s*(\(CAS|\[|$))", "", raw, count=1)
        name, cas = strip_cas(raw)
        name = name.rstrip(".")
        base, cond = split_condition(name)
        if sl in CONDITIONAL_FOOTNOTE:
            cond = notes[CONDITIONAL_FOOTNOTE[sl]]
        target = nfkc(MARKERS.sub("", base)).strip(" ,;.")
        # A reaction mass or mixture is banned as such; its components are not named alone.
        names = set() if re.match(r"(reaction mass|a mixture)\b", base, re.I) else names_of(base)
        if sl in PART:  # only one part is banned: a name without that part is the whole plant
            names = {n for n in names if all(re.search(rf"\b{w}", n, re.I) for w in PART[sl][1])}
        aliases = sorted({a for a in names if a.lower() != target.lower()}, key=lambda x: (x.lower(), x))
        cas_txt = f" (CAS {', '.join(cas)})" if cas else ""
        cite = f"{CITE}/{sl}"
        quotes = [quote_of(entries[sl], source)]
        if sl in CONDITIONAL_FOOTNOTE or sl in TEXT_FOOTNOTE:
            n = (CONDITIONAL_FOOTNOTE | TEXT_FOOTNOTE)[sl]
            q = notes[n][:150].rsplit(" ", 1)[0]
            assert flat(q) in source, q
            quotes.append(q)
        card = {
            "id": f"in-is4707-p2a-{sl}",
            "markets": ["IN_CDSCO"],
            "kind": "INGREDIENT",
            "target": target,
            "aliases": aliases,
            "ruleStatus": "BANNED",
            "citation": cite,
        }
        if cond:
            card["condition"] = name if sl not in CONDITIONAL_FOOTNOTE else f"{name}. Footnote {CONDITIONAL_FOOTNOTE[sl]}): {cond}"
            card["text"] = (f"{target}{cas_txt} must not form part of the composition of cosmetic products in India, "
                            f"except as the entry states: \"{card['condition']}\" ({cite}).")
            review["conditional"].append((sl, card["condition"]))
        else:
            extra = ""
            if sl in TEXT_FOOTNOTE:
                extra = f" Footnote {TEXT_FOOTNOTE[sl]}): {notes[TEXT_FOOTNOTE[sl]]}"
                if sl == 1403:
                    extra += " That allowance ended on 31 August 2025, so the ban applies in full."
            card["text"] = (f"{target}{cas_txt} must not form part of the composition of cosmetic products in India "
                            f"({cite}).{extra}")
        pats = patterns(sl)
        if pats:
            card["namePatterns"] = pats
            review["patterns"].append((sl, target, pats))
        if not cas:
            review["no_cas"].append((sl, target))
        card.update({"sourceUrl": URL, "effectiveDate": EFFECTIVE, "lastVerified": VERIFIED, "sourceQuotes": quotes})
        assert quotes[0], f"no quote found for {sl}"
        cards.append(card)
    return cards, review


def write_review(cards, review):
    cond = review["conditional"]
    lines = [
        "# India IS 4707 Part 2 Annex A (prohibited): review notes",
        "",
        "Source: IS 4707 (Part 2) : 2025 (Fifth Revision, BIS, August 2025), Annex A \"List of substances which",
        "must not form part of the composition of cosmetic products\". Built by",
        "`scripts/ingest_india_is4707_part2a.py`.",
        "",
        "## Counts",
        "",
        f"- Entries in the source: Sl No 1-{LAST_SL} ({LAST_SL} entries, none deleted or blank).",
        f"- Cards: {len(cards)} (one per entry; no entry split, none skipped).",
        f"- Plain bans (FAIL): {len(cards) - len(cond)}.",
        f"- Conditional bans (WARN, banned with exception): {len(cond)}.",
        f"- Cards with name patterns: {len(review['patterns'])}.",
        f"- Entries without a CAS number: {len(review['no_cas'])}.",
        "- effectiveDate 2025-08-01: the standard prints the month only (\"August 2025\").",
        "",
        "## Amendment No. 1 (October 2026)",
        "",
        "Checked: it substitutes Annex B Sl No 66-89, corrects two cross-references in Annex B Sl No 300-301",
        "and deletes Annex B Sl No 303-304. It changes nothing in Annex A, so no Annex A card carries",
        "\"(Amd. 1)\". The script stops if a later copy of the amendment mentions Annex A.",
        "",
        "## Footnotes",
        "",
        "- 1) Traces: unavoidable traces are permitted if the product is safe. Applies to every entry; not",
        "  checked (the checker sees ingredients, not impurities).",
        "- 2) Products of human origin may be permitted case by case by the Central Licensing Authority:",
        "  entry 410 is a conditional ban (WARN). Decision item in-is4707-p2a-q-human-origin.",
        "- 3), 4) Cross-references (entries 361 and 408); markers removed from the names.",
        "- 5) Definition of plastic (entry 1352); kept in the card text.",
        "- 6) Perborates up to 3% (as boric acid) in powder hair dyes until the last day of August 2025",
        "  (entry 1403): expired, so 1403 stays a plain ban with the footnote in its text. Decision item",
        "  in-is4707-p2a-q-perborate.",
        "",
        "## Class entries (no single substance name)",
        "",
        "These match only their own wording or a named example (\"for example, Amphetamine\"); the checker",
        "cannot tell that an unnamed ingredient belongs to the class: 37 (androgenic substances),",
        "39 (antibiotics), 109 (synthetic curarizants), 192 (progestogens), 218 (barbiturates), 258",
        "(oestrogens), 291 (radioactive substances), 298 (glucocorticoids), 304 (narcotics in the 1961",
        "convention), 321 (vaccines, toxins, sera), 386 (steroidal anti-androgens), 1352 (plastic",
        "microbeads), 1542-1545 (petroleum, coal, tar and gas derivatives above a benzene, benzo[a]pyrene",
        "or butadiene level).",
        "",
        "## Conditional families",
        "",
        f"- \"when used as a substance in hair dye products\": {sum('hair dye' in c for _, c in cond)} entries.",
        f"- \"when used as (a) fragrance ingredient\": {sum('fragrance ingredient' in c for _, c in cond)} entries.",
        "- \"if it/they contain(s) > x percent\" (butadiene, benzo[a]pyrene, benzene, DMSO extract) and",
        "  \"except if the full refining history is known\": the petroleum and coal-tar entries.",
        "- Exceptions that point to Annex B, Part 1, Part 3 or \"elsewhere\": 46, 189, 219, 246, 295, 319, 354,",
        "  355, 357, 387, 390, 669, 672, 1106, 1214, 1312, 1343; footnote 2) for 410.",
        "",
        "## Oddities in the source (kept as printed)",
        "",
        "- 1421 reads \"Di(acetate) (CAS No. 71-48-7)\" (the CAS is cobalt di(acetate)); the card keeps the",
        "  printed name, so only \"Di(acetate)\" matches.",
        "- 1312 says \"entry No. 16 in Annex B\" for hydroquinone, but this edition's Annex B lists it at",
        "  Sl No 13. 295, 387 and 390 cite Annex B \"No. 51/52/53\" (not checked against Annex B). The cards",
        "  quote them as printed; they only matter as the reason the ban WARNs.",
        "- 98 lacks a closing bracket (\"(fruit, powder, galenical preparations\").",
        "",
        f"## Name patterns: {len(review['patterns'])}",
        "",
        *[f"- {sl} {name}: `{'`, `'.join(p)}`" for sl, name, p in review["patterns"]],
        "",
        f"## Conditional bans (WARN): {len(cond)}",
        "",
        *[f"- {sl}: {c}" for sl, c in cond],
        "",
    ]
    (OUT / "is4707-part2a-review.md").write_text("\n".join(lines))


def main():
    cards, review = build()
    (OUT / "is4707-part2-annex-a-prohibited.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    write_review(cards, review)
    print(f"{len(cards)} cards; conditional {len(review['conditional'])}; patterns {len(review['patterns'])}; "
          f"no CAS {len(review['no_cas'])}; footnotes {sorted(review['footnotes'])}")


if __name__ == "__main__":
    main()
