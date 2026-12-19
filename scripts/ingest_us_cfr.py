"""Build US rule cards from 21 CFR (eCFR XML, version 2026-12-17) in data/sources/us/.

Outputs:
  data/rules/us/cfr-prohibited-restricted.json  Part 700 Subpart B and 21 CFR 250.250(e)
  data/rules/us/color-additives.json            Part 73 Subpart C (exempt from certification)
                                                 and Part 74 Subpart C (certified) cosmetic listings
  data/rules/us/review.md                        what was read and how each listing was mapped

Every sourceQuote is copied from the XML text (tags stripped, entities decoded, whitespace
collapsed); src/lib/evals/us.test.ts checks them against the same files.

Mapping of the listing wording to product categories:
  "cosmetics generally, including ... the area of the eye"  no category limit
  "cosmetics generally" (no eye wording)                   not in EYE_PRODUCT (21 CFR 70.5(a))
  "externally applied cosmetics, including ... eye"          not in LIP_PRODUCT / ORAL_HYGIENE (70.3(v))
  "externally applied cosmetics"                             also not in EYE_PRODUCT
  specific uses (hair only, nail polish, lips <= 3 % ...)    hand-mapped in SPECIAL below

Run: python3 -I scripts/ingest_us_cfr.py
"""

from __future__ import annotations

import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / "us"
OUT = ROOT / "data" / "rules" / "us"
VERSION = "2026-12-17"
VERIFIED = "2026-12-18"
MARKET = "US_FDA"


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", text))).strip()


def sections(path: Path):
    s = path.read_text(encoding="utf-8")
    for m in re.finditer(r'<DIV8 N="([^"]+)"[^>]*TYPE="SECTION"[^>]*>(.*?)</DIV8>', s, re.S):
        n, body = m.group(1), m.group(2)
        head = flat(re.search(r"<HEAD>(.*?)</HEAD>", body, re.S).group(1))
        paras = [flat(p) for p in re.findall(r"<P>(.*?)</P>", body, re.S)]
        yield n, head, paras


def url(section: str) -> str:
    return f"https://www.ecfr.gov/current/title-21/section-{section}"


SOURCE_TEXT = {p.name: flat(p.read_text(encoding="utf-8")) for p in SRC.glob("*.xml")}


def check_quotes(card: dict) -> None:
    for q in card["sourceQuotes"]:
        if not any(q in t for t in SOURCE_TEXT.values()):
            raise SystemExit(f"{card['id']}: quote not found in sources: {q!r}")


def card(id_, target, status, citation, text, quotes, section, **extra) -> dict:
    c = {
        "id": id_,
        "markets": [MARKET],
        "kind": "INGREDIENT",
        "target": target,
        "ruleStatus": status,
        "citation": citation,
        "text": text,
        "sourceUrl": url(section),
        "lastVerified": VERIFIED,
        "sourceQuotes": quotes,
    }
    c.update({k: v for k, v in extra.items() if v})
    check_quotes(c)
    return c


