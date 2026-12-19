#!/usr/bin/env python3
"""Build Taiwan (TW_TFDA) prohibited-ingredient rule cards.

Source (saved under data/sources/taiwan/):
  prohibited-2024.pdf          化粧品禁止使用成分表 as amended by MOHW notice 衛授食字第1131601051號
                               (2024-03-21; human-cell entry in force at once, other amendments
                               from 2025-01-01). Entries 1–659: name (English, some with Chinese
                               provisos) and CAS No.
  prohibited-2024-notice.pdf   the notice itself.

Rules (see data/rules/taiwan/review.md):
  * Names are the list's own English text: the whole name, ";"-separated synonyms, English
    parentheticals, the base name of "X and its salts/compounds" entries, [n] sub-entries, and
    Chinese names in parentheses. Further English names only through the CAS bridge to the
    ASEAN and China cards (official lists), as for Korea.
  * A Chinese proviso that carves out a use (除外, 不在此限, 規定, a permitted level) makes the
    ban conditional (WARN). "不得使用於染髮用途化粧品" (not in hair dye cosmetics) is conditional
    too, as the ASEAN hair-dye bans are.
  * A proviso that only caps unavoidable trace residue (殘留, 不得檢出) keeps the ban: the
    substance may not be added; the residue limit goes in the text.
  * Entry 646 (bovine/ovine material from BSE countries) is a sourcing rule with no
    ingredient name; it is listed as not covered instead of becoming a card.

Run: python3 -I scripts/ingest_taiwan_prohibited.py
"""
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from taiwan_pdf_tables import BRIDGE_SOURCES, TAIWAN_SOURCES, SourceNames, printed_aliases, read_rows  # noqa: E402

SRC = ROOT / "data/sources/taiwan"
OUT = ROOT / "data/rules/taiwan"
CITE = "Taiwan TFDA Prohibited List"
URL = "https://www.fda.gov.tw/TC/siteListContent.aspx?id=46365"
VERIFIED = "2026-12-18"
CAS_RE = re.compile(r"\b\d{2,7}-\d{2}-\d\b")
CJK = re.compile(r"[㐀-鿿]")
PAREN = re.compile(r"[(（]((?:[^()（）]|[(（][^()（）]*[)）])*)[)）]")
CARVE_OUT = re.compile(r"除外|不在此限|另有規定|應參考|不得超過0\.03%")
RESIDUE = re.compile(r"殘留|不得檢出|殘留限量")
HAIR_DYE = "不得使用於染髮用途化粧品"
SKIP = {646: "sourcing rule (bovine/ovine material from BSE countries), no ingredient name"}

