#!/usr/bin/env python3
"""Build India (IN_CDSCO) colourant rule cards from BIS IS 4707 (Part 1) : 2020 and its Amendment No. 1.

Sources (data/sources/india/bis/, local only, not in git): is4707-part1-2020.pdf (July 2020, Table 1
"GRAS list of colorants", Sl No. 1-154) and is4707-part1-2020-amd1.pdf (Amendment No. 1, February 2023:
inserts Sl No. 155-179 after 154; 177 is not printed). Cosmetics Rules 2020 rule 39(3) adopts Part 1.

Text comes from `pdftotext -raw`. Every page carries a download watermark: its lines are dropped (and
its address prefix stripped where it runs into a table line) before anything is parsed; nothing of it
is written out.

Rules (see data/rules/india/is4707-part1-review.md):
  * One card per Sl No. Target "CI nnnnn" (Sl 146-154 have no CI number: their printed name).
    Aliases: the printed chemical name, common-ingredient-glossary names and CAS numbers.
  * Column 7 (product type, body parts), as Taiwan/ASEAN colorant categories (approved there):
    "Rinse-off products" -> productTypes RINSE_OFF; "Not to be used in products applied on mucous
    membranes" -> not in lip, eye or oral products; "Not to be used in eye products" -> not in eye products.
  * Column 8 (maximum concentration in ready for use preparation) -> a % limit (5 ppm = 0.0005%).
  * Column 9 ("Other") -> kept as text, "Other limitations: ..." (WARN).
  * Status: RESTRICTED when column 8 or 9 is filled, else ALLOWED (column 7 still FAILs a wrong field).
  * Note 1 (lakes or salts are equally allowed): "CI nnnnn:n" matches the entry.

Run: python3 -I scripts/ingest_india_is4707_part1.py
"""
import json
import pathlib
import re
import subprocess
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data/sources/india/bis"
OUT = ROOT / "data/rules/india"
PDF = SRC / "is4707-part1-2020.pdf"
AMD = SRC / "is4707-part1-2020-amd1.pdf"
VERIFIED = "2026-12-18"
EFFECTIVE = "2020-07-01"  # printed "July 2020" (no day)
EFFECTIVE_AMD = "2023-02-01"  # printed "FEBRUARY 2023" (no day)
URL = "https://standardsbis.bsbedge.com/BIS_SearchStandard.aspx?Standard_Number=IS+4707&id=0"
CITE = "India IS 4707 Part 1"
MUCOSA = ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"]
FIELDS = {
    "Rinse-off products": ("rinse-off products only", {"productTypes": ["RINSE_OFF"]}),
    "Not to be used in products applied on mucous membranes":
        ("not in products applied on mucous membranes (lip, eye or oral products)", {"excludedFields": MUCOSA}),
    "Not to be used in eye products": ("not in eye products", {"excludedFields": ["EYE_PRODUCT"]}),
}
# Column 8, exactly as printed: (text, maxPct, only in this category).
LIMITS = {
    9: ("3 percent", 3.0, None),
    25: ("3 percent", 3.0, None),
    67: ("5 ppm", 0.0005, None),
    74: ("6 percent", 6.0, None),
    77: ("1 percent, when used in lip products", 1.0, "LIP_PRODUCT"),
}
# Sl 146-154 print a name in column 3 instead of a CI number: (target, aliases, printed text before CAS).
NAMED = {
    146: ("Riboflavin", ["Lactoflavin"], "Riboflavin Lactoflavin"),
    147: ("Caramel", [], "Caramel Caramel"),
    148: ("Paprika extract", ["Capsanthin", "capsorubin"], "Paprika extract, Capsanthin, capsorubin Capsanthin, capsorubin"),
    149: ("Beetroot red", [], "Beetroot red Beetroot Red"),
    150: ("Anthocyanins", ["Cyanidin", "Peonidin", "Malvidin", "Delphinidin", "Petunidin", "Pelargonidin"],
          "Anthocyanins (Cyanidin, Peonidin Malvidin Delphinidin Petunidin Pelargonidin) Anthocyanins"),
    151: ("Aluminium, zinc, magnesium and calcium stearates",
          ["Aluminum stearate", "Zinc stearate", "Magnesium stearate", "Calcium stearate"],
          "Aluminium, zinc, magnesium and calcium stearates Aluminum stearate Zinc stearate Magnesium stearate Calcium stearate"),
    152: ("Bromothymol blue", ["Phenol, 4,4’-(3H-2,1-benzoxathiol-3-ylidene)bis[2-bromo-3-methyl-6-(1-methylethyl)-, S,S-dioxide"],
          "Phenol, 4,4’-(3H-2,1-benzoxathiol-3-ylidene) bis[2-bromo-3-methyl-6-(1-methylethyl)-, S,S-dioxide Bromothymol blue"),
    153: ("Bromocresol green", ["Phenol, 4,4’-(3H-2,1-benzoxathiol-3-ylidene)bis[2,6-dibromo-3-methyl-,S,S-dioxide"],
          "Phenol, 4,4’-(3H-2,1-benzoxathiol-3-ylidene) bis[2,6-dibromo-3-methyl-,S,S-dioxide Bromocresol green"),
    154: ("Acid red 195", ["Sodium 4-[(4,5-dihydro-3-methyl-5-oxo-1-phenyl-1H-pyrazol-4-yl)azo]-3-hydroxynaphthalene-1-sulphonate"],
          "Sodium 4-[(4,5-dihydro-3-methyl-5-oxo-1-phenyl-1H-pyrazol-4-yl)azo]-3-hydroxynaphthalene-1-sulphonate Acid red 195"),
}
# Chemical names that pdftotext breaks (subscripts) or that hold a second name: the alias names used.
ALIAS_NAMES = {
    116: ["Trisodium (2S-trans)-[18-carboxy-20-(carboxymethyl)-13-ethyl-2,3-dihydro-3,7,12,17-tetramethyl-8-vinyl-"
          "21H,23H-porphine-2-propionato(5-)-N21,N22,N23,N24]cuprate(3-)", "Chlorophylls"],
    119: ["Natural hydrated aluminium silicate"],
    128: ["Charcoal, bone"],
}
# Notes under Table 1, pointed to by "(1)" / "(2)" after the names in Sl 144 and 145.
TABLE_NOTES = {
    144: "For use as a UV-Filter, see Sl. No. 25, Annex D of IS 4707 (Part 2).",
    145: "For use as a UV-filter, see Sl. No. 27, Annex D of IS 4707 (Part 2).",
}
AMD_SL = list(range(155, 177)) + [178, 179]  # the amendment prints no Sl No. 177
LAKES = re.compile(r",?\s*and\s+its\s+insoluble\s+barium,\s*strontium\s+and\s+zirconium\s+lakes,\s*salts\s+and\s+pigments")
COLOUR = re.compile(r"\b(Green|Yellow|Orange|Red|Brown|Blue|Violet|Black|White)\b")
CI = re.compile(r"(?<![\d\-/,.])(\d{5}(?::\d)?)(?![\d\-])")
CAS = re.compile(r"(?<![\d-])\d{2,7}-\d{2}-\d(?![\d-])")

