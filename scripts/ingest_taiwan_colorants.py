#!/usr/bin/env python3
"""Build Taiwan (TW_TFDA) colorant rule cards (化粧品色素成分使用限制表).

Source (data/sources/taiwan/): colorants-2020.pdf, MOHW notice 衛授食字第1091605373號
(2020-09-29, in force 2021-07-01), entries 1–152 and the 19 colorants of note 2, plus the
notice and platform page.

Rules (see data/rules/taiwan/colorants-review.md):
  * Use categories, as ASEAN Annex IV (approved): 1 all products; 2 not eye products;
    3 not lip, eye or oral products (mucous membranes); 4 rinse-off products only.
  * "不得使用於染髮用途化粧品" bars both hair-dye categories; "限量：N%" is a cap.
    Other conditions (e.g. zinc oxide: not in products that may be inhaled) stay as text (WARN).
  * Note 1: lakes and salts of a listed colorant may also be used: a CI number with a
    ":n" salt suffix matches the entry.
  * Not a positive list: note 2 lets a colorant not in the table be used as the EU, US or Japan
    permit it, except the 19 colorants listed under it. Those 19 have no route to use as a
    colorant: BANNED (FAIL).

Run: python3 -I scripts/ingest_taiwan_colorants.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from taiwan_pdf_tables import limit_quotes, raw_flat, read_rows  # noqa: E402
from ingest_taiwan_restricted import VERIFIED, nfkc  # noqa: E402

SRC = ROOT / "data/sources/taiwan"
OUT = ROOT / "data/rules/taiwan"
CITE = "Taiwan TFDA Colorant List"
CITE_NOTE2 = "Taiwan TFDA Colorant List (note 2)"
URL = "https://cosmeticregulation.fda.gov.tw/rules_info.php?ms=ZXFfSUQ9MzA0"
EFFECTIVE = "2021-07-01"
MUCOSA = ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"]
DYES = ["HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"]
CATEGORY = {
    "1": ("所有化粧品均可使用", "allowed in all cosmetic products", {}),
    "2": ("限用於非接觸眼部周圍之化粧品", "not in products applied around the eyes",
          {"excludedFields": ["EYE_PRODUCT"]}),
    "3": ("限用於非接觸黏膜之化粧品", "not in products that contact mucous membranes",
          {"excludedFields": MUCOSA}),
    "4": ("限用於用後立即洗去之化粧品", "rinse-off products only", {"productTypes": ["RINSE_OFF"]}),
}
NO_DYE = "不得使用於染髮用途化粧品"
CI = re.compile(r"CI\s*(\d{5})(?::(\d+))?")
# Alias cells list one name a line, but a few names wrap onto the next line: rejoin those
# (layout repair). Two lines are fragments, not names, and are dropped.
WRAPPED = {
    77: [("Tetrachloro", "tetrabromofluorecein")],
    90: [("Alizarine Cyanine", "Green")],
    114: [("Sodium Copper", "Chlorophyllin"), ("Chlorophyllin-Copper", "Complex")],
    119: [("Aluminum silicate", "coloured with ferric", "oxide")],
}
FRAGMENTS = {(69, "Acid Red"), (116, "Pigment White")}
FOOTNOTE = re.compile(r"\s*\(\s*\d\s*\)\s*")  # "CI 77891(3)": a pointer to note 3 or 4


def ci_pattern(number: str, salts: bool) -> str:
    # "CI 77891", "C.I. 77891", "CI77891"; with note 1, its salts "CI 15850:1".
    return rf"^c\.?\s?i\.?\s?{number}{'(:\\d+)?' if salts else ''}$"


def names_of(cell_lines, n=None):
    cell_lines = list(cell_lines)
    for parts in WRAPPED.get(n, []):
        i = cell_lines.index(parts[0])
        assert cell_lines[i:i + len(parts)] == list(parts), (n, parts)
        cell_lines[i:i + len(parts)] = [" ".join(parts)]
    cell_lines = [ln for ln in cell_lines if (n, ln) not in FRAGMENTS]
    out = []
    for line in cell_lines:
        out += [p.strip(" ,") for p in re.split(r"\s*/\s*", nfkc(line)) if p.strip(" ,")]
    return out


def main():
    rows, _ = read_rows(str(SRC / "colorants-2020.pdf"))
    table = [r for r in rows if r["page"] <= 10]
    note2 = [r for r in rows if r["page"] == 11]
    assert [r["n"] for r in table] == list(range(1, 153)), "expected entries 1–152"
    assert [r["n"] for r in note2] == list(range(1, 20)), "expected 19 note-2 colorants"
    review = {"text": [], "limits": [], "dye": 0, "by_cat": {}, "joined": []}
    cards = []
    listed_ci = set()
    for r in table:
        n = r["n"]
        bands = r["cells"] if n != 152 else r["cells"][:1]  # the notes share the last row
        lines = r["lines"] if n != 152 else r["lines"][:1]
        col = {k: " ".join(nfkc(c.get(k, "")) for c in bands if c.get(k)).strip() for k in range(5)}
        first = [ln for b in lines for ln in b.get(1, [])]
        ci = CI.search(col[1])
        if ci:
            number = ci.group(1)
            listed_ci.add(number)
            target = f"CI {number}"
            names = names_of([ln for b in lines for ln in b.get(2, [])], n)
        else:
            number = None
            joined = FOOTNOTE.sub("", " ".join(first))
            # "Aluminum stearate/ Zinc stearate/ …" and "Capsanthin, capsorubin": one entry, several names.
            names = [p.strip() for p in re.split(r"\s*/\s*|,\s*", nfkc(joined)) if p.strip()]
            if len(first) > 1:
                review["joined"].append((n, first, names))
            target = names[0][:1].upper() + names[0][1:]
            names = names[1:] + names_of([ln for b in lines for ln in b.get(2, [])])
        cat = col[3]
        assert cat in CATEGORY, (n, cat)
        zh, en, scope = CATEGORY[cat]
        review["by_cat"][cat] = review["by_cat"].get(cat, 0) + 1
        cond = re.sub(r"\s+", "", col[4])
        card = {
            "id": f"tw-colorant-{n}", "markets": ["TW_TFDA"], "kind": "INGREDIENT", "target": target,
            "aliases": sorted({x for x in names if x.lower() != target.lower()}, key=lambda x: (x.lower(), x)),
            "ruleStatus": "ALLOWED", "citation": f"{CITE}/{n}", "sourceUrl": URL,
            "effectiveDate": EFFECTIVE, "lastVerified": VERIFIED,
            "sourceQuotes": [FOOTNOTE.sub(" ", c[1]).strip() for c in bands if c.get(1)]
                            + [c[2] for c in bands if c.get(2)],
        }
        card.update(scope)
        notes = [f"use category {cat}: {zh} ({en})"]
        if NO_DYE in cond:
            card["excludedFields"] = sorted(set(card.get("excludedFields", [])) | set(DYES))
            notes.append(f"{NO_DYE} (not in hair dyes)")
            review["dye"] += 1
            cond = re.sub(r"\d\.", "", cond.replace(NO_DYE + "。", "").replace(NO_DYE, ""))
        # "屬奈米等級者：…限量：10%…": conditions for the nano grade only, kept as text.
        m = None if cond.startswith("屬奈米等級者") else re.search(r"限量[:：](\d+(?:\.\d+)?)%", cond)
        if m:
            card["limits"] = [{"maxPct": float(m.group(1))}]
            # Rule contract: quote the condition line that states the limit.
            quotes, missing = limit_quotes(lines, [float(m.group(1))], raw_flat("data/sources/taiwan/colorants-2020.pdf"),
                                           cols=(3, 4))
            assert not missing, (n, m.group(0))
            card["sourceQuotes"] += quotes
            notes.append(f"限量 {m.group(1)}% (limit)")
            review["limits"].append((n, target, m.group(1)))
            cond = cond.replace(m.group(0), "")
        cond = cond.strip("。 ")
        if cond:
            notes.append(f"限制規定 (condition, not checked): {cond}")
            review["text"].append((n, target, cond))
            card["textOnlyCondition"] = True
        label = target + (f" ({', '.join(card['aliases'][:3])})" if card["aliases"] else "")
        card["text"] = (f"{label} is a permitted cosmetic colorant in Taiwan: " + "; ".join(notes)
                        + f"; its lakes and salts may also be used (note 1) ({CITE} #{n}).")
        if scope or "excludedFields" in card or "limits" in card or card.pop("textOnlyCondition", False):
            card["ruleStatus"] = "RESTRICTED"
        if number:
            card["namePatterns"] = [ci_pattern(number, salts=True)]
        cards.append(card)

    for r in note2:
        n = r["n"]
        raw = nfkc(r["cells"][0][1])
        ci = CI.search(raw)
        salt = re.search(r"\((Na|Ca|K)[- ]Salt\)", raw)
        names = [x.strip() for x in re.findall(r"\(([^()]+)\)", raw) if not re.search(r"Salt$", x)]
        names = [re.sub(r"\s*&\s*", "&", x).replace("D&C", "D&C ").replace("D&C  ", "D&C ") for x in names]
        target = f"CI {ci.group(1)}" + (f":{ci.group(2)}" if ci.group(2) else "")
        cards.append({
            "id": f"tw-colorant-note2-{n}", "markets": ["TW_TFDA"], "kind": "INGREDIENT", "target": target,
            "aliases": sorted(set(names), key=lambda x: (x.lower(), x)), "ruleStatus": "BANNED",
            "citation": f"{CITE_NOTE2}/{n}", "sourceUrl": URL, "effectiveDate": EFFECTIVE, "lastVerified": VERIFIED,
            "text": (f"{target}{' (' + salt.group(0)[1:-1] + ')' if salt else ''} ({', '.join(names)}) is not on "
                     f"Taiwan's colorant list, and note 2 excludes it from the route that lets a colorant permitted "
                     f"in the EU, US or Japan be used: it may not be used as a cosmetic colorant in Taiwan "
                     f"({CITE}, note 2, item {n})."),
            "sourceQuotes": [r["cells"][0][1]],
            "namePatterns": [ci_pattern(ci.group(1), salts=False) if not ci.group(2)
                             else rf"^c\.?\s?i\.?\s?{ci.group(1)}:{ci.group(2)}$"],
        })
    clash = sorted({c["target"] for c in cards if c["ruleStatus"] == "BANNED"
                    and CI.search(c["target"]).group(1) in listed_ci})
    assert not clash, f"note-2 colorant also on the list: {clash}"

    (OUT / "colorants.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# Taiwan colorant list: review notes", "",
        f"Source: {CITE} (化粧品色素成分使用限制表, 衛授食字第1091605373號, 2020-09-29, in force 2021-07-01): "
        f"entries 1–152 and the 19 colorants of note 2; {len(cards)} cards.", "",
        "## Policies", "",
        "- Use categories as ASEAN Annex IV (approved there): 1 all; 2 FAIL in eye products; 3 FAIL in lip, eye "
        "and oral products; 4 FAIL in leave-on products.",
        f"- {NO_DYE}: FAIL in both hair-dye categories ({review['dye']} entries).",
        "- Note 1 (lakes and salts may also be used): a CI number with a ':n' salt suffix (e.g. CI 15850:1) "
        "matches the listed entry. Lakes named in words (e.g. 'Red 7 Lake') are not matched.",
        "- Not a positive list: an unlisted colorant may follow EU, US or Japan rules (note 2), so it is not "
        "flagged (noted as not covered).",
        "- **Needs approval:** the 19 note-2 colorants are BANNED (FAIL). The table does not say 禁用; it closes "
        "the only route (EU/US/Japan) by which an unlisted colorant may be used.",
        "- Notes 3 and 4 (titanium dioxide, zinc oxide used other than as a colorant follow the other lists): "
        "the colorant card and the other cards all apply; the strictest finding wins.", "",
        f"## Entries by use category: {dict(sorted(review['by_cat'].items()))}", "",
        f"## With a % limit: {len(review['limits'])}", "",
        *[f"- #{n} {t}: {p}%" for n, t, p in review["limits"]], "",
        f"## Condition kept as text (WARN): {len(review['text'])}", "",
        *[f"- #{n} {t}: {c}" for n, t, c in review["text"]], "",
        f"## Alias names wrapped onto two lines, rejoined: {len(WRAPPED)} entries; fragments dropped: "
        + ", ".join(f"#{n} '{x}'" for n, x in sorted(FRAGMENTS)), "",
        *[f"- #{n}: " + "; ".join(" ".join(p) for p in ps) for n, ps in sorted(WRAPPED.items())], "",
        f"## Name cells printed over several lines, read as: {len(review['joined'])}", "",
        *[f"- #{n} {' | '.join(f)} → {', '.join(x)}" for n, f, x in review["joined"]], "",
        "## Every card (citation: target | aliases)", "",
        *[f"- {c['citation']}: {c['target']} | {', '.join(c['aliases'])}"
          + (f" | excluded: {','.join(c['excludedFields'])}" if c.get("excludedFields") else "")
          + (f" | {','.join(c['productTypes'])} only" if c.get("productTypes") else "")
          + (f" | {c['ruleStatus']}" if c["ruleStatus"] == "BANNED" else "") for c in cards], "",
    ]
    (OUT / "colorants-review.md").write_text("\n".join(lines))
    print(f"{len(cards)} cards; by category {review['by_cat']}; limits {len(review['limits'])}; "
          f"text {len(review['text'])}; hair-dye bars {review['dye']}; joined names {len(review['joined'])}")


if __name__ == "__main__":
    main()
