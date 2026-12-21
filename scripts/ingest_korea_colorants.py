#!/usr/bin/env python3
"""Build South Korea (KR_MFDS) colorant rule cards.

Source: 화장품의 색소 종류와 기준 및 시험방법 (Regulation on types of cosmetic colorants),
MFDS Notice 2023-61 (in force 2023-09-21), law.go.kr. Saved in data/sources/korea/:
colorants-annex1.hwpx/.pdf (Annex 1, 화장품의 색소, 129 entries) and colorants-notice.html
(articles). Art.3: colorants, the body sites and the limits are as in Annex 1. Art.4: lakes of the
Annex 1 tar colors (sodium, potassium, aluminium, barium, calcium, strontium or zirconium salts)
are permitted; the Annex 1 note bars barium, strontium and zirconium lakes of entries marked *.

Names come only from the source: the Korean name, the names in its parentheses (Korean and
English, as printed) and the CI numbers. No translated names.

Outputs: data/rules/korea/colorants.json, colorants-review.md
Run: python3 -I scripts/ingest_korea_colorants.py
"""
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from korea_hwpx_tables import blocks  # noqa: E402

SRC = ROOT / "data/sources/korea"
OUT = ROOT / "data/rules/korea"
CIT = "Korea MFDS Colorant Notice Annex 1"
URL = "https://www.law.go.kr/LSW/admRulLsInfoP.do?admRulSeq=2100000229664"
EFFECTIVE = "2023-09-21"
VERIFIED = "2026-12-18"
MUCOSA = ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"]
DYES = ["HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"]
LAKES_ALL = ["나트륨", "칼륨", "알루미늄", "바륨", "칼슘", "스트론튬", "지르코늄"]
LAKES_STARRED = ["나트륨", "칼륨", "알루미늄", "칼슘"]  # Annex 1 note: no Ba/Sr/Zr lakes for *
LAKES_EN = {"나트륨": "sodium", "칼륨": "potassium", "알루미늄": "aluminum", "바륨": "barium",
            "칼슘": "calcium", "스트론튬": "strontium", "지르코늄": "zirconium"}

# Annex 1 "사용제한" column -> card fields
USE = {
    "-": {},
    "눈 주위 및 입술에 사용할 수 없음": {"excludedFields": ["EYE_PRODUCT", "LIP_PRODUCT"], "en": "not around the eyes or on the lips"},
    "눈 주위에 사용할 수 없음": {"excludedFields": ["EYE_PRODUCT"], "en": "not around the eyes"},
    "점막에 사용할 수 없음": {"excludedFields": MUCOSA, "en": "not on mucous membranes"},
    "염모용 화장품에만 사용": {"fields": DYES, "en": "hair dyes only"},
    # Hair dyes are rinse-off, so "rinse-off products and hair dyes only" = rinse-off only.
    "적용 후 바로 씻어내는 제품 및 염모용 화장품에만 사용": {"productTypes": ["RINSE_OFF"], "en": "rinse-off products and hair dyes only"},
    # Not checkable from the product data: kept as text (WARN).
    "화장 비누에만 사용": {"text_only": True, "en": "cosmetic soap only"},
    "영유아용 제품류 또는 만 13세 이하 어린이가 사용할 수 있음을 특정하여 표시하는 제품에 사용할 수 없음":
        {"text_only": True, "en": "not in products for infants or labelled for children aged 13 or under"},
}


def nfkc(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s)).strip()


def loose(s: str) -> str:
    """Regex for a name with optional spaces (the source prints '녹색 204 호')."""
    return re.escape(nfkc(s)).replace(r"\ ", r"\s*").replace("호의", "호\\s*의?")


def parse_entry(cell: str):
    lines = [nfkc(x) for x in cell.split("\n") if nfkc(x)]
    head = lines[0]
    starred = "*" in head
    cis = re.findall(r"CI \d{5}(?::\d)?", head)
    label = nfkc(re.sub(r"\*?\s*(CI \d{5}(?::\d)?,?\s*)+$", "", head).replace("*", ""))
    m = re.match(r"^(.*?호의 \(\d\))\s*(.*)$", label)  # "황색 202 호의 (2) (우라닌 K, ...)"
    kr = m.group(1) if m else nfkc(re.split(r"\s*\(", label, maxsplit=1)[0])
    rest = m.group(2) if m else label
    paren = re.search(r"\((.*)\)\s*$", rest)
    synonyms = []
    if paren:
        # split on ", " not inside a chemical locant ("1,7-")
        synonyms = [nfkc(x) for x in re.split(r",\s+|/\s*", paren.group(1)) if nfkc(x)]
    limit = None
    lip_only = False
    for ln in lines[1:]:
        m = re.search(r"사용한도\s*([\d.]+)\s*%", ln)
        if m:
            limit = float(m.group(1))
            lip_only = "입술에 적용을 목적으로" in ln
    return head, label, kr, synonyms, cis, starred, limit, lip_only, lines


