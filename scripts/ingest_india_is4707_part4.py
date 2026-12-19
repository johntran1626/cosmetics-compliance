#!/usr/bin/env python3
"""Build India (IN_CDSCO) UV-filter rule cards from BIS IS 4707 (Part 4) : 2022.

Source (local only, copyrighted, git-ignored): data/sources/india/bis/is4707-part4-2022.pdf,
"Classification of Cosmetic Raw Materials and Adjuncts, Part 4 List of U.V. filters Allowed in
Cosmetics with Restriction (Fifth Revision)", December 2022. Annex A, Table 1, entries i)-xxix).
No amendment has been issued for Part 4. Cosmetics Rules 2020 rule 39(2)-(3) adopt IS 4707.

Rules (see data/rules/india/is4707-part4-review.md; open questions in
data/decisions/items/india-is4707-part4.json):
  * Every entry is RESTRICTED ("allowed with restriction"), its cap an upper bound in every
    product, as ASEAN Annex VII and the Taiwan sunscreen list.
  * "(as acid)": the cap is checked on the free acid (and other non-salt names); named salts get a
    card without a % (WARN), as Taiwan. Octocrylene, an ester printed "10 (as acid)", keeps 10%.
  * Zinc oxide and titanium dioxide are also colourants (note 2 for titanium dioxide): the 25%
    cap is checked in sunscreens only, as ASEAN; elsewhere WARN.
  * Columns (4) and (5) go into the text as "Other limitations:" and "Label warnings:", so a
    product below 80% of the cap still WARNs (src/lib/decisions/conditions.ts).
  * Whether the list is a positive list (unlisted UV filters not allowed) is not encoded.

The PDF carries a per-download watermark; those lines are dropped before parsing and no
extracted text is saved. Run: python3 -I scripts/ingest_india_is4707_part4.py
"""
import json
import pathlib
import re
import subprocess
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
PDF = ROOT / "data/sources/india/bis/is4707-part4-2022.pdf"
OUT = ROOT / "data/rules/india"
CITE = "India IS 4707 Part 4"
ID = "in-is4707-p4-"
URL = "https://standardsbis.bsbedge.com/BIS_SearchStandard.aspx?Standard_Number=IS+4707&id=0"
EFFECTIVE = "2022-12-01"  # the standard prints "December 2022" only
VERIFIED = "2026-12-18"
TITLE = "LIST OF PERMITTED U.V. FILTERS WHICH COSMETIC PRODUCTS MAY CONTAIN"
LIMIT_HEADER = "Maximum Authorized Concentration, Percent"
ROMAN = ["i", "ii", "iii", "iv", "v", "vi", "vii", "viii", "ix", "x", "xi", "xii", "xiii", "xiv", "xv", "xvi",
         "xvii", "xviii", "xix", "xx", "xxi", "xxii", "xxiii", "xxiv", "xxv", "xxvi", "xxvii", "xxviii", "xxix"]
ALSO_COLORANT = {"zinc oxide", "titanium dioxide"}
# Entry xxix prints the first line of its INCI name above the CAS line, after the chemical name.
INCI_LINES_BEFORE_CAS = {"xxix": 1}
NOTES = {
    "1": "Not required if concentration is 0.5 percent or less and when it is used only for product protection purposes.",
    "2": "For use as a colorant, see IS 4707 (Part 1 : Colorants), No 144.",
    "3": "In case of combined use of methylene bis — Benzotriazolyltetramethylbutylphenol and methylene bis "
         "—benzotriazolyltetramethylbutylphenol (nano), the sum shall not exceed the limit given.",
}
WATERMARK_PREFIX = re.compile(r"^.*?\(\S+@\S+\)\s*(?:\d{1,3}\.){3}\d{1,3}\.?")
CAS_RE = re.compile(r"\b\d{2,7}-\d{2}-\d\b")
SALT = re.compile(r"\bsalts?\b|sodium|potassium|triethanolamine|^Benzophenone-5$", re.I)
JUNK = re.compile(r"^(IS 4707 \(Part 4\) : 2022|Table 1\b|\(Clause 3\.1\)|Sl No\.|Concentration, Percent|"
                  r"Other Limitations and|Requirements|Conditions of Use and|Warnings which must be|"
                  r"Printed on the Label|\(1\) \(2\) \(3\) \(4\) \(5\))")