# Element and class entries: the class covers compounds named after the element.
ELEMENT = {
    1: [r"^mercury(?=\s|$)", r"^(phenyl)?mercuric(?=\s|$)"],
    20: [r"^antimony(?=\s|$)"],
    21: [r"^arsenic(?=\s|$)"],
    22: [r"^cadmium(?=\s|$)"],
    26: [r"^chrom(ium|ic)(?=\s|$)"],
    38: [r"^lead(?=\s|$)"],
    54: [r"^selenium(?=\s|$)"],
    55: [r"^strontium(?=\s|$)"],
    60: [r"^zirconium(?=\s|$)"],
    324: [r"^barium(?=\s|$)(?!\s+sulfate$)"],
    # Cells, tissues or products of human origin; synthetic "human" peptides are not of human origin.
    11: [r"^human\b(?!.*peptide)"],
}
# Plant and animal entries covering the whole organism (all parts and preparations).
SPECIES = {
    61: "aconitum napellus", 62: "adonis vernalis", 63: "ammi majus", 65: "apocynum cannabinum",
    67: "atropa belladonna", 70: "claviceps purpurea", 71: "colchicum autumnale", 72: "conium maculatum",
    74: "datura stramonium", 76: "hyoscyamus niger", 77: "cephaelis ipecacuanha", 78: "juniperus sabina",
    80: "lobelia inflata", 81: "physostigma venenosum", 83: "pilocarpus jaborandi", 85: "pyrethrum album",
    86: "schoenocaulon officinale", 87: "solanum nigrum", 90: "thevetia neriifolia", 91: "urginea scilla",
    228: "areca catechu", 229: "asarum blumei", 230: "brucea javanica", 231: "bufo melanostictus",
    232: "clematis chinensis", 233: "convallaria (majalis|keiskei)", 234: "coriaria sinica",
    235: "derris trifoliata", 237: "euphorbia lathyris", 238: "illicium lanceolatum", 239: "lycoris radiata",
    240: "nerium indicum", 241: "phytolacca acinosa", 242: "pinellia ternata", 243: "rhododendron molle",
    244: "sinapis alba", 313: "alocasia cucullata", 314: "amorphophallus (rivieri|konjac)",
    315: "alocasia (macrorrhiza|odora)", 316: "catharanthus roseus", 317: "cerbera manghas",
    319: "crotalaria sessiliflora", 320: "dioscorea hispida", 321: "gelsemium elegans",
    322: "stellera chamaejasme", 323: "anemone hupehensis", 395: "drosera peltata",
    396: "skimmia reevesiana", 397: "typhonium giganteum", 398: "sapium sebiferum",
    648: "rauwolfia serpentina", 650: "tripterygium wilfordii",
}
# Whole genus ("spp.", "species", or a genus name alone).
GENUS = {66: "aristolochia", 82: "phytolacca", 88: "strophanthus", 89: "strychnos", 92: "veratrum",
         236: "ephedra", 318: "ranunculus", 98: "hirudo"}
# Only one part or preparation is listed: the pattern needs that part.
PART = {
    64: ("anamirta cocculus", ["fruit"]), 69: ("chenopodium ambrosioides", ["oil"]),
    73: ("croton tiglium", ["oil"]), 79: ("laurus nobilis", ["seed", "oil"]),
    84: ("prunus laurocerasus", ["water"]), 310: ("lippia citriodora", ["oil"]),
    311: ("saussurea lappa", ["root", "oil"]), 312: ("ficus carica", ["leaf", "absolute"]),
    647: ("inula helenium", ["oil"]),
}
# English parentheticals that describe parts, references or taxonomy, not names.
NOT_A_NAME = re.compile(
    r"^(INNM?|ISO|Lour\.?|e\.g\..*|.*\b(leaves|roots?|fruit|seeds?|oil|powder|galenical|preparations|water|stabilized)\b.*"
    r"|.*aceae\)?\.?|L\.?|\[?\d\]?|.*\bas Inorganic compounds\b.*)$",
    re.I,
)
GROUP = re.compile(r"\b(its|their)\b.*\b(salts?|compounds|esters?|derivatives|sulphate|preparations)\b|\bcompounds\b|\bspp\.|\bspecies\b|\bsalts\b", re.I)
ZH_ONLY = re.compile(r"[\u3400-\u9fff；;、，,()（）\s]+")
SYNONYM = re.compile(r"(?<=\s)\(((?:[^()]|\([^()]*\))*)\)(?=\s|$|[;,])")
AUTHOR = re.compile(r"^[A-Z][a-z]+ [a-z]+ [A-Z(]|\b(spp|L)\.?$")
BINOMIAL = re.compile(r"\b([A-Z][a-z]+ [a-z]{3,})(?= (?:L\.|\(L\.\)|[A-Z][a-z]*\.?|[A-Z]\.)|$)")
GENERIC = re.compile(r"^((ammonium|sodium|potassium|calcium)\s+)?salts?$|^(and|or|except|if)\b", re.I)
SUFFIX = re.compile(r",?\s*(?:\band\b\s+)?(?:its|their|it)\s+(?:salts?|compounds|esters?|derivatives|sulphate|preparations|trihydrate).*$|,\s*(?:its\s+)?(?:alkaloids|salts)\b.*$", re.I)