# ---------------------------------------------------------------- Part 700 and 250.250
def prohibited_restricted() -> list[dict]:
    p700 = {n: (h, ps) for n, h, ps in sections(SRC / f"cfr21-part700-{VERSION}.xml")}
    hexa = {n: (h, ps) for n, h, ps in sections(SRC / f"cfr21-250.250-{VERSION}.xml")}
    assert all(k in p700 for k in ["700.11", "700.13", "700.14", "700.15", "700.16", "700.18", "700.19", "700.23", "700.27"])
    assert "250.250" in hexa
    cards = [
        card(
            "us-700-11-bithionol", "Bithionol", "BANNED", "21 CFR 700.11",
            "Bithionol is prohibited in US cosmetics: it causes photosensitivity, and FDA may take regulatory action against any cosmetic containing it (21 CFR 700.11).",
            ["Regulatory proceedings may be initiated with respect to any cosmetic preparation containing bithionol"],
            "700.11",
        ),
        card(
            "us-700-13-mercury", "Mercury compounds", "RESTRICTED", "21 CFR 700.13",
            "Mercury compounds are prohibited in US cosmetics, with two exceptions (21 CFR 700.13(d)(2)). (i) An unavoidable trace below 1 ppm (0.0001%), calculated as the metal. (ii) Eye-area cosmetics only: up to 65 ppm (0.0065%) as the metal, as a preservative. Other limitations: (ii) applies only where no effective and safe nonmercurial preservative is available. Mercury as a skin-bleaching agent makes the product a misbranded drug (700.13(d)(1)).",
            [
                "is less than 1 part per million (0.0001 percent), calculated as the metal",
                "It is a cosmetic intended for use only in the area of the eye, it contains no more than 65 parts per million (0.0065 percent) of mercury, calculated as the metal, as a preservative, and there is no effective and safe nonmercurial substitute preservative available for use in such cosmetic.",
            ],
            "700.13",
            aliases=["Mercury"],
            limits=[{"maxPct": 0.0065, "whenCategory": "EYE_PRODUCT"}, {"maxPct": 0.0001, "otherwise": True}],
        ),
        card(
            "us-700-14-vinyl-chloride", "Vinyl chloride", "BANNED", "21 CFR 700.14",
            "Vinyl chloride is prohibited in US cosmetic aerosol products, including as a propellant (21 CFR 700.14).",
            ["Any cosmetic aerosol product containing vinyl chloride as an ingredient shipped within the jurisdiction of the Act is subject to regulatory action."],
            "700.14",
            aliases=["Chloroethylene"],
            condition="Any cosmetic aerosol product containing vinyl chloride as an ingredient (21 CFR 700.14(b)). Prohibited in aerosol products; confirm the product form.",
        ),
        card(
            "us-700-15-halogenated-salicylanilides", "Halogenated salicylanilides", "BANNED", "21 CFR 700.15",
            "Tribromsalan, dibromsalan, metabromsalan and 3,3',4,5'-tetrachlorosalicylanilide (TCSA) are prohibited in US cosmetics at any level and for any purpose (21 CFR 700.15).",
            [
                "any cosmetic product that contains such a halogenated salicylanilide as an ingredient at any level for any purpose is deemed to be adulterated",
                "Halogenated salicylanilides (tribromsalan (TBS,3,4′,5-tribromosalicylanilide), dibromsalan (DBS,4′5-dibromosalicylanilide), metabromsalan (MBS, 3,5-dibromosalicylanilide) and 3,3′,4,5′-tetrachlorosalicylanilide (TCSA))",
            ],
            "700.15",
            aliases=["Tribromsalan", "Dibromsalan", "Metabromsalan", "3,4',5-Tribromosalicylanilide", "3,4′,5-Tribromosalicylanilide",
                     "4',5-Dibromosalicylanilide", "4′,5-Dibromosalicylanilide", "3,5-Dibromosalicylanilide",
                     "3,3',4,5'-Tetrachlorosalicylanilide", "3,3′,4,5′-Tetrachlorosalicylanilide", "TCSA"],
        ),
        card(
            "us-700-16-zirconium-aerosol", "Zirconium", "BANNED", "21 CFR 700.16",
            "Zirconium-containing ingredients are prohibited in US aerosol cosmetic products (21 CFR 700.16). Non-aerosol use is not covered by this rule.",
            ["Any aerosol cosmetic product containing zirconium is deemed to be adulterated"],
            "700.16",
            condition="Any aerosol cosmetic product containing zirconium (21 CFR 700.16(b)). Prohibited in aerosol products only; confirm the product form.",
        ),
        card(
            "us-700-18-chloroform", "Chloroform", "BANNED", "21 CFR 700.18",
            "Chloroform is prohibited as an ingredient of US cosmetics (21 CFR 700.18). Residues from its use as a processing solvent, or as a byproduct of making an ingredient, do not count as an ingredient.",
            ["Any cosmetic product containing chloroform as an ingredient is adulterated"],
            "700.18",
        ),
        card(
            "us-700-19-methylene-chloride", "Methylene chloride", "BANNED", "21 CFR 700.19",
            "Methylene chloride is prohibited as an ingredient of US cosmetics (21 CFR 700.19).",
            ["Any cosmetic product that contains methylene chloride as an ingredient is deemed adulterated"],
            "700.19",
        ),
        card(
            "us-700-23-cfc-propellants", "Chlorofluorocarbon propellants", "BANNED", "21 CFR 700.23",
            "Chlorofluorocarbons may not be used as propellants in self-pressurized (aerosol) cosmetic containers (21 CFR 700.23, referring to 21 CFR 2.125).",
            ["The use of chlorofluorocarbons in cosmetics as propellants in self-pressurized containers is prohibited"],
            "700.23",
            # Chemical names and CFC numbers: from the list 700.23 points to via 21 CFR 2.125(a) (class I
            # substances, 40 CFR part 82 appendices A and F to subpart A, saved in data/sources/us/).
            aliases=["Chlorofluorocarbon", "Chlorofluorocarbons", "Trichlorofluoromethane", "Dichlorodifluoromethane",
                     "Dichlorotetrafluoroethane", "CFC-11", "CFC-12", "CFC-114"],
            condition="The use of chlorofluorocarbons in cosmetics as propellants in self-pressurized containers is prohibited (21 CFR 700.23). Confirm whether the product is an aerosol using it as a propellant.",
        ),
        card(
            "us-700-27-prohibited-cattle-materials", "Prohibited cattle materials", "BANNED", "21 CFR 700.27",
            "No US cosmetic may be made from, processed with, or contain prohibited cattle materials (specified risk materials, and others) (21 CFR 700.27). Tallow with no more than 0.15% insoluble impurities, tallow derivatives, gelatin, hides and milk products are not prohibited cattle materials. Manufacturers using cattle material must keep records.",
            ["No cosmetic shall be manufactured from, processed with, or otherwise contain, prohibited cattle materials."],
            "700.27",
            aliases=["Specified risk materials", "Mechanically separated beef"],
        ),
        card(
            "us-250-250-hexachlorophene", "Hexachlorophene", "RESTRICTED", "21 CFR 250.250(e)",
            "Hexachlorophene may be used in US cosmetics only as a preservative, at no more than 0.1% (w/w), and not in products applied to or meant for mucous membranes (21 CFR 250.250(e)). Other limitations: only at the lowest level needed to preserve the product, and only where no alternative preservative has yet been shown to be as effective.",
            ["Hexachlorophene may be used as a preservative in cosmetic products other than those which in normal use may be applied to mucous membranes or which are intended to be used on mucous membranes, at a level that is no higher than necessary to achieve the intended preservative function, and in no event higher than 0.1 percent."],
            "250.250",
            limits=[{"maxPct": 0.1}],
            excludedFields=["LIP_PRODUCT", "ORAL_HYGIENE"],
        ),
    ]
    return cards