def nfkc(t: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", t)).strip()


def flat(t: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", t))


def source_lines() -> list[str]:
    """pdftotext -raw lines with the watermark removed (never written anywhere)."""
    raw = subprocess.run(["pdftotext", "-raw", str(PDF), "-"], check=True, capture_output=True).stdout.decode()
    lines = []
    for line in raw.splitlines():
        if "BSB Edge" in line:
            continue
        lines.append(WATERMARK_PREFIX.sub("", line).rstrip())
    assert not any("@" in l or re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", l) for l in lines), "watermark left"
    return lines


def table_rows(lines: list[str]) -> dict[str, list[str]]:
    start = next(i for i, l in enumerate(lines) if l.startswith("(1) (2) (3) (4) (5)"))
    stop = next(i for i, l in enumerate(lines) if l.strip() == "NOTES")
    rows: dict[str, list[str]] = {}
    current = None
    for line in lines[start:stop]:
        s = line.strip()
        if not s or JUNK.match(s) or re.fullmatch(r"\d+", s):
            continue
        m = re.match(r"^([ivx]+)\)\s+(.*)$", s)
        if m:
            current = m.group(1)
            rows[current] = [m.group(2)]
        elif current:
            rows[current].append(s)
    assert list(rows) == ROMAN, list(rows)
    return rows


def join(parts: list[str]) -> str:
    out = ""
    for p in parts:
        out = out + p if out.endswith("-") and re.match(r"[\w(\[]", p) else (out + " " + p if out else p)
    return nfkc(out)


def split_chem(chem: str) -> list[str]:
    names = []
    for part in chem.split("/"):
        part = re.sub(r"\s*\((USAN|USAN : BAN)\)$", "", part.strip())
        paren = re.match(r"^(.*\S)\s+\(([A-Z][a-z]+)\)$", part)  # "2-Ethylhexyl salicylate (Octisalate)"
        names += [paren.group(1), paren.group(2)] if paren else [part]
    return [n for n in names if n]


def parse(sl: str, lines: list[str]) -> dict:
    cas_i = next(i for i, l in enumerate(lines) if "(CAS No." in l)
    cap_i = next(i for i, l in enumerate(lines) if i > cas_i and re.match(r"^\d+(\.\d+)?(\s|$)", l))
    k = INCI_LINES_BEFORE_CAS.get(sl, 0)
    chem_lines = lines[:cas_i - k]
    cas_line = lines[cas_i]
    before_cas = cas_line.split("(CAS No.")[0].strip()
    inci_lines = lines[cas_i - k:cas_i] + ([before_cas] if before_cas else []) + lines[cas_i + 1:cap_i]
    chem = re.sub(r"(?<=[a-z])\s?\d\)$", "", join(chem_lines))  # footnote marker "Titanium dioxide2)"
    inci = [re.sub(r"^\((.*)\)$", r"\1", x.strip()) for x in join(inci_lines).split(", ")] if inci_lines else []
    tail = lines[cap_i:]
    m = re.match(r"^(\d+(?:\.\d+)?)\s*(\(as acid\)|3\))?\s*(.*)$", tail[0])
    cap, marker, rest = float(m.group(1)), m.group(2) or "", m.group(3)
    tail_text = [rest] + tail[1:] if rest else tail[1:]
    # Column (5) is "—" except entry iii, whose warning is the last line.
    if tail_text and tail_text[-1].endswith("—"):
        tail_text[-1] = tail_text[-1][:-1].strip()
        label = ""
    else:
        label = tail_text.pop() if tail_text else ""
    limitation = join([x for x in tail_text if x]).strip(" —")
    return {
        "sl": sl, "chem": chem, "chem_names": split_chem(chem), "inci": [x for x in inci if x],
        "cas": CAS_RE.findall(cas_line), "cap": cap, "cap_line": tail[0], "as_acid": marker == "(as acid)",
        "note": "3" if marker == "3)" else ("2" if re.search(r"\d\)$", join(chem_lines)) else
                                             ("1" if label.endswith("(1)") else "")),
        "limitation": limitation, "label": re.sub(r"\(1\)$", "", label).strip(),
        "quotes": [chem_lines[0], cas_line] + inci_lines[:1]
        + ([tail_text[0]] if limitation else []) + ([label] if label else []),
    }


def alias(names, target):
    seen, out = {target.lower()}, []
    for n in sorted(names, key=lambda x: (x.lower(), x)):
        if n.lower() not in seen:
            seen.add(n.lower())
            out.append(n)
    return out


def main():
    lines = source_lines()
    rows = table_rows(lines)
    source = flat(" ".join(lines))
    cards, review = [], {"acid": [], "colorant": [], "conditions": [], "notes": []}
    for sl in ROMAN:
        e = parse(sl, rows[sl])
        # "X and its ... salts" describes a group; the acid name is the part before "and its".
        group = [n for n in e["chem_names"] if " and its " in n]
        names = [n for n in e["chem_names"] if n not in group] + [n.split(" and its ")[0] for n in group] + e["inci"]
        target = e["inci"][0] if e["inci"] else e["chem_names"][-1]
        citation = f"{CITE}/{sl}"
        cas = f" (CAS {', '.join(e['cas'])})" if e["cas"] else ""
        cap_txt = f"{e['cap']:g}%{' (as acid)' if e['as_acid'] else ''}"
        extra = []
        if e["limitation"]:
            extra.append(f"Other limitations: {e['limitation']}.".replace("..", "."))
            review["conditions"].append((sl, target, e["limitation"]))
        if e["label"]:
            extra.append(f"Label warnings: {e['label']}.")
        if e["note"]:
            extra.append(f"Note {e['note']}: {NOTES[e['note']]}")
            review["notes"].append((sl, target, e["note"]))
        # Column (3) prints the unit only in its heading; the row gives the bare number.
        quotes = [TITLE, LIMIT_HEADER] + [q for q in e["quotes"] if q]
        if e["cap_line"] not in quotes:
            quotes.append(e["cap_line"])
        if e["note"]:
            quotes.append(NOTES[e["note"]])
        missing = [q for q in quotes if flat(q) not in source]
        assert not missing, (sl, missing)

        def card(cid, tgt, nms, sentence_extra="", limits=None):
            text = " ".join([f"{tgt}{cas} is a UV filter allowed with restriction in cosmetics in India "
                             f"(IS 4707 Part 4, Table 1). Maximum authorized concentration: {cap_txt}."]
                            + extra + ([sentence_extra] if sentence_extra else []) + [f"({citation})"])
            c = {"id": cid, "markets": ["IN_CDSCO"], "kind": "INGREDIENT", "target": tgt,
                 "aliases": alias(nms, tgt), "ruleStatus": "RESTRICTED", "citation": citation, "text": text,
                 "sourceUrl": URL, "effectiveDate": EFFECTIVE, "lastVerified": VERIFIED, "sourceQuotes": quotes}
            if limits:
                c["limits"] = limits
            return c

        if target.lower() in ALSO_COLORANT:
            review["colorant"].append((sl, target))
            cards.append(card(f"{ID}{sl}", target, names,
                              "This cap is checked in sunscreens; in other products (e.g. as a colourant) it is "
                              "shown as a condition to check.",
                              [{"maxPct": e["cap"], "whenCategory": "SUNSCREEN"}]))
            continue
        if e["as_acid"]:
            salts = [n for n in names if SALT.search(n)]
            acid = [n for n in names if n not in salts]
            review["acid"].append((sl, target, list(dict.fromkeys(acid)), list(dict.fromkeys(salts))))
            if acid:
                at = target if target in acid else acid[0]
                cards.append(card(f"{ID}{sl}", at, acid, limits=[{"maxPct": e["cap"]}]))
            if salts:
                st = target if target in salts else salts[0]
                cards.append(card(f"{ID}{sl}-salts" if acid else f"{ID}{sl}", st, salts,
                                  "The cap is counted as the free acid, so a salt's % is not checked against it."))
            continue
        cards.append(card(f"{ID}{sl}", target, names, limits=[{"maxPct": e["cap"]}]))

    for c in cards:
        blob = json.dumps(c, ensure_ascii=False)
        assert "BSB Edge" not in blob and "@" not in blob, c["id"]
    (OUT / "is4707-part4-uv-filters.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")

    lines_md = [
        "# India IS 4707 Part 4 (UV filters): review notes", "",
        f"Source: IS 4707 (Part 4) : 2022 (Fifth Revision), December 2022, Annex A Table 1 \"List of U.V. Filters "
        f"Allowed in Cosmetics with Restriction\". No amendment issued. Entries in source: {len(ROMAN)} (i-xxix); "
        f"cards: {len(cards)}. All RESTRICTED. effectiveDate {EFFECTIVE} (only the month is printed). "
        "Citation \"India IS 4707 Part 4/<Sl No>\" with the Sl No as printed (roman numeral).", "",
        "Each cap is an upper bound in every product (the annex says the filters \"may be added to other cosmetic "
        "products within the limits and under the condition laid down\"). Skipped entries: none.", "",
        f"## Zinc oxide and titanium dioxide: cap checked in sunscreens only: {len(review['colorant'])}", "",
        *[f"- {sl}) {t}: also used as a colourant (for titanium dioxide note 2 points to IS 4707 Part 1, No 144); "
          "outside sunscreens WARN (conditions of use). Decision item in-is4707-p4-q-zno-tio2."
          for sl, t in review["colorant"]], "",
        f"## Cap \"(as acid)\": checked on the acid / non-salt names; named salts get a card without a %: "
        f"{len(review['acid'])}", "",
        *[f"- {sl}) {t}: capped names {', '.join(a) or 'none'}; salt names (WARN, no %) {', '.join(s) or 'none printed'}"
          for sl, t, a, s in review["acid"]],
        "- Octocrylene (viii) is an ester, yet printed \"10 (as acid)\": checked as 10% of octocrylene. "
        "Decision item in-is4707-p4-q-as-acid.", "",
        f"## Other limitations / label warnings in the text (WARN below 80% of the cap): {len(review['conditions'])}", "",
        *[f"- {sl}) {t}: {lim}" for sl, t, lim in review["conditions"]], "",
        f"## Table notes written into the text: {len(review['notes'])}", "",
        *[f"- {sl}) {t}: note {n}" for sl, t, n in review["notes"]],
        "- Note 3 (combined limit with the nano form) is text only: no nano name is matched. Decision item "
        "in-is4707-p4-q-nano.", "",
        "## Split entries", "",
        "- xix) split into Benzophenone-4 (acid, 5% cap) and Benzophenone-5 (sodium salt, no %).",
        "- xxi) has only salt names (disodium salt): one card without a %.", "",
        "## Not encoded", "",
        "- Whether Table 1 is a positive list (UV filters not listed may not be used as UV filters): decision item "
        "in-is4707-p4-q-positive-list. Filters used only to protect the product are outside the list (annex text).",
        "- Aliases are only names printed in the entry (chemical name, INN/USAN, INCI). Unnamed salts of iv), v), "
        "vii) are not matched.", "",
    ]
    (OUT / "is4707-part4-review.md").write_text("\n".join(lines_md))
    print(f"{len(cards)} cards from {len(ROMAN)} entries; as-acid {len(review['acid'])}; "
          f"colourant {len(review['colorant'])}; conditions {len(review['conditions'])}")


if __name__ == "__main__":
    main()