def nfkc(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s)).strip()


def balanced(s: str) -> bool:
    return s.count("(") == s.count(")") and s.count("[") == s.count("]")


def split_entry(raw: str):
    """Raw name cell -> (English name, Chinese names, proviso).
    A parenthesis of Chinese only is a Chinese name; one with a carve-out is a proviso; the
    first other Chinese character starts the proviso."""
    text = nfkc(raw)
    zh, provisos = [], []

    def take(m):
        inner = m.group(1)
        if CJK.search(inner) and CARVE_OUT.search(inner):
            provisos.append(inner)
            return " "
        if ZH_ONLY.fullmatch(inner):
            zh.extend(x.strip() for x in re.split(r"[;；,，()（）]", inner) if CJK.search(x))
            return " "
        return m.group(0)

    m = CJK.search(PAREN.sub(lambda m: " " * len(m.group(0)) if ZH_ONLY.fullmatch(m.group(1)) or
                            (CJK.search(m.group(1)) and CARVE_OUT.search(m.group(1))) else m.group(0), text))
    head, tail = (text[: m.start()], text[m.start():].strip()) if m else (text, "")
    head = PAREN.sub(take, head)
    if tail:
        provisos.insert(0, tail)
    head = re.sub(r"\s*\(1\)\s*$", "", nfkc(head))  # "(1)" opens the proviso's numbered list
    return dehyphen(head).strip(" ,;"), zh, " ".join(provisos).strip()


def dehyphen(s: str) -> str:
    """Undo line-wrap spaces after hyphens ("heptadecafluorooctane-1- sulfonic"), not "3- and 4-"."""
    return re.sub(r"(?<=\w)- (?!and\b|or\b)(?=\w)", "-", s)


def english_names(name: str, plant: bool):
    """Names stated in the English text: whole, synonyms, sub-entries, base of group entries.
    Only a parenthesis standing apart (space before it) is read as a synonym."""
    out = {name}
    if re.search(r"\[\d\]", name):
        # "[n]" marks sub-entries; "X [1] and its sodium [2] ... salts" lists salts, not names.
        parts = [p for p in re.split(r"\s*\[\d\]\s*", name) if p.strip() and not re.match(r"(and|salts)\b", p.strip())]
    else:
        parts = [name]
    # "X/ Y/ Z": one entry listing several substances (#112 benzidine salts, #127 cyanides).
    parts = [q for p in parts for q in re.split(r"\s*/\s+", p)]
    for part in parts:
        part = part.strip(" ;,")
        out.add(part)
        for m in SYNONYM.finditer(part):
            inner = m.group(1).strip()
            if not NOT_A_NAME.match(inner):
                out.update(x.strip() for x in re.split(r"\s*;\s*", re.sub(r"\(INNM?\)", "", inner)))
        bare = nfkc(SYNONYM.sub(" ", part))
        out.add(bare)
        for seg in re.split(r"\s*;\s*", bare):
            out.add(seg)
            out.add(SUFFIX.sub("", seg))
            if len(seg) < 60 and "," not in seg and re.search(r" and (?!its|their)", seg):
                out.update(SUFFIX.sub("", x) for x in seg.split(" and "))
            if plant:
                out.update(BINOMIAL.findall(seg))
    cleaned = set()
    for n in out:
        n = nfkc(n).strip(" ,;.")
        if (len(n) >= 3 and balanced(n) and not CJK.search(n) and ";" not in n
                and not re.fullmatch(r"[\d\W]+", n)
                and not (plant and n != name and AUTHOR.search(n))
                and not re.match(r"(except|if|and)\b", n, re.I)):
            cleaned.add(n)
    return cleaned


