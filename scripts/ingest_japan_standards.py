#!/usr/bin/env python3
"""Build Japan (JP_MHLW) ingredient rule cards.

Sources (saved under data/sources/japan/):
  standards-ja-db-p1.html, -p2.html  MHLW law database, Standards for Cosmetics (MHW
                                     Notification No.331 of 2000), consolidated text
                                     (latest amendment R6 MHLW Notification 243).
  standards-en.txt                   MHLW provisional English translation (2024 PDF).
  tar-colors-ordinance.xml           e-Gov: Ministerial Ordinance on tar colors usable in
                                     drugs etc. (MHW Ordinance No.30 of 1966).

Outputs:
  data/rules/japan/standards.json    Appendix 1 (banned), 2 (restricted), 3 (preservatives),
                                     4 (UV filters)
  data/rules/japan/tar-colors.json   83 tar colors and their lakes (Ordinance Art.3)
  data/rules/japan/review.md         curated names and column mapping, for review

Column mapping (Appendix 2-3, 3-2, 4-2): rinse-off / leave-on cosmetics not used on mucosa,
and cosmetics that may be used on mucosa (mapped to lip, eye and oral products). A blank
cell means prohibited; "○" means no upper limit (stored as a 100% cap so the product type
stays allowed).

Run: python3 -I scripts/ingest_japan_standards.py
"""
import html
import json
import pathlib
import re
import subprocess
import unicodedata
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data/sources/japan"
OUT = ROOT / "data/rules/japan"
STD = "Japan Standards for Cosmetics"
TAR = "Japan Tar Color Ordinance"
STD_URL = "https://www.mhlw.go.jp/web/t_doc?dataId=81aa1263&dataType=0&pageNo=1"
STD_URL2 = "https://www.mhlw.go.jp/web/t_doc?dataId=81aa1263&dataType=0&pageNo=2"
TAR_URL = "https://laws.e-gov.go.jp/law/341M50000100030"
VERIFIED = "2026-12-18"
MUCOSA = ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"]
# Column header of Appendix 2-3, 3 and 4: the amount cells are grams per 100 g.
HEADER_G = "100g中の最大配合量(g)"
HAIR_NAIL = [
    "HAIR_CARE",
    "HAIR_DYE_OXIDATIVE",
    "HAIR_DYE_NON_OXIDATIVE",
    "HAIR_WAVING_STRAIGHTENING",
    "NAIL_PRODUCT",
    "ARTIFICIAL_NAIL_SYSTEM",
]


def nfkc(s: str) -> str:
    # \uf062 is beta in the PDF's Symbol font.
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s.replace("\uf062", "β"))).strip()


def loose(s: str) -> str:
    """Comparison key for English names: line wraps drop spaces and hyphens."""
    return re.sub(r"[\s\-]", "", nfkc(s))


def contract_norm(s: str) -> str:
    """Same normalisation as the rule contract (src/lib/evals/contract/source-text.ts norm())."""
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[‘’ʼ′]", "'", s)
    s = re.sub(r"[“”″]", '"', s)
    s = re.sub(r"[-‐‑‒–—―−]", "", s)
    s = re.sub(r"[\u0000-\u001f\u007f­​-‍﻿]", "", s)
    return re.sub(r"\s+", "", s)


_SOURCE_KEY = None


def in_source(name: str) -> bool:
    """Is the name printed in the saved Japan sources (read as the contract's NAMES_IN_SOURCE reads them)?"""
    global _SOURCE_KEY
    if _SOURCE_KEY is None:
        parts = []
        for f in sorted(SRC.iterdir()):
            if f.suffix in (".txt", ".md"):
                parts.append(f.read_text(encoding="utf-8"))
            elif f.suffix in (".html", ".htm", ".xml"):
                parts.append(html.unescape(re.sub(r"<[^>]+>", " ", f.read_text(encoding="utf-8"))))
            elif f.suffix == ".pdf":
                for mode in ("-layout", "-raw"):
                    t = subprocess.run(["pdftotext", mode, str(f), "-"], capture_output=True, text=True, check=True).stdout
                    parts.append(t.replace("\uf061", "α").replace("\uf062", "β"))
        _SOURCE_KEY = "\u0001".join(contract_norm(p) for p in parts)
    return contract_norm(name) in _SOURCE_KEY


# Curated label names (not printed in the saved sources) go to curated-aliases.json, keyed by
# card id. Each was checked against EU CosIng by scripts/verify_japan_curated.py.
CURATED: dict = {}
# Curated names that are neither printed in the saved sources nor an exact INCI (or INN) name in EU
# CosIng (scripts/verify_japan_curated.py, 2026-12-18): dropped under the rule contract.
NOT_IN_COSING = {
    "Dimethoxane", "Cortisone", "Dexamethasone", "Hydrocortisone", "Prednisolone", "Dichloromethane",
    "Phenylmercuric Borate", "Phenylmercuric Nitrate", "3,3',4',5-Tetrachlorosalicylanilide", "Dibromsalan",
    "Metabromsalan", "Pilocarpine", "Dibucaine", "Procaine HCl", "ホルムアルデヒド",
    "Sodium Lauryldiaminoethylglycinate", "Zizyphus Jujuba Fruit Extract", "Coenzyme Q10",
    "Laurylisoquinolinium Bromide", "Methylchloroisothiazolinone/Methylisothiazolinone",
    "Methyl Diisopropyl Cinnamate", "Amyl Dimethyl PABA", "Padimate O", "Octyl Methoxycinnamate", "Borax",
}
DROPPED: dict = {}
TARGET_SWAPS: dict = {}
# Curated names that verify_japan_curated.py matched as the INN CosIng gives for the record, not as an INCI name.
INN_MATCHED = {
    "Phenylmercuric Acetate", "Furazolidone", "Nitrofurantoin", "Monobenzone", "Tribromsalan", "Benzocaine",
    "Tetracaine", "Avobenzone", "Octisalate", "Octinoxate", "Bemotrizinol", "Oxybenzone", "Sulisobenzone",
    "Ensulizole", "Bisoctrizole",
}
CURATED_ABOUT = (
    "Curated label (INCI) names for Japan Standards for Cosmetics cards, keyed by card id: names only, "
    "never status or limits. Written by scripts/ingest_japan_standards.py: a curated name that the saved "
    "Japan sources (data/sources/japan) do not print goes here instead of inline. The Japanese sources give "
    "no CAS numbers, so each name was verified as an exact INCI name of an EU CosIng record (public CosIng "
    "search API) by scripts/verify_japan_curated.py on 2026-12-18; names CosIng does not list were dropped "
    "(see data/rules/japan/review.md)."
)