# ---------------------------------------------------------------- color additives
EYE = "EYE_PRODUCT"
NOT_EXTERNAL = ["LIP_PRODUCT", "ORAL_HYGIENE"]
HAIR_DYES = ["HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"]

# Listings whose uses are specific: hand-mapped (section -> fields / limits / status / extra text).
SPECIAL: dict[str, dict] = {
    "73.2110": {"status": "RESTRICTED", "fields": HAIR_DYES, "limits": [{"maxPct": 2.0}],
                "note": "Only in products for colouring hair on the scalp, at most 2.0% (w/v). Other limitations: not for eyelashes, eyebrows or body hair."},
    "73.2120": {"fields": ["HAIR_CARE"], "note": "Only for colouring shampoos."},
    "73.2125": {"status": "RESTRICTED", "fields": ["ORAL_HYGIENE"], "limits": [{"maxPct": 0.1}],
                "note": "Only for colouring dentifrices, at most 0.1%. Other limitations: only in combination with the substances listed in 21 CFR 73.2125(b)(2)."},
    "73.2190": {"fields": HAIR_DYES + ["HAIR_CARE"], "excluded": [EYE],
                "note": "For colouring hair only; not for eyelashes, eyebrows or the area of the eye."},
    "73.2500": {"status": "RESTRICTED", "fields": ["NAIL_PRODUCT"], "limits": [{"maxPct": 1.0}],
                "note": "Only for colouring fingernail polish, at most 1% of the final product."},
    "73.2550": {"status": "RESTRICTED", "fields": [EYE], "limits": [{"maxPct": 4.0}],
                "note": "Only in professional-use eyebrow and eyelash tints, at most 4% by weight. Other limitations: viscosity 120-180 Pa·s, not for persons under 16, and the label conditions in 21 CFR 73.2550(c)-(d)."},
    "73.2995": {"status": "RESTRICTED", "fields": ["MAKEUP", "NAIL_PRODUCT"],
                "limits": [{"maxPct": 10.0, "whenCategory": "MAKEUP"}],
                "note": "Only in externally applied facial makeup (at most 10%) and nail polish. Other limitations: facial makeup with it is for occasional use only (e.g. Halloween), not daily use."},
    "74.2052": {"fields": [EYE, "LIP_PRODUCT", "MAKEUP", "NAIL_PRODUCT"],
                "note": "Only in eyeliner, brush-on-brow, eye shadow, mascara, lipstick, blushers and rouge, makeup and foundation, and nail enamel."},
    "74.2053": {"fields": [EYE, "MAKEUP"],
                "note": "Only in eyeliner, eye shadow, mascara and face powder; must also comply with 21 CFR 700.27 (prohibited cattle materials)."},
    "74.2208": {"status": "RESTRICTED", "limits": [{"maxPct": 0.01}], "excluded": [EYE] + NOT_EXTERNAL,
                "note": "Only in externally applied cosmetics (not lips or mucous membranes, not the eye area), at most 0.01% by weight."},
    "74.2255": {"status": "RESTRICTED", "excluded": [EYE], "limits": [{"maxPct": 5.0, "whenCategory": "LIP_PRODUCT"}],
                "note": "Allowed in mouthwashes and dentifrices, in lip products at most 5.0%, and in externally applied cosmetics; not in the eye area."},
    "74.2333": {"status": "RESTRICTED", "excluded": [EYE], "limits": [{"maxPct": 3.0, "whenCategory": "LIP_PRODUCT"}],
                "note": "Allowed in lip products at most 3% total color, and in mouthwashes, dentifrices and externally applied cosmetics; not in the eye area."},
    "74.2336": {"status": "RESTRICTED", "excluded": [EYE] + ["ORAL_HYGIENE"], "limits": [{"maxPct": 3.0, "whenCategory": "LIP_PRODUCT"}],
                "note": "Allowed in lip products at most 3% total color, and in externally applied cosmetics; not in the eye area or oral products."},
}

# Titanium dioxide and zinc oxide are also sunscreen actives: WARN, not PASS (21 CFR 700.35).
SUNSCREEN_ACTIVES = {"73.2575", "73.2991"}

# FD&C colors whose listing allows the eye area only for the straight color and its aluminum lake.
ALUMINUM_LAKE_ONLY_EYE = {"74.2101", "74.2340", "74.2705"}

RADICALS = ["aluminum", "calcium", "barium", "sodium", "potassium", "strontium", "zirconium"]

EXTRA_ALIASES = {
    "73.2125": ["Chlorophyllin-copper complex", "Sodium copper chlorophyllin"],
    "73.2250": ["Iron oxide", "Red iron oxide"],
    "73.2725": ["Ultramarine", "Ultramarine blue"],
    "73.2087": ["Cochineal"],
}


def _pct(value: float) -> str:
    return rf"(?<![\d.]){re.escape(f'{value:g}')}(?:\.0+)? percent"


def states(quotes: list[str], value: float) -> bool:
    return any(re.search(_pct(value), q) for q in quotes)