def cas_bridge():
    """(CAS set, English names) of ASEAN and China cards that state CAS numbers (as Korea)."""
    files = ["asean/annex-ii", "asean/annex-iii", "asean/annex-vi", "asean/annex-vii", "china/stsc-table-1"]
    bridge = []
    for f in files:
        for c in json.loads((ROOT / f"data/rules/{f}.json").read_text()):
            names = {n for n in [c["target"], *c.get("aliases", [])]
                     if n.isascii() and len(n) < 80 and n.count("(") == n.count(")")
                     and not re.search(r"\bCAS\b|\bNo\.", n)}
            found = frozenset(CAS_RE.findall(c.get("text", "")))
            if found and names:
                bridge.append((found, names))
    return bridge


def bridged(bridge, cas, group):
    k = set(cas)
    if not k:
        return set()
    out = set()
    for s, names in bridge:
        if s <= k or (group and k <= s):
            out |= names
    return out


def patterns(n):
    if n in ELEMENT:
        return ELEMENT[n]
    if n in SPECIES:
        return [rf"^{SPECIES[n]}\b"]
    if n in GENUS:
        return [rf"^{GENUS[n]}\b"]
    if n in PART:
        sp, words = PART[n]
        return [rf"^{sp}\b" + "".join(rf".*\b{w}\b" for w in words)]
    return []


def build():
    rows, _ = read_rows(str(SRC / "prohibited-2024.pdf"))
    assert [r["n"] for r in rows] == list(range(1, 660)), "expected entries 1–659"
    bridge = cas_bridge()
    index = SourceNames(TAIWAN_SOURCES + BRIDGE_SOURCES)
    cards, review = [], {"conditional": [], "hair_dye": [], "residue": [], "bridged": 0, "patterns": [], "dropped": []}
    for r in rows:
        n = r["n"]
        if n in SKIP:
            continue
        bands = [c[1] for c in r["cells"] if c.get(1)]
        if n == 659:  # the table's footnotes share the last row's band
            bands = [b.split("※")[0].strip() for b in bands if b.split("※")[0].strip()]
        if n == 56:  # subscript "2" of -NH2 sits on its own baseline
            bands = [b.replace("-NH groups) and their salts 2", "-NH2 groups) and their salts") for b in bands]
        raw = " ".join(bands)
        cas_cell = " ".join(c[2] for c in r["cells"] if c.get(2))
        raw = raw.strip()
        name, zh, proviso = split_entry(raw)
        if n == 68:  # "Cantharides tincture 用於髮類產品之規定…" is one sentence
            name = "Cantharides, Cantharis vesicatoria"
            proviso = raw[len(name):].strip()
        cas = sorted(set(CAS_RE.findall(cas_cell)))
        plant = n in SPECIES or n in GENUS
        names = english_names(name, plant)
        group = bool(GROUP.search(name))
        extra = {x for x in bridged(bridge, cas, group) - names
                 if not NOT_A_NAME.match(x) and not GENERIC.match(x) and not (plant and AUTHOR.search(x))}
        if extra:
            review["bridged"] += 1
        if n in PART:  # only one part is listed: a name without that part is the whole plant
            keep = lambda x: x == name or all(re.search(rf"\b{w}", x, re.I) for w in PART[n][1])
            names, extra = {x for x in names if keep(x)}, {x for x in extra if keep(x)}
            names.add(nfkc(name.split("(")[0]))
        cas_txt = f" (CAS {', '.join(cas)})" if cas else ""
        english_cond = re.search(r"\bif it contains\b|\(except\b", name, re.I)
        card = {
            "id": f"tw-prohibited-{n}",
            "markets": ["TW_TFDA"],
            "kind": "INGREDIENT",
            "target": name,
            "aliases": sorted({x for x in names | extra | set(zh) if x.lower() != name.lower()}, key=lambda x: (x.lower(), x)),
            "ruleStatus": "BANNED",
            "citation": f"{CITE}/{n}",
            "sourceUrl": URL,
            "lastVerified": VERIFIED,
            "sourceQuotes": bands,  # one per table band (a row can cross a page)
        }
        if proviso == HAIR_DYE or proviso.endswith(HAIR_DYE):
            card["text"] = f"{name}{cas_txt} must not be used in hair dye cosmetics in Taiwan ({CITE} #{n})."
            card["condition"] = raw
            review["hair_dye"].append(n)
        elif proviso and (CARVE_OUT.search(proviso) or not RESIDUE.search(proviso)) or english_cond:
            card["text"] = (f"{name}{cas_txt} must not be used in cosmetics in Taiwan, with the exception "
                            f"stated in the entry ({CITE} #{n}).")
            card["condition"] = raw
            review["conditional"].append((n, raw))
        elif proviso:
            card["text"] = (f"{name}{cas_txt} must not be used in cosmetics in Taiwan ({CITE} #{n}). "
                            f"The entry caps unavoidable trace residue in the finished product: {proviso}")
            review["residue"].append((n, name))
        else:
            card["text"] = f"{name}{cas_txt} must not be used in cosmetics in Taiwan ({CITE} #{n})."
        pats = patterns(n)
        if pats:
            card["namePatterns"] = pats
            review["patterns"].append((n, name, pats))
        printed_aliases(card, index, review["dropped"])
        cards.append(card)
    return cards, review