# ---------------------------------------------------------------------------
# Appendix 1: banned. English from the provisional translation; INCI and examples curated.
# namePatterns only where the entry is a whole class named by an element.
# ---------------------------------------------------------------------------
APP1 = {
    1: dict(en="6-Acetoxy-2,4-dimethyl-m-dioxane", aliases=["Dimethoxane"]),
    2: dict(en="Antihistamines except those of aminoether type (such as diphenhydramine)", aliases=[], no_match=True),
    3: dict(
        en="Hormones and those derivatives except estradiol, estrone and ethinylestradiol",
        aliases=["Progesterone", "Testosterone", "Hydrocortisone", "Cortisone", "Prednisolone", "Dexamethasone"],
    ),
    4: dict(en="Vinyl chloride monomer", aliases=["Vinyl Chloride"]),
    5: dict(en="Methylene chloride", aliases=["Dichloromethane"]),
    6: dict(en="Bismuth compounds other than bismuth oxychloride", aliases=[], patterns=[r"^bismuth\b(?!.*oxychloride)"]),
    7: dict(en="Hydrogen peroxide", aliases=[]),
    8: dict(en="Cadmium compounds", aliases=[], patterns=[r"^cadmium\b"]),
    9: dict(en="Sodium perborate", aliases=[]),
    10: dict(en="Chloroform", aliases=[]),
    11: dict(en="Progrenolone acetate", aliases=["Pregnenolone Acetate"]),
    12: dict(en="Dichlorophene", aliases=["Dichlorophen"]),
    13: dict(
        en="Mercury and its compounds",
        aliases=["Mercury", "Thimerosal", "Phenylmercuric Acetate", "Phenylmercuric Borate", "Phenylmercuric Nitrate"],
        patterns=[r"^mercur(y|ic|ous)\b", r"^水銀"],
    ),
    14: dict(en="Strontium compounds", aliases=[], patterns=[r"^strontium\b"]),
    15: dict(en="Sulfamide and its derivatives", aliases=[]),
    16: dict(en="Selenium compounds", aliases=["Selenium Sulfide"], patterns=[r"^selenium\b"]),
    17: dict(en="Nitrofuran type compounds", aliases=["Nitrofurazone", "Nitrofurantoin", "Furazolidone"]),
    18: dict(en="Hydroquinone monobenzylether", aliases=["Monobenzone", "Hydroquinone Monobenzyl Ether"]),
    19: dict(
        en="Halogenated salicylanilide",
        aliases=["Tribromsalan", "Dibromsalan", "Metabromsalan", "3,3',4',5-Tetrachlorosalicylanilide"],
    ),
    20: dict(en="Vitamin L1 and Vitamin L2", aliases=["Vitamin L1", "Vitamin L2"]),
    21: dict(en="Bithionol", aliases=[]),
    22: dict(en="Pilocalpine", aliases=["Pilocarpine"], patterns=[r"^pilocarpine\b"]),
    23: dict(en="Pyrogallol", aliases=[]),
    24: dict(
        en="Inorganic fluorine compounds",
        aliases=["Sodium Fluoride", "Stannous Fluoride", "Potassium Fluoride", "Ammonium Fluoride", "Sodium Monofluorophosphate"],
    ),
    25: dict(en="Pregnanediol", aliases=[]),
    26: dict(
        en="Local anesthetics such as procaine",
        aliases=["Procaine", "Procaine HCl", "Lidocaine", "Lidocaine HCl", "Benzocaine", "Tetracaine", "Dibucaine"],
    ),
    27: dict(en="Hexachlorophen", aliases=["Hexachlorophene"]),
    28: dict(en="Boric acid", aliases=[]),
    29: dict(en="Formalin", aliases=["Formaldehyde", "ホルムアルデヒド"]),
    30: dict(en="Methyl alcohol", aliases=["Methanol", "メタノール"]),
}
# Japanese names for Appendix 1 come from the database text, by number.