def limit_quote(section: str, uses: list[str], value: float) -> str:
    """The sentence of the restriction paragraph that states the limit, e.g. '... 2.0 percent (w/v).'"""
    for p in uses:
        p = re.sub(r"^\([bc]\) Uses? and restrictions?\. |^\(\d\) ", "", p)
        for s in re.split(r"(?<=\.) (?=[A-Z])", p):
            if re.search(_pct(value), s):
                return s
    raise SystemExit(f"{section}: no restriction sentence states {value} percent")


def mapping(sentence: str) -> tuple[list[str], str] | None:
    s = sentence.lower()
    eye = "area of the eye" in s or "ara of the eye" in s  # 73.2575 is printed "ara"
    if "externally applied" in s:
        return (NOT_EXTERNAL if eye else [EYE] + NOT_EXTERNAL), (
            "externally applied cosmetics, including the eye area" if eye else "externally applied cosmetics (not the eye area)")
    if "generally" in s or re.search(r"used in cosmetics, including", s):
        return ([] if eye else [EYE]), ("cosmetics generally, including the eye area" if eye else "cosmetics generally (not the eye area)")
    return None


def color_patterns(name: str) -> tuple[list[str], list[str]]:
    """Name regexes for a certified color: 'D&C Red No. 7', 'Red 7', its lakes. Returns (main, other-lakes)."""
    m = re.match(r"^(Ext\. D&C|FD&C|D&C) (\w+) No\. (\d+)$", name)
    assert m, name
    prefix, hue, num = m.groups()
    hue = hue.lower()
    if prefix == "Ext. D&C":
        pre = r"ext\.? ?d ?& ?c "
    elif prefix == "FD&C":
        pre = r"(?:(?:fd|d) ?& ?c )?"  # D&C lakes of FD&C colors drop the "F" (21 CFR 82.1051(b)(1))
    else:
        pre = r"(?:d ?& ?c )?"
    body = rf"^{pre}{hue} (?:no\.? ?)?{num}"
    sep = r"(?: ?[-—–] ?| )"
    radicals = "|".join(RADICALS)
    return (
        [rf"{body}(?:{sep}(?:(?:{radicals}) )?lake)?$"],
        [rf"{body}{sep}(?:{'|'.join(r for r in RADICALS if r != 'aluminum')}) lake$"],
    )


def colors() -> tuple[list[dict], list[str]]:
    out: list[dict] = []
    review: list[str] = []
    for part, certified in [("73", False), ("74", True)]:
        for n, head, ps in sections(SRC / f"cfr21-part{part}-{VERSION}.xml"):
            if not re.match(rf"^{part}\.2\d{{3}}a?$", n):
                continue
            name = re.sub(r"^§ [\d.a-z]+ ", "", head).rstrip(".").strip()
            idx = next((i for i, p in enumerate(ps) if re.match(r"^\([bc]\) Uses? and restrictions?\.", p)), None)
            assert idx is not None, n
            uses = [ps[idx]] + [p for p in ps[idx + 1: idx + 6] if re.match(r"^\(\d\) ", p)]
            first = re.sub(r"^\([bc]\) Uses? and restrictions?\. (\(1\) )?", "", uses[0])
            quote = re.split(r"(?<!No)(?<!Ext)\. ", first)[0].rstrip(".") + "."
            if quote not in uses[0]:
                quote = first
            target = re.sub(r" \(.*\)$", "", name)
            aliases = []
            if target != name:
                aliases.append(re.search(r"\((.*)\)$", name).group(1))
            aliases += EXTRA_ALIASES.get(n, [])
            cite = f"21 CFR {n}"
            sp = SPECIAL.get(n)
            if sp:
                fields, excluded, limits = sp.get("fields", []), sp.get("excluded", []), sp.get("limits", [])
                status = sp.get("status", "ALLOWED")
                use_text = sp["note"]
                how = "hand-mapped: " + use_text
            else:
                mp = mapping(first)
                assert mp, (n, first)
                excluded, how = mp
                fields, limits = [], []
                status = "ALLOWED"
                use_text = f"Listed for {how}."
            cert = (" Each batch must be certified by FDA (21 CFR Part 74 Subpart C)." if certified
                    else " Exempt from batch certification.")
            text = f"{name} is a US color additive listed for cosmetics ({cite}). {use_text}{cert}"
            if n in SUNSCREEN_ACTIVES:
                status = "RESTRICTED"
                text += (" Other limitations: it is also a sunscreen active; a product labeled or used as a sunscreen"
                         " is regulated as a drug (21 CFR 700.35), not only as a cosmetic.")
            extra: dict = {"aliases": aliases, "fields": fields, "excludedFields": excluded, "limits": limits}
            quotes = [quote]
            for lim in limits:
                if not states(quotes, lim["maxPct"]):
                    quotes.append(limit_quote(n, uses, lim["maxPct"]))
            if certified:
                main, other = color_patterns(name)
                extra["namePatterns"] = main
                if n in ALUMINUM_LAKE_ONLY_EYE:
                    # Other lakes of these colors are not listed for the eye area.
                    eye_quote = next(p for p in uses if "Aluminum Lake" in p)
                    eye_quote = re.sub(r"^(\([bc]\) Uses? and restrictions?\. )?\(\d\) |^\([bc]\) Uses? and restrictions?\. ", "", eye_quote).split(", subject to")[0].split(", in amounts")[0]
                    extra["namePatterns"] = [main[0].replace(
                        f"(?:(?:{'|'.join(RADICALS)}) )?lake", "(?:aluminum )?lake")]
                    lake = card(
                        f"us-{n.replace('.', '-')}-lakes", f"{name} lakes other than aluminum", "ALLOWED", cite,
                        f"Lakes of {name} other than the aluminum lake are listed for cosmetics generally (21 CFR 82.51 / 82.1051) but not for the eye area: only {name} and its aluminum lake are ({cite}).{cert}",
                        [eye_quote], n, namePatterns=other, excludedFields=[EYE],
                    )
                    out.append(lake)
                    review.append(f"| {cite} | {name} lakes (not aluminum) | not the eye area |")
            out.append(card(f"us-{n.replace('.', '-')}", target, status, cite, text, quotes, n, **extra))
            review.append(f"| {cite} | {name} | {how} |")
    return out, review