def main():
    t = [v for k, v in blocks(str(SRC / "colorants-annex1.hwpx")) if k == "table"]
    assert len(t) == 1, len(t)
    rows = t[0][1:]
    assert len(rows) == 129, len(rows)
    cards, review = [], {"text_only": [], "limits": [], "rinse": [], "starred": 0}
    for row in rows:
        no, cell, use, kind = row[0].strip(), row[1], nfkc(row[2]), nfkc(row[3])
        head, label, kr, syn, cis, starred, limit, lip_only, lines = parse_entry(cell)
        tar = kind == "타르색소"
        rule = USE[use]
        aliases = {kr, label, *syn, *cis}
        patterns = []
        if re.match(r"^((녹|등|자|적|청|황|흑|갈)색|피그먼트 \S+) ?\d", kr):
            base = loose(kr)
            lakes = (LAKES_STARRED if starred else LAKES_ALL) if tar else []
            lake_re = f"(\\s*({'|'.join(lakes)})\\s*레이크)?" if lakes else ""
            patterns.append(f"^{base}{lake_re}$")
        for ci in cis:
            num = ci.split()[1]
            patterns.append(rf"^c\.?\s?i\.?\s?{re.escape(num)}$")
        if starred:
            review["starred"] += 1

        status = "ALLOWED"
        extra = {}
        notes = []
        if rule.get("text_only"):
            status = "RESTRICTED"  # no checkable scope: WARN with the condition
            review["text_only"].append(f"{no}. {label} — {use}")
        for k in ("excludedFields", "fields", "productTypes"):
            if k in rule:
                extra[k] = rule[k]
        if rule.get("en"):
            notes.append(rule["en"])
        if "productTypes" in rule:
            review["rinse"].append(f"{no}. {label}")
        if limit is not None:
            status = "RESTRICTED"
            extra["limits"] = [{"maxPct": limit, **({"whenCategory": "LIP_PRODUCT"} if lip_only else {})}]
            notes.append(f"limit {limit:g}%" + (" in lip products" if lip_only else ""))
            review["limits"].append(f"{no}. {label} — {limit:g}%" + (" (lip products only)" if lip_only else ""))
        if tar:
            lake_txt = "sodium, potassium, aluminum or calcium lakes" if starred else "its lakes (Art.4)"
            notes.append(f"{lake_txt} also permitted" + ("; not its barium, strontium or zirconium lakes" if starred else ""))

        quotes = [head]
        if use != "-":
            quotes.append(use)
        quotes += [ln for ln in lines[1:] if "사용한도" in ln]
        ci_txt = f" ({', '.join(cis)})" if cis else ""
        text = (f"{label}{ci_txt} is a permitted cosmetic colorant in Korea"
                + (f": {'; '.join(notes)}" if notes else "")
                + f" (Korea MFDS Colorant Notice, MFDS Notice 2023-61, Annex 1 No.{no}).")
        c = {
            "id": f"kr-color-{no}",
            "markets": ["KR_MFDS"],
            "kind": "INGREDIENT",
            "target": label,
            "aliases": sorted({a for a in aliases if a and a.lower() != label.lower()}, key=str.lower),
            "ruleStatus": status,
            "citation": f"{CIT}/{no}",
            "text": text,
            "sourceUrl": URL,
            "effectiveDate": EFFECTIVE,
            "lastVerified": VERIFIED,
            "sourceQuotes": quotes,
        }
        if patterns:
            c["namePatterns"] = patterns
        c.update(extra)
        cards.append(c)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "colorants.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# Korea colorants: review list (step 3.1b colorants)",
        "",
        f"Source: MFDS Notice 2023-61 (in force 2023-09-21), Annex 1: {len(cards)} entries.",
        "",
        "Interpretive choices:",
        "- Positive list: a Korean colorant name (녹색/적색/… N 호, with or without a lake) or a CI number that matches no Annex 1 entry FAILs as 'not listed'. English tar-color numbers ('Red 202') and US names ('D&C Red 7') are not matched: they PASS unchecked (noted as not covered).",
        "- Names: only names printed in Annex 1 (Korean, the English in parentheses, CI numbers). No translated names.",
        f"- Lakes (Art.4): sodium, potassium, aluminum, barium, calcium, strontium and zirconium lakes of the tar colors; for the {review['starred']} entries marked * only sodium, potassium, aluminum and calcium lakes.",
        "- 눈 주위 (around the eyes) = eye products; 입술 = lip products; 점막 (mucosa) = lip, eye and oral products.",
        "- 'Rinse-off products and hair dyes only' is checked as rinse-off only (hair dyes are rinse-off).",
        "- A colorant with a % limit is RESTRICTED: WARN within the limit, FAIL above it (the usual policy). Red 227's 3% applies to lip products only; elsewhere it WARNs with the text.",
        "- Colorants shared by several entries under one CI number (e.g. CI 45100: Red 106 and Acid Red 52) match all of them; the strictest finding wins.",
        "",
        f"## Kept as text (WARN) — {len(review['text_only'])}",
        *[f"- {x}" for x in review["text_only"]],
        "",
        f"## Rinse-off only — {len(review['rinse'])}",
        *[f"- {x}" for x in review["rinse"]],
        "",
        f"## % limits — {len(review['limits'])}",
        *[f"- {x}" for x in review["limits"]],
        "",
    ]
    (OUT / "colorants-review.md").write_text("\n".join(lines))
    print(f"colorants: {len(cards)}; text-only {len(review['text_only'])}; limits {len(review['limits'])}; rinse-off {len(review['rinse'])}; starred {review['starred']}")


if __name__ == "__main__":
    main()