# ---------------------------------------------------------------------------
# Appendix 2-4 rows, in the order of the official tables. "en" is the provisional English
# name exactly as printed; "inci" are curated label names.
# ---------------------------------------------------------------------------
APP2_1 = [
    ("Aluminum chlorhydroxy allantoinate", ["Alcloxa"]),
    ("Cantharides tincture, ginger tincture or capsicum tincture", ["Cantharides Tincture", "Ginger Tincture", "Capsicum Tincture"]),
    ("Phenyl salicylate", []),
    ("Polyoxyethylene laurylether (8-10E.O.)", ["Laureth-8", "Laureth-9", "Laureth-10"]),
]
APP2_3 = [
    ("Jujube Extract", ["Zizyphus Jujuba Fruit Extract"]),
    ("Thioctic acid", []),
    ("Ubidecarenone", ["Ubiquinone", "Coenzyme Q10"]),
]
APP3_1 = [
    ("Benzoic acid", []),
    ("Benzoate", ["Sodium Benzoate", "Potassium Benzoate", "Calcium Benzoate", "Magnesium Benzoate", "Ammonium Benzoate"]),
    ("Alkyldiaminoethylglycine hydrochloride", []),
    ("Photosensitizing dyes", ["Quaternium-45", "Quaternium-51", "Quaternium-73"]),
    ("Chlorcresol", ["Chlorocresol", "p-Chloro-m-Cresol"]),
    ("Chlorobutanol", []),
    ("Salicylic acid", []),
    ("Salicylate", ["Sodium Salicylate", "Potassium Salicylate", "Calcium Salicylate", "Magnesium Salicylate", "MEA-Salicylate", "TEA-Salicylate"]),
    ("Sorbic acid and sorbate", ["Sorbic Acid", "Potassium Sorbate", "Sodium Sorbate", "Calcium Sorbate"]),
    ("Dehydroacetic acid and dehydroacetate", ["Dehydroacetic Acid", "Sodium Dehydroacetate"]),
    ("Trichlorohydroxydiphenylether (Triclosan)", ["Triclosan"]),
    (
        "p-Oxybenzoic acid esters and their sodium salts",
        [
            "Methylparaben", "Ethylparaben", "Propylparaben", "Butylparaben", "Isopropylparaben",
            "Isobutylparaben", "Benzylparaben", "Sodium Methylparaben", "Sodium Ethylparaben",
            "Sodium Propylparaben", "Sodium Butylparaben", "Sodium Isobutylparaben",
        ],
    ),
    ("Phenoxyethanol", []),
    ("Phenol", []),
    ("Sodium lauryldiaminoethylglycine", ["Sodium Lauryldiaminoethylglycinate"]),
    ("Resorcin", ["Resorcinol"]),
]
APP3_2 = [
    ("Zinc, ammonia and silver substituted zeolite", []),
    ("Pantothenyl ethylether benzoate", []),
    ("Isopropylmethylphenol", ["o-Cymen-5-ol"]),
    ("Cetylpyridinium chloride", []),
    ("Benzalkonium chloride", []),
    ("Benzethonium chloride", []),
    ("Chlorhexidine hydrochloride", ["Chlorhexidine Dihydrochloride"]),
    ("o-Phenyl phenol", ["o-Phenylphenol"]),
    ("Sodium o-phenylphenate", []),
    ("Silver-Copper Zeolite", []),
    ("Chlorhexidine gluconate", ["Chlorhexidine Digluconate"]),
    ("Cresol", []),
    ("Chloramine T", []),
    ("Chlorxylenol", ["Chloroxylenol"]),
    ("Chlorphenesin", []),
    ("Chlorhexidine", []),
    ("1,3-Dimethylol-5, 5-dimethylhydantoin", ["DMDM Hydantoin"]),
    ("Alkylisoquinolinium bromide", ["Laurylisoquinolinium Bromide"]),
    ("Thianthol", []),
    ("Thymol", []),
    ("Trichlorocarbanilide", ["Triclocarban"]),
    ("p-Chlorphenol", ["p-Chlorophenol"]),
    ("Halocarban", ["Cloflucarban"]),
    ("Hinokitiol", []),
    ("Zinc pyrithione", []),
    ("Piroctone olamine", []),
    ("Iodopropynyl butylcarbamate", []),
    ("Polyaminopropyl biguanide", []),
    ("Methyl isothiazolinone", ["Methylisothiazolinone"]),
    ("Methylchloro isothiazolinone and methyl isothiazolinone solution", ["Methylchloroisothiazolinone", "Methylchloroisothiazolinone/Methylisothiazolinone"]),
    ("N,N”-Methylenebis[N’-(3-hydroxymethyl-2,5-dioxo-4-imidazolidinyl)urea]", ["Imidazolidinyl Urea"]),
    ("p-Dimethylaminostyryl heptyl methyl thiazolium iodide", []),
]
APP4_1 = [
    ("Homomenthyl salicylate", ["Homosalate"]),
    ("2-Cyano-3,3-diphenyl prop-2-enoic acid 2-ethylhexyl ester (octocrylene)", ["Octocrylene"]),
    ("Glyceryl mono-2-ethylhexanoate di-p-methoxycinnamate", ["Glyceryl Ethylhexanoate Dimethoxycinnamate"]),
    ("Tris-Biphenyl Triazine", []),
    ("p-Aminobenzoic acid and its esters", ["PABA", "Ethyl PABA", "Glyceryl PABA"]),
    ("4-tert-Butyl-4’-methoxy dibenzoylmethane", ["Butyl Methoxydibenzoylmethane", "Avobenzone"]),
]
APP4_2 = [
    ("4- (2-β-glucopyranosiloxy) propoxy-2-hydroxybenzophenone", []),
    ("Octyl salicylate", ["Ethylhexyl Salicylate", "Octisalate"]),
    ("Methyl-2, 5-diisopropylcinnamate", ["Methyl Diisopropyl Cinnamate"]),
    ("2-[4-(diethylamino)-2-hydroxybenzyl] benzoic acid hexylester", ["Diethylamino Hydroxybenzoyl Hexyl Benzoate"]),
    ("Cinoxate", []),
    ("Dihydroxydimethoxybenzophenone", ["Benzophenone-6"]),
    ("Sodium dihydroxydimethoxybenzophenone disulfonate", ["Benzophenone-9"]),
    ("Dihydroxybenzophenone", ["Benzophenone-1"]),
    ("Dimethicodiethyl-benzal malonate", ["Polysilicone-15"]),
    ("1- (3, 4-dimethoxyphenyl)-4, 4-dimethyl-1, 3-pentanedione", []),
    ("Dimethoxybenzylidenedioxo-imidazolidine 2-ethylhexyl propionate", ["Ethylhexyl Dimethoxybenzylidene Dioxoimidazolidine Propionate"]),
    ("Tetrahydroxybenzophenone", ["Benzophenone-2"]),
    ("Terephthalylidene dicamphor sulfonic acid", []),
    ("2,4,6-Tris [4-(2-ethylhexyloxycarbonyl) anilino] -1,3,5-triazine", ["Ethylhexyl Triazone"]),
    ("Methylbis(trimethylsiloxy)silyl isopentyl trimethoxycinnamonate", []),
    ("Drometrizole trisiloxane", []),
    ("Amyl p-dimethylaminobenzoate", ["Amyl Dimethyl PABA"]),
    ("2-Ethylhexyl p-dimethylaminobenzoate", ["Ethylhexyl Dimethyl PABA", "Padimate O"]),
    ("Isopropyl p-methoxycinnamate and diisopropyl cinnamate ester mixture", []),
    ("2-Ethylhexyl p-methoxycinnamate", ["Ethylhexyl Methoxycinnamate", "Octinoxate", "Octyl Methoxycinnamate"]),
    (
        "2,4-Bis-[{4-(2-ethylhexyloxy)-2-hydroxy}-phenyl]-6-(4-methoxyphenyl)-1,3,5-triazine",
        ["Bis-Ethylhexyloxyphenol Methoxyphenyl Triazine", "Bemotrizinol"],
    ),
    ("2-Hydroxy-4-methoxybenzophenone", ["Benzophenone-3", "Oxybenzone"]),
    ("Hydroxymethoxybenzophenone sulfonate and its trihydrate", ["Benzophenone-4", "Sulisobenzone"]),
    ("Sodium hydroxymethoxybenzophenone sulfonate", ["Benzophenone-5"]),
    ("Phenylbenzimidazole sulfonic acid", ["Ensulizole"]),
    ("Ferulic acid", []),
    ("2,2’-methylenebis(6-(2H-benzotriazole-2-yl)-4-(1,1,3,3-tetramethylbutyl)phenol", ["Methylene Bis-Benzotriazolyl Tetramethylbutylphenol", "Bisoctrizole"]),
    ("2-Methylphenyl 4-methoxycinnamate", []),
]