# ---------------------------------------------------------------- curated label names
# Label (INCI) names the CFR text does not print. Each is checked against EU CosIng by
# `python3 -I scripts/ingest_us_cfr.py --verify-curated` (free public CosIng search API). The CFR
# entries carry no CAS numbers, so a name passes when CosIng has it as an exact INCI name or annex
# entry name (or as the chemical name of the record whose INCI name is the card's target), and that
# record, or a record in the same search with the same CAS, names the card's substance (marker).
# card id -> (marker, [names])
CURATED: dict[str, tuple[str, list[str]]] = {
    "us-700-13-mercury": ("mercur", ["Thimerosal", "Thiomersal", "Phenyl Mercuric Acetate"]),
    "us-700-14-vinyl-chloride": ("vinyl chloride", ["Vinyl chloride monomer"]),
    "us-700-16-zirconium-aerosol": ("zirconium", [
        "Aluminum Zirconium Tetrachlorohydrex Gly", "Aluminum Zirconium Trichlorohydrex Gly",
        "Aluminum Zirconium Octachlorohydrex Gly", "Aluminum Zirconium Pentachlorohydrex Gly",
        "Aluminum Zirconium Tetrachlorohydrate", "Aluminum Zirconium Trichlorohydrate",
        "Aluminum Zirconium Octachlorohydrate", "Aluminum Zirconium Pentachlorohydrate", "Zirconium Dioxide"]),
    "us-700-18-chloroform": ("chloroform", ["Trichloromethane"]),
    "us-700-19-methylene-chloride": ("methylene chloride", ["Dichloromethane"]),
    "us-73-2095": ("carotene", ["Beta-Carotene", "beta Carotene"]),
}

# What --verify-curated found (CosIng, 2026-12-18); written to curated-aliases.json.
CURATED_HOW = {
    "us-700-13-mercury": "Thimerosal: CosIng INCI THIMEROSAL (CAS 54-64-8, 'Mercurate(1-), ethyl[2-mercaptobenzoato(2-)-O, S]-, sodium'). Thiomersal: CosIng Annex V entry 'Thiomersal' (CAS 54-64-8, same substance). Phenyl Mercuric Acetate: CosIng INCI PHENYL MERCURIC ACETATE (CAS 62-38-4, 'Phenylmercury acetate'). Mercury compounds per 21 CFR 700.13.",
    "us-700-14-vinyl-chloride": "CosIng Annex II entry 'Vinyl chloride monomer' (CAS 75-01-4).",
    "us-700-16-zirconium-aerosol": "Each is an exact CosIng INCI name whose chemical name contains zirconium: the eight aluminum zirconium chlorohydrates/chlorohydrex gly (CAS 98106-52-6, 98106-53-7, 98106-55-9, 98106-54-8, 134910-86-4, 134375-99-8, 174514-58-0, 125913-22-6) and ZIRCONIUM DIOXIDE (CAS 1314-23-4). Zirconium-containing per 21 CFR 700.16.",
    "us-700-18-chloroform": "CosIng INCI CHLOROFORM (CAS 67-66-3) gives the chemical name 'Trichloromethane'.",
    "us-700-19-methylene-chloride": "CosIng Annex III entry 'Dichloromethane; methylene chloride' (CAS 75-09-2).",
    "us-73-2095": "CosIng INCI BETA-CAROTENE (CAS 7235-40-7, '.beta.,.beta.-carotene') and Annex IV entry 'beta Carotene' (CAS 7235-40-7 among others).",
}

