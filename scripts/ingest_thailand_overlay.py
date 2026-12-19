"""Thailand (TH_FDA) national overlay on top of the ASEAN Cosmetic Directive.

Thailand transposes the ACD annexes into Ministry of Public Health (MoPH) notifications under the
Cosmetic Act B.E. 2558 (2015). Comparing the notifications in force on 2026-12-18 with the ASEAN
annexes (version 2026-1, 22 June 2026) leaves five national differences that change a verdict (see
data/rules/thailand/review.md for the full comparison and what was checked):

  1. Plastic microbeads in rinse-off cosmetics: banned (characteristics notification No. 2, 2019).
  2. AHA (glycolic / lactic acid): 10% home-use skin products, 30% physician-only; no ASEAN 10-20%
     professional tier and nothing above 30% (restricted-substances notification 2018, No. 154).
  3. Hydrogen peroxide: tooth whitening only up to 6% (dentist-dispensed); no cosmetic tier above 6%
     (restricted-substances notification 2018, No. 10, restated unchanged by No. 9 of 2025).
  4. 4-Methylbenzylidene camphor: still an allowed sunscreen agent at 4% (sunscreen notification
     2019, No. 16), although ASEAN Annex II/1723 now bans it.
  5. Homosalate: still allowed at 10% in any product (sunscreen notification 2019, No. 2), although
     ASEAN Annex VII/3 now allows 7.34% in face products only.

4 and 5 are a judgement call (national text vs. the newer ASEAN annex): they go to the decisions
page (data/decisions/items/thailand.json) and are WARN "Not yet verified" until decided.

Every quote is checked against the saved official PDFs (pdftotext -layout and -raw, the same
normalisation as the rule contract) before anything is written. Output is deterministic.

Run: python3 -I scripts/ingest_thailand_overlay.py
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources" / "thailand"
ASEAN_SRC = ROOT / "data" / "sources" / "asean"
OUT = ROOT / "data" / "rules" / "thailand" / "overlay.json"
DECISIONS = ROOT / "data" / "decisions" / "items" / "thailand.json"
ASEAN_RULES = ROOT / "data" / "rules" / "asean"

LAST_VERIFIED = "2026-12-18"
MEDIA = "https://cosmetic.fda.moph.go.th/media.php?id="
URL_MICROBEADS = MEDIA + "497818172720816128"  # characteristics notification (No. 2) B.E. 2562
URL_RESTRICTED = MEDIA + "497798276532281344"  # restricted substances notification B.E. 2561
URL_RESTRICTED_9 = MEDIA + "846560041950650368"  # restricted substances (No. 9) B.E. 2568
URL_SUNSCREEN = MEDIA + "497810183423139840"  # sunscreen agents notification B.E. 2562

CIT_MICROBEADS = "Thailand MoPH Notification on Prohibited Cosmetic Characteristics (No. 2) B.E. 2562 Clause/1"
CIT_RESTRICTED = "Thailand MoPH Notification on Restricted Substances B.E. 2561 Annex"
CIT_SUNSCREEN = "Thailand MoPH Notification on Sunscreen Agents B.E. 2562 Annex"

HAIR_CATEGORIES = ["HAIR_CARE", "HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE", "HAIR_WAVING_STRAIGHTENING"]


def card(
    id_: str,
    target: str,
    status: str,
    citation: str,
    body: str,
    quotes: list[str],
    url: str,
    effective: str,
    *,
    aliases: list[str] | None = None,
    limits: list[dict] | None = None,
    overrides: list[str] | None = None,
    condition: str | None = None,
) -> dict:
    out: dict = {
        "id": id_,
        "markets": ["TH_FDA"],
        "kind": "INGREDIENT",
        "target": target,
        "aliases": aliases or [],
        "ruleStatus": status,
    }
    if limits:
        out["limits"] = limits
    if overrides:
        out["overrides"] = overrides
    if condition:
        out["condition"] = condition
    out.update(
        {
            "citation": citation,
            "text": f"{body} {citation}.",
            "sourceQuotes": quotes,
            "sourceUrl": url,
            "effectiveDate": effective,
            "lastVerified": LAST_VERIFIED,
        }
    )
    return out


CARDS = [
    card(
        "th-char-2562-2-microbeads",
        "Plastic microbeads",
        "BANNED",
        CIT_MICROBEADS,
        "Rinse-off cosmetics that contain plastic microbeads (synthetic plastic particles smaller than 5 mm, "
        "solid, insoluble in water and not naturally degradable, used to scrub or cleanse) must not be "
        "manufactured, imported or sold in Thailand (in force since 1 January 2020). Leave-on products are "
        "not covered by this rule.",
        ["(plastic microbeads)"],
        URL_MICROBEADS,
        "2020-01-01",
        aliases=["Microbeads"],
        condition="Plastic microbeads (synthetic plastic particles smaller than 5 mm, solid, insoluble in water, "
        "not naturally degradable, used to scrub or cleanse) in rinse-off cosmetics",
    ),
    card(
        "th-restricted-2561-154",
        "Glycolic and lactic acid, their common salts and simple esters",
        "RESTRICTED",
        f"{CIT_RESTRICTED}/154",
        "Glycolic and lactic acid, their common salts and simple esters are restricted in Thailand. Skin "
        "products that consumers use themselves at home: at most 10% (calculated as the acids), pH of the "
        "ready-to-use product not below 3.5. Skin products used only by physicians: at most 30% (calculated "
        "as the acids), pH not below 3. Other products: no limit. Thailand has no 10-20% professional-use "
        "tier and allows nothing above 30% in skin products (ASEAN Annex III/A6, 'For Thailand only'). "
        "Other limitations: above 10% only in skin products used by physicians; pH not below 3.5 (home use) "
        "or 3 (physician use).",
        [
            "Glycolic and lactic acid, their common salts and simple esters",
            "ผลิตภัณฑ์สำหรับผิวหนังที่ผู้บริโภคสามารถนำไปใช้เองที่บ้าน 10% คำนวณในรูปกรด",
            "ผลิตภัณฑ์สำหรับผิวหนังที่ใช้โดยแพทย์เท่านั้น 30% คำนวณในรูปกรด",
        ],
        URL_RESTRICTED,
        "2018-06-09",
        aliases=["Glycolic Acid", "Lactic Acid"],
        limits=[{"whenCategory": "SKIN_CARE", "maxPct": 30}],
        overrides=["asean-iii-a6"],
    ),
    card(
        "th-restricted-2561-10",
        "Hydrogen peroxide and other compounds or mixtures that release hydrogen peroxide, including "
        "carbamide peroxide and zinc peroxide",
        "RESTRICTED",
        f"{CIT_RESTRICTED}/10",
        "Hydrogen peroxide and compounds that release it (including carbamide peroxide and zinc peroxide) are "
        "restricted in Thailand, calculated as H2O2 present or released: hair, eyebrow, moustache and beard "
        "products (not eyelashes) at most 12%; skin products 4%; nail hardening products 2%; oral products "
        "0.1%; tooth-whitening products that dentists dispense for use at home 6%. Thailand has no cosmetic "
        "tooth-whitening tier above 6% (ASEAN Annex III/12: in Thailand such products are regulated as "
        "medical devices). Entry restated without change of fields or limits by No. 9 B.E. 2568 (in force "
        "25 December 2025). Other limitations: the 6% tooth-whitening products may be sold only to dentists, "
        "never to consumers for home use; state the hydrogen peroxide concentration on the label. In "
        "toothpaste and mouthwash the cap is 0.1%.",
        [
            "Hydrogen peroxide and other compounds or mixtures that release hydrogen peroxide, including "
            "carbamide peroxide and zinc peroxide",
            "ผลิตภัณฑ์สำหรับเส้นผม คิ้ว หนวด เครา ยกเว้น ขนตา 12% คำนวณในรูป H2O2 present or released",
            "ผลิตภัณฑ์สำหรับผิวหนัง 4% คำนวณในรูป H2O2 present or released",
            "(Nail hardening products) 2% คำนวณในรูป H2O2 present or released",
            "ผลิตภัณฑ์ที่ใช้ในช่องปาก 0.1% คำนวณในรูป H2O2 present or released",
            "ผลิตภัณฑ์ฟอกสีฟันสำหรับทันตแพทย์จ่ายให้ผู้บริโภคนำไปใช้เองที่บ้าน 6% คำนวณในรูป H2O2 present or released",
            "ต้องขายให้เฉพาะกับทันตแพทย์เท่านั้น ห้ามขายให้ผู้บริโภคนำไปใช้เองที่บ้าน",
            "present or released Thailand Only: Tooth whitening products with >6% H",
        ],
        URL_RESTRICTED_9,
        "2025-12-25",
        aliases=["Hydrogen Peroxide", "Carbamide Peroxide", "Zinc Peroxide"],
        limits=[{"whenCategory": c, "maxPct": 12} for c in HAIR_CATEGORIES]
        + [
            {"whenCategory": "SKIN_CARE", "maxPct": 4},
            {"whenCategory": "NAIL_PRODUCT", "maxPct": 2},
            {"whenCategory": "ORAL_HYGIENE", "maxPct": 6},
        ],
        overrides=["asean-iii-12"],
    ),
    card(
        "th-sunscreen-2562-16",
        "4-Methylbenzylidene camphor",
        "RESTRICTED",
        f"{CIT_SUNSCREEN}/16",
        "4-Methylbenzylidene camphor is on Thailand's list of sunscreen agents allowed in cosmetics, at most "
        "4% in the ready-to-use product. The ASEAN annexes of 22 June 2026 list it as banned (ASEAN Annex "
        "II/1723), but Thailand has not yet removed it from its national list. Other limitations: expected "
        "to be banned in Thailand once it adopts ASEAN Annex II/1723; check before launch.",
        [
            "4-Methylbenzylidene camphor 36861-47-9/ 38102-62-4 4%",
            "4-Methylbenzylidene Camphor; 3-(4'-methylbenzylidene)-camphor",
        ],
        URL_SUNSCREEN,
        "2019-03-30",
        aliases=["Enzacamene"],
        limits=[{"maxPct": 4}],
        overrides=["asean-ii-1723"],
    ),
    card(
        "th-sunscreen-2562-2",
        "Homosalate",
        "RESTRICTED",
        f"{CIT_SUNSCREEN}/2",
        "Homosalate is on Thailand's list of sunscreen agents allowed in cosmetics, at most 10% in the "
        "ready-to-use product, in any type of product. The ASEAN annexes now allow it only in face products "
        "(not propellant sprays) at most 7.34% (ASEAN Annex VII/3); Thailand has not yet adopted that change. "
        "Other limitations: expected to become 7.34%, face products only (not propellant sprays), once "
        "Thailand adopts ASEAN Annex VII/3.",
        ["Homosalate 118-56-9 10%", "7.34% Face products with the exception"],
        URL_SUNSCREEN,
        "2019-03-30",
        limits=[{"maxPct": 10}],
        overrides=["asean-vii-3"],
    ),
]

DECISION_BATCH = {
    "batch": "thailand",
    "title": "Thailand (Thai FDA) national rules: judgement calls",
    "items": [
        {
            "id": "th-q-sunscreens-asean-ahead",
            "market": "TH_FDA",
            "subject": "4-Methylbenzylidene camphor and homosalate",
            "question": "ASEAN's June 2026 annexes ban 4-methylbenzylidene camphor and cut homosalate to 7.34% "
            "in face products only. Thailand's own sunscreen list, which Thai FDA enforces and has not changed "
            "for these two, still allows 4-methylbenzylidene camphor up to 4% and homosalate up to 10% in any "
            "product. For Thailand, should the checker follow the Thai list (with a warning that ASEAN has "
            "moved on) instead of the ASEAN ban and limit?",
            "lawSays": [
                {
                    "quote": "4-Methylbenzylidene camphor 36861-47-9/ 38102-62-4 4%",
                    "citation": f"{CIT_SUNSCREEN}/16",
                    "url": URL_SUNSCREEN,
                },
                {
                    "quote": "Homosalate 118-56-9 10%",
                    "citation": f"{CIT_SUNSCREEN}/2",
                    "url": URL_SUNSCREEN,
                },
                {
                    "quote": "4-Methylbenzylidene Camphor; 3-(4'-methylbenzylidene)-camphor",
                    "citation": "ASEAN Cosmetic Directive Annex II/1723",
                    "url": "https://go.gov.sg/annexes-of-the-asean-cosmetic-directive",
                },
                {
                    "quote": "7.34% Face products with the exception",
                    "citation": "ASEAN Cosmetic Directive Annex VII/3",
                    "url": "https://go.gov.sg/annexes-of-the-asean-cosmetic-directive",
                },
            ],
            "suggestion": {
                "verdict": "WARN",
                "warnReason": "CONDITIONS_OF_USE",
                "because": "Thai FDA checks notifications against the Thai list, which still allows both, so a "
                "product within the Thai limit can be sold today. ASEAN members are expected to adopt the new "
                "annex, so the brand should plan to reformulate.",
                "userMessage": "Allowed in Thailand today within the Thai limit, but ASEAN has banned or "
                "tightened it and Thailand is expected to follow. Plan to reformulate.",
            },
            "ifApproved": "In Thailand, 4-methylbenzylidene camphor up to 4% and homosalate up to 10% WARN "
            "instead of FAIL; above those limits they FAIL.",
            "example": {"product": "Sunscreen lotion with 3% 4-methylbenzylidene camphor", "result": "WARN"},
            "cardIds": ["th-sunscreen-2562-16", "th-sunscreen-2562-2"],
            "createdAt": "2026-12-19T04:30:00.000Z",
        }
    ],
}


# ---------- verification ----------


def norm(text: str) -> str:
    """Same normalisation as src/lib/evals/contract/source-text.ts norm()."""
    t = unicodedata.normalize("NFKC", text).lower()
    t = re.sub(r"[‘’ʼ′]", "'", t)
    t = re.sub(r"[“”″]", '"', t)
    t = re.sub(r"[-‐‑‒–—―−]", "", t)
    t = re.sub(r"[\u0000-\u001f\u007f­​-‍﻿]", "", t)
    return re.sub(r"\s+", "", t)


def pdf_text(path: Path) -> str:
    parts = []
    for mode in ("-layout", "-raw"):
        out = subprocess.run(["pdftotext", mode, str(path), "-"], capture_output=True, text=True, check=True)
        parts.append(out.stdout)
    return "\n".join(parts)


def source_text() -> str:
    files = sorted(SRC.glob("*.pdf")) + sorted(ASEAN_SRC.glob("*.pdf"))
    return "\n".join(norm(pdf_text(f)) for f in files)


def verify(cards: list[dict], decisions: dict) -> None:
    text = source_text()
    problems = []
    known = set()
    for f in sorted(ASEAN_RULES.glob("*.json")):
        data = json.loads(f.read_text())
        if isinstance(data, list):
            known.update(c["id"] for c in data)
    for c in cards:
        for q in c["sourceQuotes"]:
            if norm(q) not in text:
                problems.append(f"{c['id']}: quote not in sources: {q}")
        for name in [c["target"], *c["aliases"]]:
            if norm(name) not in text:
                problems.append(f"{c['id']}: name not in sources: {name}")
        for o in c.get("overrides", []):
            if o not in known:
                problems.append(f"{c['id']}: overrides unknown card {o}")
        if not c["text"].endswith(f"{c['citation']}."):
            problems.append(f"{c['id']}: text must end with the citation")
    ids = {c["id"]: c for c in cards}
    for item in decisions["items"]:
        for cid in item["cardIds"]:
            if cid not in ids:
                problems.append(f"{item['id']}: unknown card {cid}")
        for law in item["lawSays"]:
            if not any(law["quote"] in ids[cid]["sourceQuotes"] or law["quote"] in ids[cid]["text"] for cid in item["cardIds"]):
                problems.append(f"{item['id']}: lawSays quote not in its cards: {law['quote']}")
    if problems:
        sys.exit("\n".join(problems))


def main() -> None:
    verify(CARDS, DECISION_BATCH)
    OUT.write_text(json.dumps(CARDS, ensure_ascii=False, indent=1) + "\n")
    DECISIONS.write_text(json.dumps(DECISION_BATCH, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {len(CARDS)} cards to {OUT.relative_to(ROOT)} and {len(DECISION_BATCH['items'])} decision item(s)")


if __name__ == "__main__":
    main()