def db_text() -> str:
    parts = []
    for n in (1, 2):
        t = (SRC / f"standards-ja-db-p{n}.html").read_text(encoding="utf-8")
        parts.append(t)
    return "\n".join(parts)


def db_tables():
    """Return the 7 data tables as lists of rows of cell texts (blank cells kept)."""
    tables = []
    for n in (1, 2):
        t = (SRC / f"standards-ja-db-p{n}.html").read_text(encoding="utf-8")
        for tb in re.findall(r"<table.*?</table>", t, flags=re.S | re.I):
            rows = []
            for r in re.findall(r"<tr.*?</tr>", tb, flags=re.S | re.I):
                cells = re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", r, flags=re.S | re.I)
                rows.append([nfkc(html.unescape(re.sub(r"<[^>]+>", "", c))) for c in cells])
            tables.append(rows)
    return tables


def plain_db_text() -> str:
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", "", db_text(), flags=re.S)
    t = re.sub(r"<[^>]+>", "\n", t)
    return nfkc(html.unescape(t))


def ja_name(cell: str) -> str:
    return re.sub(r"\(注\d\)$", "", cell).strip()


def amount(cell: str):
    """'1.0g' / '合計量として1.0' / '10(注3)' -> 1.0 ; '○' -> 100 ; '' -> None ; '配合不可' -> 0"""
    c = re.sub(r"\(注\d\)", "", cell).strip()
    if c == "":
        return None
    if c.startswith("○"):
        return 100.0
    if "配合不可" in c:
        return 0.0
    m = re.search(r"(\d+(?:\.\d+)?)", c)
    return float(m.group(1)) if m else None


def card(cid, target, ja, aliases, status, citation, text, url, split_curated=False, **extra):
    """split_curated: names not printed in the saved sources go to CURATED[cid], not inline."""
    names = sorted(
        # Official Japanese names use "―" where labels use a hyphen: keep both spellings.
        {x for a in [ja, *aliases] if a for x in (a, a.replace("―", "-")) if x.lower() != target.lower()},
        key=str.lower,
    )
    if split_curated:
        assert in_source(target), (cid, target)
        curated = [n for n in names if not in_source(n) and n not in NOT_IN_COSING]
        dropped = [n for n in names if not in_source(n) and n in NOT_IN_COSING]
        if curated:
            CURATED[cid] = curated
        if dropped:
            DROPPED[cid] = dropped
        names = [n for n in names if in_source(n)]
    c = {
        "id": cid,
        "markets": ["JP_MHLW"],
        "kind": "INGREDIENT",
        "target": target,
        "aliases": names,
        "ruleStatus": status,
        "citation": citation,
        "text": text,
        "sourceUrl": url,
        "lastVerified": VERIFIED,
        "sourceQuotes": [ja] if ja else [],
    }
    c.update({k: v for k, v in extra.items() if v})
    return c


def three_col(row):
    """Rows of the 3-column tables -> limits/productTypes/excludedFields."""
    rinse, leave, mucosa = (amount(x) for x in row[1:4])
    limits, types, excluded = [], [], []
    if rinse is not None:
        limits.append({"appliesTo": "RINSE_OFF", "maxPct": rinse})
    if leave is not None:
        limits.append({"appliesTo": "LEAVE_ON", "maxPct": leave})
    if rinse is None and leave is not None:
        types = ["LEAVE_ON"]
    if leave is None and rinse is not None:
        types = ["RINSE_OFF"]
    if mucosa is None:
        excluded = list(MUCOSA)
    elif mucosa < 100:
        limits += [{"whenCategory": c, "maxPct": mucosa} for c in MUCOSA]
    return limits, types, excluded