# Colour Index numbers for the color additives (labels outside the US name colours "CI 16035"). The CFR
# prints no CI numbers, so each is taken from an official list that prints the CI number and the card's
# name (or one of its names) in the same entry: (CI number, that entry's citation, the name it prints).
# Only exact name matches; src/lib/evals/us.test.ts checks each against that rule card. Both label forms,
# "CI 16035" and "CI16035", are written. A CI number shared by two colours (CI 15850: D&C Red No. 6 and
# No. 7) matches both cards.
CI_NUMBERS: dict[str, list[tuple[str, str, str]]] = {
    "us-73-2030": [
        ("CI 75120", "EU 1223/2009 Annex IV/109", "Annatto"),
        ("CI 75120", "Taiwan TFDA Colorant List/107", "Annatto"),
    ],
    "us-73-2087": [
        ("CI 75470", "Taiwan TFDA Colorant List/113", "Carmine"),
    ],
    "us-73-2095": [
        ("CI 40800", "EU 1223/2009 Annex IV/55", "beta Carotene"),
        ("CI 75130", "Taiwan TFDA Colorant List/109", "Beta-Carotene"),
    ],
    "us-73-2125": [
        ("CI 75810", "Taiwan TFDA Colorant List/114", "Chlorophyllin-Copper Complex"),
        ("CI 75810", "Taiwan TFDA Colorant List/114", "Sodium Copper Chlorophyllin"),
    ],
    "us-73-2162": [
        ("CI 77163", "Taiwan TFDA Colorant List/122", "Bismuth Oxychloride"),
    ],
    "us-73-2250": [
        ("CI 77489", "EU 1223/2009 Annex IV/134", "Iron oxide"),
        ("CI 77489", "Taiwan TFDA Colorant List/133", "Iron Oxides"),
        ("CI 77491", "Taiwan TFDA Colorant List/134", "Red Iron Oxide"),
    ],
    "us-73-2298": [
        ("CI 77510", "EU 1223/2009 Annex IV/138", "Ferric Ammonium Ferrocyanide"),
    ],
    "us-73-2299": [
        ("CI 77510", "Taiwan TFDA Colorant List/137", "Ferric Ferrocyanide"),
    ],
    "us-73-2329": [
        ("CI 75170", "Taiwan TFDA Colorant List/111", "Guanine"),
    ],
    "us-73-2496": [
        ("CI 77019", "ASEAN Cosmetic Directive Annex IV/CI 77019", "Mica"),
        ("CI 77019", "Taiwan TFDA Colorant List/120", "Mica"),
    ],
    "us-73-2500": [
        ("CI 77820", "Taiwan TFDA Colorant List/141", "Silver"),
    ],
    "us-73-2575": [
        ("CI 77891", "EU 1223/2009 Annex IV/143", "Titanium dioxide"),
        ("CI 77891", "Taiwan TFDA Colorant List/142", "Titanium dioxide"),
    ],
    "us-73-2645": [
        ("CI 77000", "Taiwan TFDA Colorant List/115", "Aluminum Powder"),
    ],
    "us-73-2646": [
        ("CI 77400", "Taiwan TFDA Colorant List/131", "Bronze Powder"),
    ],
    "us-73-2647": [
        ("CI 77400", "Taiwan TFDA Colorant List/131", "Copper Powder"),
    ],
    "us-73-2725": [
        ("CI 77007", "Taiwan TFDA Colorant List/118", "Ultramarine Blue"),
    ],
    "us-73-2775": [
        ("CI 77742", "Taiwan TFDA Colorant List/139", "Manganese Violet"),
    ],
    "us-73-2991": [
        ("CI 77947", "EU 1223/2009 Annex IV/144", "Zinc oxide"),
        ("CI 77947", "Taiwan TFDA Colorant List/143", "Zinc oxide"),
    ],
    "us-74-2101": [
        ("CI 42090", "Taiwan TFDA Colorant List/63", "FD&C Blue No. 1"),
    ],
    "us-74-2104": [
        ("CI 42090", "Taiwan TFDA Colorant List/63", "D&C Blue No. 4"),
    ],
    "us-74-2203": [
        ("CI 42053", "Taiwan TFDA Colorant List/61", "FD&C Green No. 3"),
    ],
    "us-74-2205": [
        ("CI 61570", "Taiwan TFDA Colorant List/90", "D&C Green No. 5"),
    ],
    "us-74-2206": [
        ("CI 61565", "Taiwan TFDA Colorant List/89", "D&C Green No. 6"),
    ],
    "us-74-2208": [
        ("CI 59040", "Taiwan TFDA Colorant List/85", "D&C Green No. 8"),
    ],
    "us-74-2254": [
        ("CI 15510", "Taiwan TFDA Colorant List/21", "D&C Orange No. 4"),
    ],
    "us-74-2255": [
        ("CI 45370", "Taiwan TFDA Colorant List/73", "D&C Orange No. 5"),
    ],
    "us-74-2304": [
        ("CI 14700", "Taiwan TFDA Colorant List/18", "FD&C Red No. 4"),
    ],
    "us-74-2306": [
        ("CI 15850", "Taiwan TFDA Colorant List/27", "D&C Red No. 6"),
    ],
    "us-74-2307": [
        ("CI 15850", "Taiwan TFDA Colorant List/27", "D&C Red No. 7"),
    ],
    "us-74-2317": [
        ("CI 26100", "Taiwan TFDA Colorant List/51", "D&C Red No. 17"),
    ],
    "us-74-2321": [
        ("CI 45380", "Taiwan TFDA Colorant List/74", "D&C Red No. 21"),
    ],
    "us-74-2322": [
        ("CI 45380", "Taiwan TFDA Colorant List/74", "D&C Red No. 22"),
    ],
    "us-74-2327": [
        ("CI 45410", "Taiwan TFDA Colorant List/77", "D&C Red No. 27"),
    ],
    "us-74-2328": [
        ("CI 45410", "Taiwan TFDA Colorant List/77", "D&C Red No. 28"),
    ],
    "us-74-2330": [
        ("CI 73360", "Taiwan TFDA Colorant List/98", "D&C Red No. 30"),
    ],
    "us-74-2331": [
        ("CI 15800", "Taiwan TFDA Colorant List/26", "D&C Red No. 31"),
    ],
    "us-74-2333": [
        ("CI 17200", "Taiwan TFDA Colorant List/37", "D&C Red No. 33"),
    ],
    "us-74-2334": [
        ("CI 15880", "Taiwan TFDA Colorant List/29", "D&C Red No. 34"),
    ],
    "us-74-2336": [
        ("CI 12085", "Taiwan TFDA Colorant List/9", "D&C Red No. 36"),
    ],
    "us-74-2340": [
        ("CI 16035", "Taiwan TFDA Colorant List/32", "FD&C Red No. 40"),
    ],
    "us-74-2602": [
        ("CI 60725", "Taiwan TFDA Colorant List/87", "D&C Violet No. 2"),
    ],
    "us-74-2602a": [
        ("CI 60730", "Taiwan TFDA Colorant List/88", "Ext. D&C Violet No. 2"),
    ],
    "us-74-2705": [
        ("CI 19140", "Taiwan TFDA Colorant List/44", "FD&C Yellow No. 5"),
    ],
    "us-74-2706": [
        ("CI 15985", "Taiwan TFDA Colorant List/31", "FD&C Yellow No. 6"),
    ],
    "us-74-2707": [
        ("CI 45350", "Taiwan TFDA Colorant List/72", "D&C Yellow No. 7"),
    ],
    "us-74-2707a": [
        ("CI 10316", "Taiwan TFDA Colorant List/3", "Ext. D&C Yellow No. 7"),
    ],
    "us-74-2708": [
        ("CI 45350", "Taiwan TFDA Colorant List/72", "D&C Yellow No. 8"),
    ],
    "us-74-2710": [
        ("CI 47005", "Taiwan TFDA Colorant List/80", "D&C Yellow No. 10"),
    ],
    "us-74-2711": [
        ("CI 47000", "Taiwan TFDA Colorant List/79", "D&C Yellow No. 11"),
    ],
}


