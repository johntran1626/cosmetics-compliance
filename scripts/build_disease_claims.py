"""Build one "disease or treatment claim" card per market that has a general claims rule but no
list of disease claims (ASEAN, EU, Turkey, Saudi Arabia, India). Quotes are verbatim from the saved
sources (checked by the rule contract). Whether such a claim FAILs is a decision: see
data/decisions/items/disease-claims.json; until decided, users see WARN "Not yet verified".
Run: python3 -I scripts/build_disease_claims.py
"""
import json

VERBS = (r"cur(e|es|ed|ing)|treat(s|ed|ing|ment|ments)?|heal(s|ed|ing)?|prevent(s|ed|ing|ion)?|"
         r"reliev(e|es|ed|ing)|remed(y|ies)|therap(y|ies|eutic)|clears? up|gets? rid of|fights?|combats?|eliminat\w*")
DISEASES = (r"eczema|psoriasis|dermatitis|rosacea|vitiligo|infections?|fungal|ringworm|athlete'?s foot|warts?|"
            r"cold sores?|herpes|impetigo|scabies|lice|shingles|hives|urticaria|cancer|tumou?rs?|diabetes|arthritis|"
            r"lupus|leprosy|leucoderma|keratosis|diseases?|disorders?")
NOT_PRONE = r"(?!.*\b(eczema|psoriasis|dermatitis|rosacea|acne)-prone\b)(?!.*\bprone to\b)"
PATTERNS = [
    rf"^(?=.*\b({VERBS})\b)(?=.*\b({DISEASES})\b){NOT_PRONE}",
    rf"^(?=.*\banti-?(eczema|psoriasis|dermatitis|rosacea|fungal|viral|infective)\b){NOT_PRONE}",
]
EXAMPLES = "(e.g. \"cures eczema\", \"treats psoriasis\", \"prevents infection\")"

CARDS = {
    "data/rules/asean/disease-claims.json": {
        "id": "asean-disease-claim",
        "markets": ["ASEAN_ACD"],
        "target": "treating or preventing disease in human beings",
        "citation": "ASEAN Cosmetic Claim Guideline §2(d): presented as treating or preventing disease",
        "text": f"A claim to treat, cure or prevent a disease {EXAMPLES}. The ASEAN Claim Guideline says a cosmetic should not be presented as treating or preventing disease in human beings, and that its list of unacceptable claims is not exhaustive (Appendix III, sections 2(d) and 2(e)).",
        "sourceQuotes": [
            "The product should not be presented as treating or preventing disease in human beings",
            "it is not an exhaustive list",
        ],
        "sourceUrl": "https://go.gov.sg/appendix-iii-asean-cosmetic-claims-guidelines",
        "effectiveDate": "2007-09-04",
    },
    "data/rules/eu/disease-claims.json": {
        "id": "eu-disease-claim",
        "markets": ["EU_1223"],
        "noSoftening": True,
        "target": "characteristics or functions which they do not have",
        "citation": "EU 1223/2009 Article 20(1) and Article 2(1)(a): disease or treatment claim",
        "text": f"A claim to treat, cure or prevent a disease {EXAMPLES}. A cosmetic product is defined by cleaning, perfuming, changing appearance, protecting, keeping in good condition or correcting body odours (Article 2(1)(a)); claims must not imply characteristics or functions the product does not have (Article 20(1)).",
        "sourceQuotes": [
            "text, names, trade marks, pictures and figurative or other signs shall not be used to imply that these products have characteristics or functions which they do not have",
            "with a view exclusively or mainly to cleaning them, perfuming them, changing their appearance, protecting them, keeping them in good condition or correcting body odours",
        ],
        "sourceUrl": "https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:02009R1223-20260518",
        "effectiveDate": "2013-07-11",
    },
    "data/rules/turkey/disease-claims.json": {
        "id": "tr-disease-claim",
        "markets": ["TR_TITCK"],
        "noSoftening": True,
        "target": "sahip olmadığı özellikler veya fonksiyonların bulunduğunu ima eden",
        "citation": "Turkey Cosmetics Regulation Article 23(1) and Article 4(1)(ö): disease or treatment claim",
        "text": f"A claim to treat, cure or prevent a disease {EXAMPLES}. A cosmetic product's purpose is cleaning, perfuming, changing appearance, protecting, keeping in good condition or correcting body odours (Article 4(1)(ö)); labelling and advertising must not imply characteristics or functions the product does not have (Article 23(1)).",
        "sourceQuotes": [
            "bu ürünlerin sahip olmadığı özellikler veya fonksiyonların bulunduğunu ima eden metinler, adlar, ticari markalar, tescilli ticari markalar, resimler ve figüratif veya diğer işaretler kullanılamaz",
            "temel amacı bu kısımları temizlemek, koku vermek, görünümünü değiştirmek, bunları korumak, iyi bir durumda tutmak veya vücut kokularını düzeltmek",
        ],
        "sourceUrl": "https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=40405&MevzuatTur=7&MevzuatTertip=5",
        "effectiveDate": "2023-07-11",
    },
    "data/rules/saudi/disease-claims.json": {
        "id": "sa-disease-claim",
        "markets": ["SA_SFDA"],
        "noSoftening": True,
        "target": "would mislead the consumer",
        "citation": "Saudi Arabia Cosmetic Products Law Implementing Regulation Article 1(6) and Article 21 (21-1-L/6): disease or treatment claim",
        "text": f"A claim to treat, cure or prevent a disease {EXAMPLES}. A cosmetic product is for cleaning, perfuming, protection, keeping in good shape, changing or improving appearance or changing body odour (Article 1(6)); advertising must not mislead the consumer (Article 21, 21-1-L/6).",
        "sourceQuotes": [
            "for cleaning, perfuming, protection, to keep it in a good shape, change its appearance, improve it or change the body odour",
            "The advertisement shall not carry written information, images, scenes or any other form that would mislead the consumer",
        ],
        # Approved by SFDA's board on 16/1/1437 AH; the English translation gives no in-force date.
        "sourceUrl": "https://www.sfda.gov.sa/en/regulations",
    },
    "data/rules/india/disease-claims.json": {
        "id": "in-disease-claim",
        "markets": ["IN_CDSCO"],
        "noSoftening": True,
        "target": "false or misleading to the intending user",
        "citation": "India Cosmetics Rules 2020 Rule 36: disease or treatment claim",
        "text": f"A claim to treat, cure or prevent a disease {EXAMPLES}. No cosmetic may purport or claim to convey any idea which is false or misleading to the intending user (Cosmetics Rules 2020, rule 36).",
        "sourceQuotes": [
            "No cosmetic may purport or claim to purport or convey any idea which is false or misleading to the intending user",
        ],
        "sourceUrl": "https://thc.nic.in/Central%20Governmental%20Rules/e%20Cosmetics%20Rules,%202020.pdf",
        "effectiveDate": "2020-12-15",
    },
}

for path, card in CARDS.items():
    full = {"id": card["id"], "markets": card["markets"], "kind": "CLAIM", "target": card["target"],
            "ruleStatus": "BANNED", "claimPatterns": PATTERNS, "citation": card["citation"], "text": card["text"],
            "sourceQuotes": card["sourceQuotes"], "sourceUrl": card["sourceUrl"],
            "lastVerified": "2026-12-21"}
    if card.get("effectiveDate"):
        full["effectiveDate"] = card["effectiveDate"]
    if card.get("noSoftening"):
        full["noSoftening"] = True
    with open(path, "w", encoding="utf8") as fh:
        json.dump([full], fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print(path)