def describe3(row):
    lab = ["rinse-off (not on mucosa)", "leave-on (not on mucosa)", "products that may touch mucosa"]
    out = []
    for name, v in zip(lab, (amount(x) for x in row[1:4])):
        out.append(f"{name}: " + ("prohibited" if v is None else "no limit" if v == 100 else f"{v:g} g/100 g"))
    return "; ".join(out)


def build_standards():
    tables = db_tables()
    assert len(tables) == 7, len(tables)
    # Header rows: 2-column tables have 2 (widths + 成分名); 3-column tables have 3.
    t21, t22, t31, t41 = (tables[i][2:] for i in (0, 1, 3, 5))
    t23, t32, t42 = (tables[i][3:] for i in (2, 4, 6))
    # Table cells wrap around the amount column; drop amount-only lines before matching names.
    en_lines = (SRC / "standards-en.raw.txt").read_text().splitlines()
    en_text = nfkc(" ".join(l for l in en_lines if not re.fullmatch(r"[\d.○\s]*(g)?( as total)?\s*(\(\*\d\))?\s*", l)))
    en_key = loose(en_text)
    ja_text = plain_db_text()
    cards, review = [], []

    # Appendix 1 (numbered in the source).
    for n, spec in APP1.items():
        # Start at the Appendix 1 heading, not at the first mention of 別表第1 in section 2
        # (that read section headings 3-5 as entries 3-5).
        m = re.search(rf"(?:^| ){n} (.+?)(?= {n + 1} | 別表第2)", ja_text[ja_text.index("別表第1 (") :])
        ja = m.group(1).strip()
        en = spec["en"]
        assert loose(en) in en_key, en
        # The label name is the target when the saved sources print it; otherwise the printed
        # English name is, and the label name becomes a curated alias.
        lead = spec["aliases"][0] if spec["aliases"] and n in (1, 5, 11, 12, 18, 22, 27, 29, 30) else None
        target = lead if lead and in_source(lead) else en
        if lead and target != lead:
            TARGET_SWAPS[f"jp-std-1-{n}"] = f"{lead} -> {en}"
        text = (
            f"{en} must not be used in cosmetics in Japan (Standards for Cosmetics, Appendix 1 #{n}; "
            f"Japanese: {ja})."
        )
        if spec.get("no_match"):
            text += " This is a class with no single label name; check ingredients by hand."
        c = card(
            f"jp-std-1-{n}",
            target,
            ja,
            [en, *spec["aliases"]] if target != en else spec["aliases"],
            "BANNED",
            f"{STD} Appendix 1/{n}",
            text,
            STD_URL,
            split_curated=True,
            namePatterns=spec.get("patterns", []),
        )
        cards.append(c)
        if spec["aliases"] or spec.get("patterns"):
            label = f"#{n} {en}" + (f" (+ patterns {spec['patterns']})" if spec.get("patterns") else "")
            review.append(("1", label, f"jp-std-1-{n}", [x for x in spec["aliases"] if x not in DROPPED.get(f"jp-std-1-{n}", [])]))

    def quotes_for(row, header):
        """The name cell, the whole table row (name and amount cells, as printed), and the
        column header when the amount cells carry no unit of their own."""
        q = [ja_name(row[0]), " ".join(x for x in row if x.strip())]
        return q + ([header] if header else [])

    def single(rows, specs, part, header=None):
        assert len(rows) == len(specs), (part, len(rows), len(specs))
        for i, (row, (en, inci)) in enumerate(zip(rows, specs), start=1):
            ja = ja_name(row[0])
            assert loose(en) in en_key, en
            v = amount(row[1])
            total = "as total " if "合計量" in row[1] else ""
            cards.append(
                card(
                    f"jp-std-{part}-{i}",
                    en,
                    ja,
                    inci,
                    "RESTRICTED",
                    f"{STD} Appendix {part}: {en}",
                    f"{en} is limited to {v:g} g per 100 g {total}in all cosmetics in Japan (Standards for Cosmetics, Appendix {part}; Japanese: {ja}).",
                    STD_URL2 if part.startswith("4") else STD_URL,
                    split_curated=True,
                    limits=[{"maxPct": v}],
                )
            )
            cards[-1]["sourceQuotes"] = quotes_for(row, header)
            if inci:
                review.append((part, en, f"jp-std-{part}-{i}", [x for x in inci if x not in DROPPED.get(f"jp-std-{part}-{i}", [])]))

    def triple(rows, specs, part, notes, header=HEADER_G):
        assert len(rows) == len(specs), (part, len(rows), len(specs))
        for i, (row, (en, inci)) in enumerate(zip(rows, specs), start=1):
            ja = ja_name(row[0])
            assert loose(en) in en_key, en
            limits, types, excluded = three_col(row)
            text = f"{en} (Japanese: {ja}) is limited by product type in Japan (Standards for Cosmetics, Appendix {part}): {describe3(row)}."
            note = notes.get(en)
            if note:
                text += " " + note
            cards.append(
                card(
                    f"jp-std-{part}-{i}",
                    en,
                    ja,
                    inci,
                    "RESTRICTED",
                    f"{STD} Appendix {part}: {en}",
                    text,
                    STD_URL2 if part.startswith("4") else STD_URL,
                    split_curated=True,
                    limits=limits,
                    productTypes=types,
                    excludedFields=excluded,
                )
            )
            cards[-1]["sourceQuotes"] = quotes_for(row, header)
            if inci:
                review.append((part, en, f"jp-std-{part}-{i}", [x for x in inci if x not in DROPPED.get(f"jp-std-{part}-{i}", [])]))

    # Appendix 2-1 cells print the unit ("1.0g"); 3-1 and 4-1 give it in the column header.
    assert tables[0][1][1] == "100g中の最大配合量" and all(r[1].endswith("g") for r in t21)
    assert all(tables[i][1][1] == HEADER_G for i in (2, 3, 4, 5, 6))
    single(t21, APP2_1, "2-1")
    single(t31, APP3_1, "3-1", HEADER_G)
    single(t41, APP4_1, "4-1", HEADER_G)
    triple(t23, APP2_3, "2-3", {"Jujube Extract": "Means extract of Japanese Pharmacopoeia jujube with 30% ethanol."})
    triple(
        t32,
        APP3_2,
        "3-2",
        {
            "Thymol": "On mucosa: oral-cavity products only.",
            "Iodopropynyl butylcarbamate": "Must not be used in aerosols.",
            "Methylchloro isothiazolinone and methyl isothiazolinone solution": "Means the aqueous solution with 1.0-1.3% MCI and 0.30-0.42% MIT.",
        },
    )
    triple(t42, APP4_2, "4-2", {"Hydroxymethoxybenzophenone sulfonate and its trihydrate": "Calculated as total hydroxymethoxybenzophenone sulfonate."})

    # Appendix 2-2: conditions by product type or purpose, written per row of the official table.
    ja22 = {ja_name(r[0]): r for r in t22}
    # Rows with an empty amount cell are the product-type headings the following rows fall under.
    under22, heading = [], None
    for r in t22:
        if r[1].strip() == "":
            heading = r[0]
        else:
            under22.append((heading, r))

    def q(ja):
        assert ja in ja22, ja
        return ja

    def quotes22(ja):
        """The name cell, then for each row of this ingredient its heading and its row as printed."""
        out = [ja]
        for h, r in under22:
            if ja_name(r[0]) == ja:
                out += [h, " ".join(x for x in r if x.strip())]
        return out

    def c22(i, en, inci, text, **extra):
        cid = f"jp-std-2-2-{i}"
        ja = extra.pop("ja")
        status = extra.pop("status", "RESTRICTED")
        assert loose(en) in en_key, en
        cards.append(card(cid, en, ja, inci, status, f"{STD} Appendix 2-2: {en}", text + f" (Standards for Cosmetics, Appendix 2-2; Japanese: {ja}).", STD_URL, split_curated=True, **extra))
        cards[-1]["sourceQuotes"] = quotes22(ja)
        if inci:
            review.append(("2-2", en, cid, [x for x in inci if x not in DROPPED.get(cid, [])]))

    c22(1, "Zirconium", [], "Zirconium must not be used in aerosol products in Japan", ja=q("ジルコニウム"), status="BANNED",
        condition="Aerosols (エアゾール剤): zirconium - prohibited (配合不可)", namePatterns=[r"^(aluminum )?zirconium\b(?!.*lake)"])
    c22(2, "Thiram", [], "Thiram is limited to 0.50 g/100 g in rinse-off products (soap, shampoo) and 0.30 g/100 g in other cosmetics in Japan",
        ja=q("チラム"), limits=[{"appliesTo": "RINSE_OFF", "maxPct": 0.5}, {"appliesTo": "LEAVE_ON", "maxPct": 0.3}])
    c22(3, "Undecylenic acid monoethanolamide", ["Undecylenamide MEA"], "Undecylenic acid monoethanolamide is prohibited in cosmetics other than those washed away immediately (soap, shampoo) in Japan",
        ja=q("ウンデシレン酸モノエタノールアミド"), productTypes=["RINSE_OFF"])
    c22(4, "Zinc p-phenolsulfonate", ["Zinc Phenolsulfonate"], "Zinc p-phenolsulfonate is limited to 2.0 g/100 g in cosmetics other than those washed away immediately in Japan",
        ja=q("パラフェノールスルホン酸亜鉛"), limits=[{"appliesTo": "LEAVE_ON", "maxPct": 2.0}, {"appliesTo": "RINSE_OFF", "maxPct": 100}])
    c22(5, "2-(2-Hydroxy-5-methylphenyl) benzotriazole", ["Drometrizole"], "2-(2-Hydroxy-5-methylphenyl)benzotriazole is limited to 7.0 g/100 g in cosmetics other than those washed away immediately in Japan",
        ja=q([k for k in ja22 if "ベンゾトリアゾール" in k][0]),
        limits=[{"appliesTo": "LEAVE_ON", "maxPct": 7.0}, {"appliesTo": "RINSE_OFF", "maxPct": 100}])
    c22(6, "Sodium lauroyl sarcosinate", [], "Sodium lauroyl sarcosinate is prohibited in cosmetics other than those washed away immediately, and limited to 0.50 g/100 g in toothpaste, in Japan",
        ja=q("ラウロイルサルコシンナトリウム"), productTypes=["RINSE_OFF"], limits=[{"whenCategory": "ORAL_HYGIENE", "maxPct": 0.5}])
    c22(7, "Cysteamine Hydrochloride", ["Cysteamine HCl"], "Cysteamine hydrochloride is allowed only in rinse-off hair setting products used only on hair, up to 8.63 g/100 g, in Japan",
        ja=q("システアミン塩酸塩"), productTypes=["RINSE_OFF"], fields=["HAIR_CARE"], limits=[{"maxPct": 8.63}])
    c22(8, "Estradiol, estrone and ethinylestradiol", ["Estradiol", "Estrone", "Ethinylestradiol"],
        "Estradiol, estrone and ethinylestradiol are limited to 20000 IU in total per 100 g in products for the head, mucosa or mouth and in alcohol-containing products, and 50000 IU otherwise, in Japan; the limit is in international units, so check it by hand",
        ja=q("エストラジオール、エストロン又はエチニルエストラジオール"))
    c22(9, "Aminoether type antihistamines", ["Diphenhydramine", "Diphenhydramine HCl"],
        "Aminoether-type antihistamines (such as diphenhydramine) are allowed only in cosmetics used only on the head, up to 0.010 g/100 g, in Japan",
        ja=q("アミノエーテル型の抗ヒスタミン剤"), fields=["HAIR_CARE"], limits=[{"maxPct": 0.01}])
    c22(10, "Diethylene glycol", [], "Diethylene glycol must not be used in toothpaste in Japan", ja=q("ジエチレングリコール"),
        status="ALLOWED", excludedFields=["ORAL_HYGIENE"])
    c22(11, "Sodium pyroborate", ["Sodium Borate", "Borax"],
        "Sodium pyroborate (borax) is allowed only to emulsify beeswax or white beeswax, up to 0.76 g/100 g and no more than half the beeswax, in Japan",
        ja=q("ホウ砂"), limits=[{"maxPct": 0.76}])

    return cards, review


