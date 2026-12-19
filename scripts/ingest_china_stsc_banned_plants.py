"""Parse China's banned plant/animal raw materials list (STSC 2015 Table 2, as replaced by
NMPA 2021 No.74 attachment 3) into rule cards with Latin-name patterns.

Usage: python3 -I scripts/ingest_china_stsc_banned_plants.py data/sources/china/banned-2021-74-att3.txt \
           data/rules/china/stsc-table-2.json data/rules/china/stsc-table-2-review.md

Source notes: (2) banned materials include their extracts and preparations; (3) where a part is
named, only that part is banned; otherwise the whole plant (flower, stem, leaf, fruit, seed,
root and their preparations). So a genus entry ("Aconitum L") matches any ingredient whose
Latin name starts with that genus, a species entry any name starting with genus + epithet,
and a part entry also needs the part word. Latin names also match inside brackets, as in
IECIC Chinese names ("乌头（ACONITUM CARMICHAELI）根提取物").
"""

import json
import re
import sys
import unicodedata
from datetime import date

SOURCE_URL = "https://www.nmpa.gov.cn/directory/web/nmpa/images/1622194838304011165.doc"
LEAD = r"(^|\()"  # start of name, or inside a bracket after a Chinese name

# Entries the generic rules can't express: (patterns, exact aliases, condition or None).
SPECIAL = {
    3: ([LEAD + r"inula helenium\b.*\boil\b"], ["Alanroot oil"],
        "Alanroot oil (Inula helenium L.), when used as a fragrance ingredient"),
    7: ([LEAD + r"anamirta cocculus\b.*\bfruit"], [], None),
    17: ([LEAD + r"bufo bufo gargarizans\b", LEAD + r"bufo melanostictus\b"], [], None),
    18: ([LEAD + r"cantharis vesicatoria\b", LEAD + r"mylabris phalerata\b", LEAD + r"mylabris cichorii\b"], [], None),
    24: ([LEAD + r"chenopodium ambrosioides\b.*\boil\b"], [], None),
    31: ([LEAD + r"saussurea lappa\b.*\boil\b"], ["Costus root oil"],
         "Costus root oil (Saussurea lappa Clarke), when used as a fragrance ingredient"),
    32: ([LEAD + r"crinum asiaticum\b.*\bsinicum\b"], [], None),
    42: ([LEAD + r"ephedra\b"], [], None),
    44: ([LEAD + r"euphorbia\b(?!.*\b(cerifera|antisyphilitica)\b)(?!.*candelilla)"], [], None),
    45: ([LEAD + r"myroxylon pereirae\b"], ["Peru balsam"],
         "Exudation of Myroxylon pereirae (Peru balsam, crude), when used as a fragrance ingredient"),
    46: ([LEAD + r"ficus carica\b.*\bleaf\b.*\babsolute\b"], ["Fig leaf absolute"],
         "Fig leaf absolute (Ficus carica L.), when used as a fragrance ingredient"),
    51: ([LEAD + r"illicium\b(?! verum\b)"], [], None),
    61: ([LEAD + r"laurus nobilis\b.*\bseed\b.*\boil\b"], [], None),
    79: ([LEAD + r"sophora flavescens\b.*\bseed"], [], None),
    91: ([LEAD + r"lippia citriodora\b.*\boil\b"], ["Verbena essential oil"],
         "Verbena essential oils (Lippia citriodora Kunth.) and derivatives other than absolute, when used as a fragrance ingredient"),
    99: ([LEAD + r"clematis terniflora\b.*\bmandshurica\b", LEAD + r"clematis mandshurica\b"], [], None),
    106: ([], ["Tagetes erecta flower extract", "Tagetes erecta flower oil"], None),
    107: ([], ["Cannabis sativa fruit"], None),
    108: ([], ["Cannabis sativa seed oil"], None),
    109: ([], ["Cannabis sativa leaf extract"], None),
}
AUTHOR = re.compile(r"^(L\.?,?|Link|DC,?|Tourn\.?|\(|[A-Z][a-z]*\.|[A-Z]\.|[A-Z][a-z]+$)")


def nfkc(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s)).strip()