# Watermark: the line naming the distributor, and the address line that follows it (which pdftotext
# can run into the next table line).
WM_ADDR = re.compile(r"^.*?\([^()\s]*@[^()\s]*\)\s*")
IP = re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}\.?")


def raw_text(pdf: pathlib.Path) -> str:
    text = subprocess.run(["pdftotext", "-raw", str(pdf), "-"], capture_output=True, text=True, check=True).stdout
    lines = []
    for line in text.split("\n"):
        if "BSB Edge" in line:
            continue
        lines.append(IP.sub("", WM_ADDR.sub("", line)))
    out = "\n".join(lines)
    assert "@" not in out and not IP.search(out), "watermark left in the text"
    return out


def flat(t: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", t))


def unspace(line: str) -> str:
    """'2 , 4 - D i h y d r o' -> '2,4-Dihydro': pdftotext letter-spaces some justified cells."""
    return re.sub(r"(?<!\S)\S(?: \S){3,}(?!\S)", lambda m: m.group(0).replace(" ", ""), line)


NOISE = [
    re.compile(r"^1 2 3 4( 4)+ 1 2 3 4( 4)+$"),
    re.compile(r"^Table 1 \( (Continued|Concluded) \)$"),
    re.compile(r"^IS 4707 \(Part 1\) : 2020$"),
    re.compile(r"^Amendment No\. 1 to IS 4707 \(PART 1\) : 2020$"),
    re.compile(r"^\(PCD 19\)"),
    re.compile(r"^Publication Unit, BIS"),
]


def table_lines(text: str, start: str, end: str | None) -> list[str]:
    body = text.split(start, 1)[1]
    if end:
        body = body.split(end, 1)[0]
    lines, in_header = [], False
    for line in (ln.strip() for ln in body.split("\n")):
        if not line:
            continue
        if line == "Sl" or line.startswith("Sl No. Chemical Name"):
            in_header = True
        if in_header:
            in_header = not line.startswith("(1) (2) (3)")
            continue
        if any(p.search(line) for p in NOISE):
            continue
        # A lone number is a page number, unless it ends a CAS number split over two lines ("4680-78-" / "8").
        if re.fullmatch(r"\d{1,2}", line) and not (lines and lines[-1].endswith("-")):
            continue
        lines.append(unspace(line))
    return lines


def join(lines: list[str]) -> str:
    out = ""
    for ln in lines:
        # A broken name joins without a space, but not onto a CI number ("…2-phenyl-" / "12740 …").
        glue = out.endswith(("-", "(", "[")) and not re.match(r"\d{5}(:\d)?(\s|$)", ln)
        out += ("" if not out or glue else " ") + ln
    return out


def entries(lines: list[str], numbers: list[int]) -> dict[int, str]:
    found: dict[int, list[str]] = {}
    want = iter(numbers)
    nxt = next(want)
    cur = None
    for ln in lines:
        m = re.match(r"^(\d{1,3}) (.*)$", ln)
        if nxt is not None and m and int(m.group(1)) == nxt:
            cur = nxt
            found[cur] = [m.group(2)]
            nxt = next(want, None)
        elif cur is not None:
            found[cur].append(ln)
    assert list(found) == numbers, f"entries found: {list(found)[:5]}…; missing {sorted(set(numbers) - set(found))}"
    return {n: join(v) for n, v in found.items()}


def card_for(n: int, s: str, amended: bool) -> tuple[dict, dict]:
    info = {}
    if n in NAMED:
        target, names, prefix = NAMED[n]
        assert s.startswith(prefix), (n, s[:120])
        ident, rest, number = prefix, s[len(prefix):].strip(), None
        aliases = list(names)
    else:
        m = CI.search(s)
        assert m, (n, s)
        number = m.group(1)
        chem = re.sub(r"\s*\(\d\)$", "", s[:m.start()].strip())  # "Titanium dioxide (1)": footnote mark
        ident = s[:m.end()]
        rest = s[m.end():].strip()
        target = f"CI {number}"
        info["lakes_phrase"] = bool(LAKES.search(chem))
        name = LAKES.sub("", chem).strip().rstrip(".").strip()
        aliases = ALIAS_NAMES.get(n, [name])
    cm = COLOUR.search(rest)
    before, cond = (rest[:cm.start()], rest[cm.end():].strip()) if cm else (rest, "")
    cas = CAS.findall(before)
    field = next((f for f in FIELDS if cond.startswith(f)), None)
    other = cond[len(field):].strip() if field else cond
    limit = LIMITS.get(n)
    if limit:
        assert other.startswith(limit[0]), (n, other)
        other = other[len(limit[0]):].strip()
    info.update(field=field, limit=limit, other=other, colour=cm.group(1) if cm else None)

    seen, alias_list = {target.lower()}, []
    for a in aliases + cas:
        if a and a.lower() not in seen:
            seen.add(a.lower())
            alias_list.append(a)
    citation = f"{CITE}/{n}" + (" (Amd. 1)" if amended else "")
    card = {
        "id": f"in-is4707-p1-{n}", "markets": ["IN_CDSCO"], "kind": "INGREDIENT", "target": target,
        "aliases": alias_list, "ruleStatus": "ALLOWED", "citation": citation, "sourceUrl": URL,
        "effectiveDate": EFFECTIVE_AMD if amended else EFFECTIVE, "lastVerified": VERIFIED,
        "sourceQuotes": [ident] + ([cond] if cond else []),
    }
    notes = []
    if field:
        en, scope = FIELDS[field]
        card.update(scope)
        notes.append(f"product type, body parts: {field} ({en})")
    else:
        notes.append("allowed in all cosmetic products")
    if limit:
        lim = {"maxPct": limit[1]}
        if limit[2]:
            lim["whenCategory"] = limit[2]
        card["limits"] = [lim]
        notes.append(f"maximum concentration in ready for use preparation: {limit[0]}"
                     + (" (0.0005%)" if limit[0] == "5 ppm" else ""))
    if other:
        notes.append(f"Other limitations: {other.rstrip('.')}")
    if n in TABLE_NOTES:
        card["sourceQuotes"].append(TABLE_NOTES[n])
        notes.append(f"note {n - 143} to Table 1: {TABLE_NOTES[n].rstrip('.')}")
    if limit or other:
        card["ruleStatus"] = "RESTRICTED"
    if number:
        salts = "" if ":" in number else r"(:\d+)?"
        card["namePatterns"] = [rf"^c\.?\s?i\.?\s?{number}{salts}$"]
    if n in NAMED:
        label = target + (f" ({', '.join(NAMED[n][1])})" if NAMED[n][1] else "")
    else:
        label = target + (f" ({alias_list[0]})" if alias_list and not CAS.fullmatch(alias_list[0]) else "")
    where = "Table 1 as inserted by Amendment No. 1 (2023)" if amended else "Table 1"
    card["text"] = (f"{label} is on India's list of colourants allowed in cosmetic products (IS 4707 Part 1, "
                    f"{where}, adopted by Cosmetics Rules 2020 rule 39(3)): " + "; ".join(notes)
                    + "; lakes or salts of it using substances not prohibited under IS 4707 Part 2 Annex A are "
                    f"equally allowed (clause 4.1, note 1) [{citation}].")
    return card, info


def main():
    main_text, amd_text = raw_text(PDF), raw_text(AMD)
    source = flat(main_text) + flat(amd_text)
    rows = entries(table_lines(main_text, "Table 1 GRAS LIST OF COLORANTS", "\nNOTES\n"), list(range(1, 155)))
    rows_amd = entries(table_lines(amd_text, "Insert the following after Sl No. 154 :", None), AMD_SL)

    cards, review = [], {"field": {}, "limits": [], "other": [], "lakes": 0, "amd": [], "nocolour": []}
    for n, s in [*rows.items(), *rows_amd.items()]:
        card, info = card_for(n, s, amended=n >= 155)
        cards.append(card)
        review["field"][info["field"] or "(all products)"] = review["field"].get(info["field"] or "(all products)", 0) + 1
        if info["limit"]:
            review["limits"].append((n, card["target"], info["limit"][0]))
        if info["other"]:
            review["other"].append((n, card["target"], info["other"]))
        review["lakes"] += bool(info.get("lakes_phrase"))
        if n >= 155:
            review["amd"].append(card)
        if not info["colour"]:
            review["nocolour"].append(n)

    # Checks: quotes are in the source; a number/percent left over must be an "Other" condition.
    missing = [(c["id"], q) for c in cards for q in c["sourceQuotes"] if flat(q) not in source]
    assert not missing, missing
    text = json.dumps(cards, ensure_ascii=False)
    assert "BSB Edge" not in text and "@" not in text and not IP.search(text), "watermark text in cards"
    main_ci = {c["target"] for c in cards[:154]}
    clash = [c["target"] for c in review["amd"] if c["target"] in main_ci]
    assert not clash, f"amendment CI number already in Table 1: {clash}"
    for n, _, o in review["other"]:
        assert not re.fullmatch(r"\d+(\.\d+)? ?(percent|ppm)", o), (n, o)

    (OUT / "is4707-part1-colourants.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    by_status = {}
    for c in cards:
        by_status[c["ruleStatus"]] = by_status.get(c["ruleStatus"], 0) + 1
    dup = {}
    for c in cards:
        dup.setdefault(c["target"], []).append(c["citation"])
    dup = {k: v for k, v in dup.items() if len(v) > 1}
    lines = [
        "# India IS 4707 Part 1 (colourants): review notes", "",
        "Sources: IS 4707 (Part 1) : 2020 (Fourth Revision, July 2020), Table 1 \"GRAS list of colorants\", "
        "Sl No. 1-154; Amendment No. 1 (February 2023), which inserts Sl No. 155-179 after 154. Built by "
        "scripts/ingest_india_is4707_part1.py.", "",
        f"- Entries in source: 154 + {len(AMD_SL)} (amendment) = {154 + len(AMD_SL)}. Cards: {len(cards)} "
        f"(one per Sl No.; none split, none skipped). By status: {dict(sorted(by_status.items()))}.",
        "- effectiveDate: the standard and the amendment print a month only, so the first of the month is used "
        f"({EFFECTIVE}, {EFFECTIVE_AMD}). Cosmetics Rules 2020 (Tenth Schedule note) make a new or amended BIS "
        "standard mandatory six months after publication; both dates are in the past either way.",
        "- The page watermark is dropped before parsing; no part of it is in any output.", "",
        "## Policies", "",
        "- Target \"CI nnnnn\"; aliases are the printed chemical name (lakes phrase removed), the common-ingredient "
        "glossary names and CAS numbers. EC numbers are not used as names.",
        "- Column 7 (product type, body parts), as the Taiwan/ASEAN colorant categories approved there: "
        "\"Rinse-off products\" FAILs in leave-on products; \"Not to be used in products applied on mucous membranes\" "
        "FAILs in lip, eye and oral-hygiene products; \"Not to be used in eye products\" FAILs in eye products.",
        "- Column 8 (maximum concentration in ready for use preparation): a % limit (80% near-limit rule applies). "
        "5 ppm = 0.0005%. Sl 77 (CI 45396): 1 percent only when used in lip products.",
        "- Column 9 (\"Other\"): kept as text \"Other limitations: ...\" -> RESTRICTED, WARN (conditions of use). "
        "This includes the purity criteria entries (decision item in-is4707-p1-q-purity-criteria).",
        "- No column 8 or 9 -> ALLOWED (PASS), even with a column 7 field limit (the field still FAILs a wrong product).",
        "- Note 1 (lakes or salts are equally allowed): a \"CI nnnnn:n\" name matches the entry. Lakes named in words are "
        f"not matched. {review['lakes']} chemical names also print \"and its insoluble barium, strontium and zirconium "
        "lakes, salts and pigments\".",
        "- Positive list (rule 39(3): no dyes, colours or pigments other than those in IS 4707 Part 1/Part 2 and the "
        "Tenth Schedule): NOT encoded. An unlisted colourant is not flagged. Raised for review (see report); it needs "
        "a positiveLists entry for IN_CDSCO in src/lib/markets/registry.ts.",
        "- Notes 1-2 under Table 1 (titanium dioxide / zinc oxide \"for use as a UV-filter\", see Part 2 Annex D): quoted "
        "in the text of Sl 144 and 145. The checker can't tell colourant use from UV-filter use, so the Part 1 card and "
        "the UV-filter card both apply and the strictest finding wins (as Taiwan notes 3-4).",
        "- Not encoded: Annex A (strontium compounds excluded from the scope of the standard; covered by Part 2), "
        "clause 3.1 general GRAS wording.", "",
        f"## Column 7 field of application: {dict(sorted(review['field'].items()))}", "",
        f"## With a maximum concentration: {len(review['limits'])}", "",
        *[f"- #{n} {t}: {p}" for n, t, p in review["limits"]], "",
        f"## Column 9 kept as text (WARN): {len(review['other'])}", "",
        *[f"- #{n} {t}: {o}" for n, t, o in review["other"]], "",
        f"## Amendment No. 1: {len(review['amd'])} entries inserted (all products, no conditions)", "",
        "- The amendment prints no Sl No. 177. Sl 176 and 178 print the same (truncated) chemical name and CI 12740; "
        "176 also prints CAS 6407-78-9. Both are kept as printed; they give the same result.",
        f"- No colour printed for Sl {', '.join(map(str, review['nocolour']))} (no effect on the result).",
        *["- CI numbers shared by two or more entries: " + "; ".join(f"{k}: {', '.join(v)}" for k, v in dup.items())], "",
        "## Every card (citation: target | aliases | scope)", "",
        *[f"- {c['citation']}: {c['target']} | {', '.join(c['aliases'])}"
          + (f" | not in {','.join(c['excludedFields'])}" if c.get("excludedFields") else "")
          + (f" | {','.join(c['productTypes'])} only" if c.get("productTypes") else "")
          + (f" | max {c['limits'][0]['maxPct']}%" + (f" in {c['limits'][0]['whenCategory']}" if c['limits'][0].get('whenCategory') else "") if c.get("limits") else "")
          + f" | {c['ruleStatus']}" for c in cards], "",
    ]
    (OUT / "is4707-part1-review.md").write_text("\n".join(lines))
    print(f"{len(cards)} cards; {by_status}; fields {review['field']}; limits {len(review['limits'])}; "
          f"other {len(review['other'])}; shared CI {dup}")


if __name__ == "__main__":
    main()