# ---------------------------------------------------------------------------
# Tar colors (Ordinance Art.3): Part 1 and 2 in all cosmetics, Part 3 only in cosmetics not
# used on mucosa; Red 219 and Yellow 204 only in hair and nail cosmetics (Standards §4).
# ---------------------------------------------------------------------------
HUES = {"赤色": ["Red"], "黄色": ["Yellow"], "だいだい色": ["Orange"], "緑色": ["Green"], "青色": ["Blue"],
        "褐色": ["Brown"], "紫色": ["Purple", "Violet"], "黒色": ["Black"]}
HUE_SHORT = {"赤色": "赤", "黄色": "黄", "だいだい色": "橙", "緑色": "緑", "青色": "青", "褐色": "褐", "紫色": "紫", "黒色": "黒"}
LAKE_JA = {"アルミニウムレーキ": "Aluminum Lake", "バリウムレーキ": "Barium Lake", "ジルコニウムレーキ": "Zirconium Lake"}


def color_names(hue, num, sub):
    """All label spellings of one tar color, e.g. 赤色104号の(1) / Red 104 (1)."""
    en, out = HUES[hue], []
    s_ja = f"の({sub})" if sub else ""
    s_en = [f" ({sub})", f"({sub})", f"-{sub}"] if sub else [""]
    out += [f"{hue}{num}号{s_ja}", f"{HUE_SHORT[hue]}{num}{s_ja}", f"{HUE_SHORT[hue]}{num}" + (f"({sub})" if sub else "")]
    for e in en:
        for s in s_en:
            out += [f"{e} {num}{s}", f"{e} No.{num}{s}", f"{e} No. {num}{s}"]
    return out