def parse(text):
    lines = [l.strip() for l in text.replace("\x07", "\n").split("\n") if l.strip()]
    i, exp, out = lines.index("1"), 1, []
    while i < len(lines) and not lines[i].startswith("注"):
        if lines[i] == str(exp):
            out.append({"n": exp, "cn": lines[i + 1], "en": nfkc(lines[i + 2]),
                        "quotes": [lines[i + 1], lines[i + 2]]})
            exp, i = exp + 1, i + 3
        else:
            out[-1]["en"] += " " + nfkc(lines[i])
            i += 1
    return out


def latin_pattern(name):
    """'Alocasia cucullata (Lour.) Schott' -> species; 'Aconitum L, (Ranunculaceae).' -> genus."""
    name = re.sub(r"(?<=\S)\(", " (", name)  # "juncea(L.)" -> "juncea (L.)"
    words = re.sub(r"\(synonym\)|\(Synonym\)|and related species|\.$", "", name).split()
    if not words:
        return None
    genus = words[0]
    if len(words) > 1 and re.fullmatch(r"[a-z][a-z-]+", words[1]) and words[1] not in ("var", "ex", "et"):
        return LEAD + f"{genus.lower()} {words[1]}\\b"
    return LEAD + f"{genus.lower()}\\b"


def main(src, out_path, review_path):
    entries = parse(open(src, encoding="utf-8").read())
    cards, review = [], []
    for e in entries:
        n, cn, en = e["n"], e["cn"], e["en"]
        en_clean = re.sub(r"\s*\(\s*CAS No\.?[^)]*\)", "", en).strip()
        if n in SPECIAL:
            patterns, aliases, condition = SPECIAL[n]
        else:
            patterns = [p for p in (latin_pattern(x.strip()) for x in re.split(r"[;；]", en_clean)) if p]
            aliases, condition = [], None
        names = [cn] + aliases
        cn_base = re.sub(r"（[^（）]*）$", "", cn).strip()
        if cn_base != cn and len(cn_base) > 1:
            names.append(cn_base)
        is_genus = any(p.endswith(r"\b") and " " not in p.replace(LEAD, "") for p in patterns)
        scope = ("the whole genus" if is_genus else "the whole plant or animal") if n not in SPECIAL or n in (17, 18, 42, 44, 51, 99) else "the named material"
        text = (f"{en_clean} ({cn}) must not be used in cosmetics in China (STSC 2015 Table 2 #{n}). "
                f"The ban covers {scope}, including extracts and preparations, unless the entry names a part (Table 2 notes 2–3).")
        card = {
            "id": f"cn-stsc-2-{n}",
            "markets": ["CN_NMPA"],
            "kind": "INGREDIENT",
            "target": names[0],
            "aliases": list(dict.fromkeys(a for a in names[1:] if a != names[0])),
            "namePatterns": patterns,
            "ruleStatus": "BANNED",
            "citation": f"China STSC 2015 Table 2/{n}",
            "text": text,
            "sourceUrl": SOURCE_URL,
            "lastVerified": date.today().isoformat(),
            # The entry's two cells as printed: Chinese name and Latin/English name.
            "sourceQuotes": list(dict.fromkeys(e["quotes"])),
        }
        if condition:
            card["condition"] = condition
        cards.append(card)
        review.append(f"- #{n} {cn} | {en_clean} → {', '.join(patterns) or '(exact names only)'}"
                      f"{' [WARN: ' + condition + ']' if condition else ''}")
    assert [c["citation"].rsplit("/", 1)[1] for c in cards] == [str(i) for i in range(1, len(cards) + 1)]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=1)
    with open(review_path, "w", encoding="utf-8") as f:
        f.write("# China STSC Table 2 (banned plant/animal materials) parse report\n\n")
        f.write(f"- Cards: {len(cards)}; hand-written patterns for #{', #'.join(map(str, SPECIAL))}\n")
        f.write("- Quotes: each card quotes its two cells (Chinese name; Latin/English name) as printed in the source.\n")
        f.write("- Names dropped 2026-12-18 (not printed in the saved sources, and not an INCI name in EU CosIng): "
                "#3 Elecampane oil, #91 Verbena oil. The Latin-name patterns still catch the INCI names "
                "(Inula Helenium ... Oil, Lippia Citriodora ... Oil).\n\n")
        f.write("## Every entry and its match pattern\n\n")
        f.write("\n".join(review) + "\n")
    print(f"{len(cards)} cards")


if __name__ == "__main__":
    main(*sys.argv[1:4])