def ci_names(cid: str) -> list[str]:
    out: list[str] = []
    for ci, _, _ in CI_NUMBERS.get(cid, []):
        for form in (ci, ci.replace(" ", "")):
            if form not in out:
                out.append(form)
    return out


def ci_how(cid: str) -> str:
    by_ci: dict[str, list[str]] = {}
    for ci, cite, name in CI_NUMBERS[cid]:
        by_ci.setdefault(ci, []).append(f"{cite} ('{name}')")
    return " ".join(f"{ci}: printed with the card's name in {'; '.join(v)}." for ci, v in by_ci.items())


def verify_curated() -> None:
    import subprocess
    import time
    import urllib.parse

    api = ("https://api.tech.ec.europa.eu/search-api/prod/rest/search?apiKey=285a77fd-1257-4271-8507-f0c6b2961203"
           "&pageSize=100&pageNumber=1&text=")
    targets = {c["id"]: c["target"] for c in prohibited_restricted() + colors()[0]}
    bad = 0
    for cid, (marker, names) in CURATED.items():
        for n in names:
            out = subprocess.run(["curl", "-s", "-X", "POST", api + urllib.parse.quote(n)],
                                 capture_output=True, text=True, timeout=60).stdout
            hits = [r["metadata"] for r in json.loads(out).get("results", [])]
            cas = lambda m: set(re.findall(r"\d{2,7}-\d\d-\d", " ".join(m.get("casNo", []))))
            text = lambda m: " ".join(sum((m.get(k, []) for k in ("inciName", "innName", "chemicalName", "chemicalDescription")), [])).lower()
            parts = lambda m: {p.strip().upper() for x in m.get("inciName", []) for p in x.split(";")}
            ok = None
            for m in hits:
                by_name = n.upper() in parts(m)
                by_chem = n.upper() in {x.upper() for x in m.get("chemicalName", [])} and targets[cid].upper() in parts(m)
                if not (by_name or by_chem):
                    continue
                same = [h for h in hits if h is m or (cas(m) and cas(h) & cas(m))]
                if any(marker in text(h) for h in same):
                    ok = f"{'INCI/annex name' if by_name else 'chemical name of ' + targets[cid]} {m.get('inciName')} CAS {sorted(cas(m))}"
                    break
            print("OK  " if ok else "FAIL", cid, "|", n, "|", ok or [h.get("inciName") for h in hits[:5]])
            bad += not ok
            time.sleep(0.2)
    raise SystemExit(1 if bad else 0)


