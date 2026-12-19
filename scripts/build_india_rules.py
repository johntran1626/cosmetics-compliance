#!/usr/bin/env python3
"""Build India (IN_CDSCO) rule cards from the text of the Cosmetics Rules, 2020.

Source (data/sources/india/): cosmetics-rules-2020.pdf/.txt, G.S.R. 763(E), 15 December 2020
(Gazette of India copy), and cosmetics-rules-amendment-2025.pdf/.txt, G.S.R. 513(E), 29 July 2025
(does not change rules 37-39).

Only the ingredient rules printed in the Rules themselves. The lists of IS 4707 (Part 1
colourants; Part 2 prohibited, restricted, preservatives, UV filters), which rule 39(2)-(3)
incorporates, are not loaded yet (needs the BIS 2025 standard).

  Rule 18(3) + 39(4): hexachlorophene not imported or manufactured; soaps up to 1% with a
      warning (manufacture only) -> BANNED with the soap proviso as condition (WARN).
  Rule 39(5): mercury: eye-area products up to 70 ppm as a preservative; other products
      1 ppm unintentional -> RESTRICTED, 0.007% in eye products, 0.0001% otherwise.
  Rule 39(6): lead and arsenic compounds for colouring -> BANNED with that purpose as
      condition (WARN); matched on names starting with the element.
  Rule 37: hair dyes with para-phenylenediamine carry a caution legend -> RESTRICTED (WARN).
  Rule 38: toothpaste fluoride at most 1000 ppm, stated on tube and carton -> RESTRICTED
      text (WARN): the limit is counted as fluoride, so no % check on a compound.

Run: python3 -I scripts/build_india_rules.py
"""
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data/sources/india"
OUT = ROOT / "data/rules/india"
VERIFIED = "2026-12-18"
EFFECTIVE = "2020-12-15"
URL = "https://thc.nic.in/Central%20Governmental%20Rules/e%20Cosmetics%20Rules,%202020.pdf"
CITE = "India Cosmetics Rules 2020"


def flat(t: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", t))


def base(cid, target, status, citation, text, quotes, **extra):
    c = {"id": cid, "markets": ["IN_CDSCO"], "kind": "INGREDIENT", "target": target, "ruleStatus": status,
         "citation": citation, "text": text, "sourceUrl": URL, "effectiveDate": EFFECTIVE,
         "lastVerified": VERIFIED, "sourceQuotes": quotes}
    c.update(extra)
    return c


CARDS = [
    base("in-rule-39-4-hexachlorophene", "Hexachlorophene", "BANNED", f"{CITE} Rule 39(4)",
         "Hexachlorophene may not be used in cosmetics imported into or manufactured in India (Cosmetics Rules "
         "2020, rules 18(3) and 39(4)). Exception: soaps manufactured in India may contain up to 1% w/w, with the "
         "label warning \"Contains hexachlorophene - not to be used on babies\".",
         ["No cosmetic containing hexachlorophene shall be manufactured", "No cosmetic containing hexachlorophene shall be imported."],
         condition="in case of soaps, hexachlorophene may be used in concentrations not exceeding one per cent weight "
                   "by weight (manufacture only; imports barred by rule 18(3)), with the warning \"Contains "
                   "hexachlorophene - not to be used on babies\""),
    base("in-rule-39-5-mercury", "Mercury", "RESTRICTED", f"{CITE} Rule 39(5)",
         "Mercury in cosmetics in India (Cosmetics Rules 2020, rule 39(5)): in products for use only in the eye "
         "area, not more than 70 ppm (0.007%) calculated as the metal, as a preservative; in other finished "
         "products, unintentional mercury not more than 1 ppm. Mercury compounds count as the metal (not checked "
         "on the compound's %).",
         ["in cosmetics intended for use only in the area of eye, the level of mercury not exceeding seventy "
          "parts per million (0.007 per cent.) of mercury, calculated as the metal, as a preservative",
          "in other finished cosmetic products, unintentional mercury shall not exceed one part per million (1 ppm)"],
         limits=[{"maxPct": 0.007, "whenCategory": "EYE_PRODUCT"}, {"maxPct": 0.0001, "otherwise": True}]),
    base("in-rule-39-6-lead", "Lead compounds (for colouring)", "BANNED", f"{CITE} Rule 39(6)",
         "Lead compounds may not be used to colour cosmetics in India (Cosmetics Rules 2020, rule 39(6)).",
         ["The use of lead and arsenic compounds for the purpose of colouring cosmetics is prohibited."],
         condition="for the purpose of colouring cosmetics", namePatterns=[r"^lead(?=\s|$)"]),
    base("in-rule-39-6-arsenic", "Arsenic compounds (for colouring)", "BANNED", f"{CITE} Rule 39(6)",
         "Arsenic compounds may not be used to colour cosmetics in India (Cosmetics Rules 2020, rule 39(6)).",
         ["The use of lead and arsenic compounds for the purpose of colouring cosmetics is prohibited."],
         condition="for the purpose of colouring cosmetics", namePatterns=[r"^arsenic(?=\s|$)"]),
    base("in-rule-37-ppd", "Para-phenylenediamine", "RESTRICTED", f"{CITE} Rule 37",
         "Hair dyes containing para-phenylenediamine or other dyes, colours and pigments must carry the caution "
         "legend of rule 37 (skin irritation; preliminary patch test; not for eyelashes or eyebrows) in English "
         "and local languages on the inner and outer labels, with patch-test instructions in the pack "
         "(Cosmetics Rules 2020, rule 37).",
         ["Hair dyes containing Para- phenylenediamine or other dyes, colours and pigments shall be labelled with the following legend"],
         aliases=["p-Phenylenediamine"]),
    base("in-rule-38-fluoride", "Fluoride (toothpaste)", "RESTRICTED", f"{CITE} Rule 38",
         "Toothpaste fluoride content may not exceed 1000 ppm, and the fluoride content in ppm must be stated on "
         "the tube and carton, with the date of expiry (Cosmetics Rules 2020, rule 38). The limit is counted as "
         "fluoride, so a fluoride compound's % is not checked against it.",
         ["Fluoride content in toothpaste shall not be more than 1000 ppm and the content of fluoride in terms"],
         namePatterns=[r"fluoride$", r"monofluorophosphate$"]),
]


def main():
    source = flat((SRC / "cosmetics-rules-2020.txt").read_text())
    missing = [(c["id"], q) for c in CARDS for q in c["sourceQuotes"] if flat(q) not in source]
    assert not missing, missing
    OUT.mkdir(exist_ok=True)
    (OUT / "rules-2020.json").write_text(json.dumps(CARDS, ensure_ascii=False, indent=2) + "\n")
    print(f"{len(CARDS)} cards")


if __name__ == "__main__":
    main()