DROPPED_NOTE = [
    "## Names not printed in the saved sources (dropped)",
    "",
    "Every alias must be printed in the saved sources (rule contract, NAMES_IN_SOURCE): this list, or for "
    "names taken over by the CAS bridge, the ASEAN Annexes (data/sources/asean/annexes-2026-06.pdf) and "
    "China STSC 2015 (data/sources/china/stsc-2015.pdf) the bridged cards are built from. Names the script "
    "derived (an entry with '(INN)', '(ISO)' or a bracketed synonym removed, '[n]' markers joined, "
    "'and its salts' variants) or bridged names that the ASEAN/China cards derived themselves are not "
    "printed, and are dropped. Each listed entry keeps its printed names (e.g. the base name).",
    "",
]


def write_review(cards, review):
    lines = [
        "# Taiwan prohibited list: review notes",
        "",
        f"Source: {CITE} (化粧品禁止使用成分表, 衛授食字第1131601051號, 2024-03-21). {len(cards)} cards from entries 1–659.",
        f"Cards that took extra English names through the CAS bridge: {review['bridged']}.",
        "",
        "Not a card: " + "; ".join(f"#{n} {why}" for n, why in SKIP.items()) + ".",
        "",
        f"## Conditional bans (WARN): {len(review['conditional'])}",
        "",
        *[f"- #{n}: {raw}" for n, raw in review["conditional"]],
        "",
        f"## Hair-dye-only bans (WARN, 不得使用於染髮用途化粧品): {len(review['hair_dye'])}",
        "",
        "Entries: " + ", ".join(f"#{n}" for n in review["hair_dye"]),
        "",
        f"## Residue-capped bans (FAIL; the residue limit is in the text): {len(review['residue'])}",
        "",
        *[f"- #{n}: {name}" for n, name in review["residue"]],
        "",
        f"## Name patterns written per entry: {len(review['patterns'])}",
        "",
        *[f"- #{n} {name}: `{'`, `'.join(p)}`" for n, name, p in review["patterns"]],
        "",
        *DROPPED_NOTE,
        f"Dropped: {len(review['dropped'])}",
        "",
        *[f"- {cid}: {name}" for cid, name in review["dropped"]],
        "",
    ]
    (OUT / "review.md").write_text("\n".join(lines))


def main():
    cards, review = build()
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "prohibited.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    write_review(cards, review)
    print(f"{len(cards)} cards; conditional {len(review['conditional'])}; hair-dye {len(review['hair_dye'])}; "
          f"residue {len(review['residue'])}; patterns {len(review['patterns'])}; bridged {review['bridged']}; "
          f"names dropped {len(review['dropped'])}")


if __name__ == "__main__":
    main()