def build_tar():
    root = ET.parse(SRC / "tar-colors-ordinance.xml").getroot()
    txt = lambda e: nfkc("".join(e.itertext()))
    a3 = [a for a in root.iter("Article") if "化粧品用タール色素" in txt(a)][0]
    quote_art3 = "粘膜に使用されることがない化粧品 別表第一部、第二部及び第三部に規定するタール色素"
    assert quote_art3 in txt(a3)
    appx = list(root.iter("AppdxTable"))[0]
    items = appx.findall("Item")
    cards, colors = [], {}
    for part_no, item in zip((1, 2, 3), items[1:4]):
        listing = txt(item.findall("Subitem1")[0])
        assert listing.startswith("品目")
        entries = re.findall(r"(\d+) (.+?)(?= \d+ |$)", listing[len("品目") :].strip())
        for num, body in entries:
            num = int(num)
            m = re.match(r"(赤色|黄色|だいだい色|緑色|青色|褐色|紫色|黒色)(\d+)号(?:の\((\d)\))?\(別名(.+)\)$", body)
            if m:
                hue, cnum, sub, alias = m.groups()
                am = re.match(r"(.+?)\((.+)\)$", alias)
                alias_ja, alias_en = (am.group(1), am.group(2)) if am else (alias, "")
                names = color_names(hue, cnum, sub)
                key = (hue, cnum, sub)
                colors[(part_no, num)] = key
                en_name = f"{HUES[hue][0]} No.{cnum}" + (f" ({sub})" if sub else "")
                hair_nail = (hue, cnum) in (("赤色", "219"), ("黄色", "204"))
                text = f"{en_name} ({body}) is a permitted tar color in Japan (Tar Color Ordinance Art.3, Part {part_no} item {num})."
                extra = {}
                if part_no == 3:
                    text += " Part 3 colors may be used only in cosmetics not used on mucosa."
                    extra["excludedFields"] = list(MUCOSA)
                if hair_nail:
                    text += " Red No.219 and Yellow No.204 may be used only in cosmetics for hair and nails (Standards for Cosmetics §4)."
                    extra["fields"] = list(HAIR_NAIL)
                cards.append(card(f"jp-tar-{part_no}-{num}", en_name, names[0], [*names[1:], alias_ja, alias_en],
                                  "ALLOWED", f"{TAR} Part {part_no}/{num}", text, TAR_URL, **extra))
                continue
            # Lake items: "1から11までに掲げるもののアルミニウムレーキ"
            lm = re.match(r"(.+?)に掲げるもの(?:並びに第一部の品目の(.+?)に掲げるもの)?の(アルミニウムレーキ|バリウムレーキ|ジルコニウムレーキ)$", body)
            assert lm, body
            own, part1, lake = lm.groups()
            if own.startswith("第") is False and "並びに" in own:
                own, part1 = own.split("並びに第一部の品目の")
            refs = [(part_no, n) for n in expand(own)] + [(1, n) for n in expand(part1 or "")]
            names = []
            for ref in refs:
                hue, cnum, sub = colors[ref]
                for base in color_names(hue, cnum, sub):
                    names.append(base + (lake if not base[0].isascii() else " " + LAKE_JA[lake]))
            en_lake = LAKE_JA[lake]
            text = f"{en_lake}s of the listed colors are permitted tar colors in Japan (Tar Color Ordinance Art.3, Part {part_no} item {num}: {body})."
            extra = {}
            if part_no == 3:
                text += " Part 3 colors may be used only in cosmetics not used on mucosa."
                extra["excludedFields"] = list(MUCOSA)
            extra["sourceQuotes"] = [body]
            # Target: the item as printed (the Ordinance names lakes only by item number).
            cards.append(card(f"jp-tar-{part_no}-{num}", body, None, names,
                              "ALLOWED", f"{TAR} Part {part_no}/{num}", text, TAR_URL, **extra))
    return cards