def write_curated(card_ids: set[str]) -> None:
    assert set(CURATED) <= card_ids and set(CURATED) == set(CURATED_HOW)
    doc: dict = {
        "_about": ("Curated label names keyed by card id: names only, never status or limits. These are INCI or EU annex "
                   "names the 21 CFR text does not print. Each was checked against EU CosIng (scripts/ingest_us_cfr.py "
                   "--verify-curated): an exact CosIng INCI or annex entry name (or the chemical name of the CosIng record "
                   "whose INCI name is the card's target) whose record names the card's substance; the CFR gives no CAS "
                   "to compare. Per-card details in _about_<id>. Generated by scripts/ingest_us_cfr.py."),
    }
    assert set(CI_NUMBERS) <= card_ids
    doc["_about_ci"] = ("CI numbers (Colour Index) for the color additives: the CFR prints none, so each comes from an "
                        "official colorant list that prints the CI number and the card's name in the same entry (Taiwan "
                        "TFDA colorant list, EU or ASEAN Annex IV). Generated from CI_NUMBERS in scripts/ingest_us_cfr.py.")
    for cid in [*CURATED, *(c for c in CI_NUMBERS if c not in CURATED)]:
        how = " ".join(x for x in (CURATED_HOW.get(cid), ci_how(cid) if cid in CI_NUMBERS else None) if x)
        doc[f"_about_{cid}"] = how
        doc[cid] = [*CURATED.get(cid, ("", []))[1], *ci_names(cid)]
    (OUT / "curated-aliases.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n")


def main() -> None:
    import sys

    if "--verify-curated" in sys.argv:
        verify_curated()
    OUT.mkdir(parents=True, exist_ok=True)
    pr = prohibited_restricted()
    col, review = colors()
    ids = [c["id"] for c in pr + col]
    assert len(ids) == len(set(ids)), "duplicate ids"
    (OUT / "cfr-prohibited-restricted.json").write_text(json.dumps(pr, indent=2, ensure_ascii=False) + "\n")
    (OUT / "color-additives.json").write_text(json.dumps(col, indent=2, ensure_ascii=False) + "\n")
    write_curated(set(ids))
    lines = [
        "# US rule cards: what was read and how it was mapped",
        "",
        f"Source: eCFR Title 21, version {VERSION} (XML from the eCFR API, saved in data/sources/us/).",
        "",
        f"- Part 700 Subpart B and 21 CFR 250.250(e): {len(pr)} cards, hand-written with verbatim quotes.",
        f"- Color additives listed for cosmetics: Part 73 Subpart C (exempt from certification) and Part 74 Subpart C (certified): {len(col)} cards.",
        "- Lakes (21 CFR 82.51, 82.1051, 82.2051) are named '<color> <radical> Lake' and match the color's card.",
        "",
        "## Names (rule contract, 2026-12-18)",
        "",
        "- Inline aliases are printed in the saved sources. Exceptions are documented as `nameForms` in",
        "  src/lib/evals/contract/markets/us.ts: dibromsalan's chemical name (700.15(a) prints '4′5-' without the comma),",
        "  'Mechanically separated beef' (700.27 prints 'mechanically separated (MS) (Beef)'), and the '<color> lakes other",
        "  than aluminum' card targets (checked as the listed color name).",
        "- CFC chemical names and numbers (Trichlorofluoromethane / CFC-11, Dichlorodifluoromethane / CFC-12,",
        "  Dichlorotetrafluoroethane / CFC-114): bridge 700.23 -> 21 CFR 2.125(a) (ODS = class I substance in 40 CFR part 82,",
        "  appendix A to subpart A) -> 40 CFR part 82 subpart A, appendices A and F. Both saved in data/sources/us/ (eCFR 2026-12-17).",
        "- INCI / EU annex names the CFR does not print are in curated-aliases.json, each checked against EU CosIng",
        "  (`python3 -I scripts/ingest_us_cfr.py --verify-curated`; the CFR gives no CAS, so exact name + substance marker).",
        "- Dropped (no CFR text, no CosIng record under that exact name): Phenylmercuric nitrate, Phenylmercuric borate,",
        "  Phenylmercuric benzoate, Mercuric chloride, Mercurous chloride, Ammoniated mercury, Calomel, Zirconium oxide,",
        "  Chlorofluorocarbon 11 / 12 / 114, Carmine (cochineal), Black iron oxide, Yellow iron oxide, Ultramarine violet /",
        "  pink / green. 'Phenylmercuric acetate' became the CosIng INCI spelling 'Phenyl Mercuric Acetate'.",
        "- Short label names of certified colors ('Red 7', 'Blue 1', in namePatterns): FDA, Color Additives and Cosmetics:",
        "  Fact Sheet (content current as of 06/28/2022, saved in data/sources/us/): \"Certified colors also may be identified in",
        "  cosmetic ingredient declarations by color and number alone, without a prefix (such as \"Yellow 5\").\" Lake names with",
        "  the radical ('Red 40 Calcium Lake') follow 82.51(b) / 82.1051(b) / 82.2051(b) (D&C for lakes of FD&C colors: 82.1051(b)(1)).",
        "  A lake name without its radical ('Red 7 Lake') has no official basis found; it is kept because the golden case",
        "  us-red-7-lake-label depends on it (open for review).",
        "- Limits: each limit is quoted from the restriction paragraph that states it (e.g. 73.2110(c)(1) '2.0 percent (w/v)').",
        "- Field mapping: 'externally applied' excludes lips and mucous membranes (21 CFR 70.3(v)); no eye-area wording excludes eye products (21 CFR 70.5(a)).",
        "",
        "| Citation | Color | Mapping |",
        "|---|---|---|",
        *review,
        "",
    ]
    (OUT / "review.md").write_text("\n".join(lines))
    print(f"prohibited/restricted {len(pr)}, color additives {len(col)}")


if __name__ == "__main__":
    main()