def expand(spec: str):
    """'1から11まで' / '19、21から24まで、28' / '4、7、8及び10' -> numbers."""
    out = []
    for part in re.split(r"、|及び|並びに", spec):
        part = part.strip()
        if not part:
            continue
        m = re.match(r"(\d+)から(\d+)まで$", part)
        if m:
            out += list(range(int(m.group(1)), int(m.group(2)) + 1))
        else:
            out.append(int(part))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    std, review = build_standards()
    tar = build_tar()
    (OUT / "standards.json").write_text(json.dumps(std, ensure_ascii=False, indent=2) + "\n")
    (OUT / "tar-colors.json").write_text(json.dumps(tar, ensure_ascii=False, indent=2) + "\n")
    curated = {"_about": CURATED_ABOUT, **CURATED}
    (OUT / "curated-aliases.json").write_text(json.dumps(curated, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# Japan rule cards: review list (step 3.1)",
        "",
        "Statuses and limits come from the Standards for Cosmetics and the Tar Color Ordinance.",
        "Interpretive choices:",
        "",
        "- Mucosa column (\"cosmetics that may be used on mucosa\") is applied to LIP_PRODUCT, EYE_PRODUCT, ORAL_HYGIENE.",
        "- \"○\" (no upper limit) is stored as a 100% cap; a blank cell means prohibited for that product type.",
        "- Tar colors not in the Ordinance (names like \"Red 299\" or \"赤色299号\") FAIL; US-style names (Red 6, Red 7, Red 27, Yellow 5) are read with Japanese numbering.",
        "- Zirconium in aerosols: WARN (the checker has no aerosol product type).",
        "",
        "Rule contract (2026-12-18):",
        "",
        "- Quotes: each Standards card quotes the Japanese name cell and its table row as printed in the MHLW database text (name and amount cells), plus the column header \"100g中の最大配合量(g)\" where the amount cells carry no unit (Appendix 2-3, 3, 4). Appendix 2-2 cards also quote the product-type heading each row falls under.",
        "- Names: a curated label name printed in the saved sources stays inline; any other goes to curated-aliases.json, verified by scripts/verify_japan_curated.py as an exact EU CosIng INCI name (no CAS: the Japanese tables give none). Names marked INN are the INN CosIng gives for the record instead (e.g. Monobenzone on EU Annex II/178). Names in neither were dropped (listed below).",
        "- Tar colors: US-style names (\"Red 202\", \"Red No. 104 (1)\"), short display names (赤202) and lake names pass the contract through the nameForms in src/lib/evals/contract/markets/japan.ts (approved reading, 2026-12-18).",
        "- LIMIT_IN_QUOTE is still open for standards.json: in Appendix 2-3, 3 and 4 the unit is only in the column header; the amount cells are bare numbers (e.g. row \"安息香酸 0.2\" under header \"100g中の最大配合量(g)\").",
        "",
        "Data corrections from the quotes (2026-12-18): Appendix 1 #3, #4 and #5 had been given the section 3-5 text of the Standards as their Japanese name (the parser started at the first mention of 別表第1). Fixed; status and citations unchanged:",
        "",
        "- jp-std-1-3: Japanese name -> エストラジオール、エストロン又はエチニルエストラジオール以外のホルモン及びその誘導体",
        "- jp-std-1-4: Japanese name -> 塩化ビニルモノマー",
        "- jp-std-1-5: Japanese name -> 塩化メチレン",
        "",
        "Targets that were curated names not printed in the sources now use the printed English name; the label name is a curated alias: "
        + ", ".join(f"{k} {v}" for k, v in TARGET_SWAPS.items()) + ". Lake cards (jp-tar-1-12, 2-48 to 2-50, 3-26, 3-27) now use the printed item as target.",
        "",
        "Dropped (not printed in the sources, not an exact CosIng INCI or INN name): "
        + "; ".join(f"{k}: {', '.join(v)}" for k, v in DROPPED.items()) + ".",
        "",
        "Curated names per entry (inline = printed in the saved sources; curated = curated-aliases.json):",
        "",
        "| Appendix | Entry | Inline | Curated (CosIng) |",
        "|---|---|---|---|",
    ]
    by_id = {c["id"]: c for c in std}
    rows = []
    for a, e, cid, names in review:
        inline = [n for n in names if n in by_id[cid]["aliases"] or n == by_id[cid]["target"]]
        cur = [n + (" (INN)" if n in INN_MATCHED else "") for n in CURATED.get(cid, []) if n in names]
        rows.append(f"| {a} | {e} | {', '.join(inline)} | {', '.join(cur)} |")
    lines += rows
    (OUT / "review.md").write_text("\n".join(lines) + "\n")
    print(f"standards: {len(std)} cards; tar colors: {len(tar)} cards; review rows: {len(review)}")


if __name__ == "__main__":
    main()
