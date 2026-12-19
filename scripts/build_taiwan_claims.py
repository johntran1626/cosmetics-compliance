#!/usr/bin/env python3
"""Build Taiwan (TW_TFDA) claim rule cards.

Source (saved in data/sources/taiwan/): 化粧品標示宣傳廣告涉及虛偽誇大或醫療效能認定準則
(Criteria for false, exaggerated or medical-efficacy cosmetic labeling and advertising;
MOHW 2019-06-04, in force 2019-07-01; law.moj.gov.tw pcode L0030099), claims-criteria-2019.*,
and its four annexes, claims-annex{1..4}-2019.pdf/.txt.

  Art.3(4) + Annex 1: wording on physiological function or body structure is false or
      exaggerated -> BANNED (FAIL), one card per item.
  Art.5(1) + Annex 4: prevention, relief, diagnosis or treatment of disease, and the other
      medical-efficacy wording of Annex 4 -> BANNED (FAIL), one card per Annex 4 item plus one
      for disease wording. Art.5(2): drug or medical-device efficacy -> BANNED (FAIL).
  Art.4 + Annex 2: the wording a cosmetic may use -> no card (PASS). Items marked *1 need
      objective, impartial test data -> RESTRICTED (WARN with that condition).
  Art.4 + Annex 3: oral-care ingredient claims, only for non-medicated toothpaste and
      mouthwash, with "配合正確刷牙習慣" and scientific evidence -> RESTRICTED: WARN in oral
      products, FAIL in other categories.

Patterns: the Chinese wording of each item as printed (with its bracketed alternatives);
the English patterns are my reading of the same items (listed in claims-review.md).
Outputs: data/rules/taiwan/claims.json, claims-annex2-phrases.json (Annex 2 wording, used by
the tests: none of it may match a FAIL card), claims-review.md
Run: python3 -I scripts/build_taiwan_claims.py
"""
import json
import pathlib
import re
import subprocess
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data/sources/taiwan"
OUT = ROOT / "data/rules/taiwan"
VERIFIED = "2026-12-18"
EFFECTIVE = "2019-07-01"
URL = "https://law.moj.gov.tw/LawClass/LawAll.aspx?pcode=L0030099"
CITE = "Taiwan Claims Criteria"
ORAL = r"牙|齒|口腔|口氣|\btooth|\bteeth\b|\bgums?\b|\boral\b|\bdental\b|\bplaque\b|\bcavit|\bmouth"

# Annex 1 item -> (Chinese pattern, English pattern or None)
ANNEX1 = {
    1: (r"活化毛囊", r"\bactivat\w* (the )?(hair )?follicles?"),
    2: (r"刺激毛囊細胞", r"\bstimulat\w* (the )?(hair )?follicles?"),
    3: (r"增加毛囊角質細胞增生", None),
    4: (r"刺激毛囊讓髮絲再次生長", None),
    5: (r"刺激毛囊不萎縮", None),
    6: (r"堅固毛囊|刺激新生秀髮", r"\bstrengthen\w* (the )?(hair )?follicles?"),
    7: (r"(增強|增加)(\(增加\))?自體免疫力", r"\b(boost|strengthen|enhanc)\w* (the )?(skin'?s? )?immun"),
    8: (r"增強淋巴引流", r"\blymphatic drainage\b"),
    9: (r"改善微血管循環|功能強化微血管|增加血管含氧量|提高肌膚帶氧率",
        r"\bmicro-?circulation\b|\bcapillar(y|ies)\b"),
    10: (r"促進細胞活動|深入細胞膜|減弱角化細胞|刺激細胞呼吸|肌膚細胞帶氧率",
         r"\bcell(ular)? (respiration|activity)\b|\bcell membranes?\b"),
    11: (r"進入甲母細胞|甲床深度滋潤", r"\bnail (matrix|bed)\b"),
    12: (r"刺激增長新的健康細胞|增加細胞新陳代謝",
         r"\bnew (healthy )?cells\b|\bcell(ular)? (regeneration|metabolism)\b|\bregenerat\w* (skin )?cells\b"),
    13: (r"促進肌膚神經醯胺合成", r"\b(boost|stimulat|promot|increas)\w* ceramide (production|synthesis)\b"),
    14: (r"維持上皮組織機能", None),
    15: (r"放鬆肌肉牽引|減少肌肉牽引", r"\brelax\w* (the )?(facial )?muscles?\b"),
    16: (r"重建皮脂膜|重建角質層", r"\brebuild\w* (the )?(skin'?s? )?(barrier|stratum corneum|lipid barrier)\b"),
    17: (r"(促進|刺激)(\((促進|刺激)\))?膠原蛋白(合成|增生)",
         r"\b(boost|stimulat|promot|increas)\w* collagen( production| synthesis)?\b"),
    18: (r"(預防|抑制|減少)(落髮|掉髮)", r"\b(prevent|reduc|stop)\w* hair ?(loss|fall)\b|\banti[- ]?hair ?(loss|fall)\b"),
    19: (r"頭頂不再光禿禿|頭頂不再光溜溜", r"\bbald(ness)?\b"),
    20: (r"避免稀疏|避免髮量稀少", r"\bprevent\w* (hair )?thinning\b"),
    21: (r"(預防|防止)(\((預防|防止)\))?(肥胖紋|妊娠紋)|緩減妊娠紋產生",
         r"\b(prevent\w*|anti[- ]?)stretch ?marks?\b"),
    22: (r"瘦身|減肥", r"\bslimming\b|\bweight ?loss\b|\blose weight\b"),
    23: (r"去脂|減脂|消脂|燃燒脂肪|減緩臀部肥油囤積", r"\bfat[- ]?burn|\bburns? fat\b|\breduc\w* (body )?fat\b"),
    24: (r"預防脂肪細胞堆積", r"\bfat cells?\b"),
    25: (r"刺激脂肪分解酵素", r"\blipolys|\blipolytic\b"),
    26: (r"纖體|孅體|纖（孅）體|塑身|雕塑曲線", r"\bbody (contouring|sculpting|shaping)\b"),
    27: (r"消除掰掰肉|消除蝴蝶袖|告別小腹婆", None),
    28: (r"減少橘皮組織", r"\breduc\w* (the appearance of )?cellulite\b"),
    29: (r"豐胸|隆乳|使胸部堅挺不下垂|托高集中", r"\bbreast (enhanc|enlarg|firm|lift|augment)\w*"),
    30: (r"漂白|乳暈漂成粉紅色", None),
    31: (r"消除浮腫", r"\b(o)?edema\b"),
    32: (r"不過敏|零過敏|減過敏|抗過敏|舒緩過敏|修護過敏|過敏測試",
         r"\bhypo-?allergenic\b|\banti[- ]?allerg|\ballergy[- ](tested|free)\b|\bnon-?allergenic\b"),
    33: (r"醫藥級", r"\b(medical|pharmaceutical|pharma)[- ]grade\b"),
    34: (r"鎮靜劑|鎮定劑", r"\bsedative\b|\btranquil+i[sz]er\b"),
}

# Annex 4 item -> (Chinese pattern, English pattern or None)
ANNEX4 = {
    1: (r"換膚", r"\b(skin )?resurfacing\b|\bchemical peel\b"),
    2: (r"平撫(肌膚)?疤痕", r"\bsmooth\w* (out )?scars?\b"),
    3: (r"痘疤.{0,6}消失", r"\bscars?\b.{0,20}\b(disappear|gone)\b"),
    4: (r"除疤|去痘疤|去疤", r"\b(remov|fad|reduc|eliminat|eras|heal)\w* (acne |pimple )?scars?\b|\bscar (removal|reduction)\b"),
    5: (r"減少孕斑|減少褐斑", r"\bmelasma\b|\bchloasma\b"),
    6: (r"(消除|揮別)(\((消除|揮別)\))?(黑眼圈|熊貓眼|泡泡眼|眼袋)",
        r"\b(eliminat|eras|remov|get rid of)\w* (your )?(dark circles|eye bags|under-eye bags|puffy eyes)\b"),
    7: (r"(預防|消除)(\((預防|消除)\))?(橘皮組織|海綿組織)",
        r"\b(prevent|eliminat|eras|remov)\w* cellulite\b|\banti-?cellulite\b"),
    8: (r"消除狐臭", r"\bbromhidrosis\b|\bosmidrosis\b"),
    9: (r"(預防|避免|加強)抵抗感染|抵抗感染", r"\b(prevent|fight|resist)\w* infections?\b"),
    10: (rf"^(?!.*({ORAL})).*(消炎|抑炎|退紅腫|消腫止痛|發炎|疼痛)",
         rf"^(?!.*({ORAL})).*(\banti-?inflammat|\binflammation\b|\b(reliev|sooth|eas)\w* pain\b|\bpainkill|\banalgesic\b)"),
    11: (r"殺菌|抑制潮濕所產生的黴菌",
         r"\bkills? (\d+(\.\d+)?% of )?(bacteria|germs|microbes)\b|\bsteriliz|\bdisinfect|\bantifungal\b|\banti-fungal\b"),
    12: (r"防止瘀斑", r"\bbruis"),
    13: (r"除毛|脫毛", r"\bhair remov|\bremoves? (unwanted )?hair\b|\bdepilat"),
    14: (r"修復受傷肌膚|修復受損肌膚", r"\b(repair|heal)\w* (injured|damaged|wounded) skin\b|\bwounds?\b"),
    15: (r"(治療|減輕)肌膚鬆弛", r"\b(treat|reduc)\w* (skin )?sagging\b"),
    16: (r"皺紋填補|消除(皺紋|細紋|表情紋|法令紋|魚尾紋|伸展紋)",
         r"\b(eliminat|eras|remov|get rid of)\w* (all )?(wrinkles|fine lines|expression lines|crow'?s feet|stretch ?marks)\b|\bwrinkle fill"),
    17: (r"微針滾輪|雷射|鐳射|雷\(鐳\)射|光療|微晶瓷|鑽石微雕",
         r"\bmicro-?needl|\bmicrodermabrasion\b|\blaser (treatment|therapy|effect|results?)\b|\blight therapy\b"),
    18: (r"生髮|毛髮生長|(促進|刺激)毛髮生長", r"\bhair (re)?growth\b|\bgrows? (new )?hair\b"),
    19: (r"睫毛(\(毛髮\)|（毛髮）)?增多|毛髮增多", r"\blash growth\b|\bgrows? (your )?(eye)?lashes\b|\bmore (eye)?lashes\b"),
    20: (r"藥用|藥皂|藥水|藥劑", r"\bmedicated\b|\bmedicinal\b"),
}

DISEASE = (
    rf"^(?!.*({ORAL})).*(治療|治癒|根治|痊癒|療效|疾病|濕疹|異位性皮膚炎|皮膚炎|乾癬|牛皮癬|香港腳|足癬|灰指甲|脂漏性|酒糟|白斑症|富貴手"
    r"|\btreats?\b|\btreating\b|\bcures?\b|\bheals?\b|\btherapeutic\b|\bdiseases?\b|\beczema\b|\bpsoriasis\b"
    r"|\bdermatitis\b|\brosacea\b|athlete'?s foot\b|\bvitiligo\b)"
)
DRUG = r"醫療級|藥品級|醫療器材|\bmedical device\b|\bdrug\b|\bclinical[- ]grade\b"

# Annex 2 wording marked *1: allowed with objective, impartial test data.
EVIDENCE = (r"抗屑|抗痘|抗菌|(幫助|改善|淡化|調理)(黑眼圈|熊貓眼|泡泡眼)"
            r"|\banti-?dandruff\b|\banti-?acne\b|\banti-?bacterial\b|\bdark circles\b|\bpuffy eyes\b")

# Annex 3 groups: (label, quote lines, Chinese pattern, English pattern)
ANNEX3 = [
    ("Caries and enamel (fluoride, total fluorine 1500 ppm or less, or another ingredient with these effects)",
     ["一、氟化物（總含氟量", "1.幫助預防齲齒/蛀牙", "3.強化琺瑯質/強健牙齒/強健琺瑯質/增強琺瑯質", "4.抗酸蝕"],
     r"齲齒|蛀牙|琺瑯質|強健牙齒|抗酸蝕|牙齦問題|固齒護齦|強健牙齦|牙齦\(組織\)",
     r"\bcavit(y|ies)\b|\bcaries\b|\benamel\b|\bacid erosion\b"),
    ("Tooth sensitivity (potassium citrate 5.53% or less, potassium nitrate 5% or less, or another ingredient)",
     ["2.幫助緩解(舒緩)敏感性牙齒的疼痛(酸痛)", "3.減低敏感性牙齒疼痛", "4.抗敏感"],
     r"敏感性牙齒|牙齒因冷、?熱、?碰觸|抗敏感",
     r"\bsensitive teeth\b|\b(tooth|dental|dentin) (hyper)?sensitivity\b"),
    ("Plaque and gums (triclosan 0.3% or less, or another ingredient)",
     ["1.減少牙菌斑/抑制牙菌斑", "6.減少牙齦炎之發生率", "7.減少牙結石之發生率"],
     r"(減少|抑制)牙菌斑|牙齦炎|牙結石|牙齦出血|牙齦流血|牙齦護理|減少牙齦問題|口腔問題之發生率|細菌滋生之發生率",
     r"\bgingivitis\b|\btartar\b|\bbleeding gums\b|\b(reduc|prevent|fight)\w* plaque\b"),
]
ANNEX3_RULE = ("Allowed only for non-medicated toothpaste and mouthwash, with the note \"配合正確刷牙習慣\" "
               "(with correct brushing habits) and objective, impartial scientific evidence in the product "
               "information file (Annex 3 note)")


def nfkc(t: str) -> str:
    return unicodedata.normalize("NFKC", t)


def flat(t: str) -> str:
    return re.sub(r"\s+", "", nfkc(t))


def items(annex: int):
    """Numbered items of Annex 1 or 4 as printed (continuation lines joined)."""
    text = (SRC / f"claims-annex{annex}-2019.txt").read_text()
    body = text.split("註：")[0]
    out, cur = {}, None
    for line in body.splitlines():
        m = re.match(r"^(\d+)\.\s*(.*)$", line.strip())
        if m and int(m.group(1)) == (cur or 0) + 1:
            cur = int(m.group(1))
            out[cur] = m.group(2).strip()
        elif cur and line.strip() and not re.fullmatch(r"\d+", line.strip()):
            out[cur] += line.strip()
    return out


def annex2_phrases():
    """Annex 2 wording, item by item: the words right of x=228 (the third column; the first
    two columns end before it), grouped into printed lines."""
    html = subprocess.run(["pdftotext", "-bbox", str(SRC / "claims-annex2-2019.pdf"), "-"],
                          check=True, capture_output=True, text=True).stdout
    entries, cur = [], None
    for page in re.findall(r"<page.*?</page>", html, re.S):
        rows = {}
        for x0, y0, w in re.findall(r'<word xMin="([\d.]+)" yMin="([\d.]+)"[^>]*>([^<]+)</word>', page):
            if float(x0) >= 228:
                rows.setdefault(round(float(y0) / 4), []).append((float(x0), nfkc(w)))
        for _, ws in sorted(rows.items()):
            line = " ".join(w for _, w in sorted(ws)).strip()
            if re.fullmatch(r"\d+", line) or line.startswith("通常得使用") or "始得宣稱" in line:
                continue
            if line.startswith("註"):
                cur = None
                continue
            start = re.match(r"^(\d+)\s*\.\s*(.*)$", line)
            if start:
                cur = [start.group(2)]
                entries.append(cur)
            elif cur is not None:
                cur.append(line)
    phrases = []
    for e in entries:
        text = re.sub(r"\*\d", "", "".join(e)).replace(" ", "")
        if "其他類似之詞句" in text or not text:
            continue
        phrases.append(text)
    return phrases


def card(cid, target, status, patterns, citation, text, quotes, **extra):
    c = {"id": cid, "markets": ["TW_TFDA"], "kind": "CLAIM", "target": target, "ruleStatus": status,
         "claimPatterns": patterns, "citation": citation, "text": text, "sourceUrl": URL,
         "effectiveDate": EFFECTIVE, "lastVerified": VERIFIED, "sourceQuotes": quotes, "noSoftening": True}
    c.update(extra)
    return c


def main():
    a1, a4 = items(1), items(4)
    assert sorted(a1) == list(range(1, 35)) and sorted(a4) == list(range(1, 21)), (len(a1), len(a4))
    cards = []
    for n, (zh, en) in ANNEX1.items():
        cards.append(card(
            f"tw-claim-a1-{n}", a1[n], "BANNED", [zh + (f"|{en}" if en else "")], f"{CITE} Annex 1/{n}",
            f"'{a1[n]}' is wording on physiological function or body structure, which counts as false or "
            f"exaggerated for a cosmetic in Taiwan ({CITE} Art.3(4), Annex 1 item {n}; Cosmetic Hygiene and "
            f"Safety Act Art.10(1)).", [a1[n]]))
    for n, (zh, en) in ANNEX4.items():
        note = (" The transition for products made before the Act took effect ended in 2024 (Annex 4 note)."
                if n == 20 else "")
        cards.append(card(
            f"tw-claim-a4-{n}", re.sub(r"\*\d", "", a4[n]), "BANNED", [zh + (f"|{en}" if en else "")],
            f"{CITE} Annex 4/{n}",
            f"'{re.sub(r'[*]\d', '', a4[n])}' is medical-efficacy wording, not allowed for a cosmetic in Taiwan "
            f"({CITE} Art.5(1), Annex 4 item {n}; Cosmetic Hygiene and Safety Act Art.10(2)).{note}", [a4[n]]))
    cards.append(card(
        "tw-claim-art5-1", "Prevention, relief, diagnosis or treatment of disease", "BANNED", [DISEASE],
        f"{CITE} Art.5(1)",
        f"Claims to prevent, relieve, diagnose or treat a disease, syndrome or symptom are medical efficacy, "
        f"not allowed for a cosmetic in Taiwan ({CITE} Art.5(1); Cosmetic Hygiene and Safety Act Art.10(2)).",
        ["涉及預防、減輕、診斷或治療疾病、疾病症候群或症狀"]))
    cards.append(card(
        "tw-claim-art5-2", "Drug or medical-device efficacy", "BANNED", [DRUG], f"{CITE} Art.5(2)",
        f"Claims of a drug's or medical device's efficacy, or wording of the same meaning, are medical efficacy, "
        f"not allowed for a cosmetic in Taiwan ({CITE} Art.5(2)).", ["涉及藥品或醫療器材之效能或同等意義詞句"]))
    cards.append(card(
        "tw-claim-a2-evidence", "Annex 2 wording marked *1 (anti-dandruff, anti-acne, antibacterial, dark circles)",
        "RESTRICTED", [EVIDENCE], f"{CITE} Annex 2 note 1",
        f"This wording is allowed for a cosmetic in Taiwan only with objective and impartial test data "
        f"({CITE} Art.4, Annex 2 items marked *1, note 1); anti-acne also needs scientific evidence in the "
        f"product information file (note 2). Confirm the data exist.",
        ["去除多餘油脂、控油、抗屑*1", "抗菌*1", "註一：註記「*1」者，特別應具備客觀且公正試驗數據佐證，始得宣稱。"]))
    for i, (label, quotes, zh, en) in enumerate(ANNEX3, 1):
        cards.append(card(
            f"tw-claim-a3-{i}", label, "RESTRICTED", [zh + "|" + en], f"{CITE} Annex 3/{i}",
            f"{label}: an oral-care ingredient claim. {ANNEX3_RULE} ({CITE} Art.4, Annex 3).",
            quotes, fields=["ORAL_HYGIENE"]))
    (OUT / "claims.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    phrases = annex2_phrases()
    (OUT / "claims-annex2-phrases.json").write_text(json.dumps(phrases, ensure_ascii=False, indent=1) + "\n")
    lines = [
        "# Taiwan claims: review list (step 4.2)", "",
        f"Source: {CITE} (化粧品標示宣傳廣告涉及虛偽誇大或醫療效能認定準則, MOHW 2019-06-04, in force 2019-07-01, "
        f"unamended) and its 4 annexes. {len(cards)} cards; {len(phrases)} Annex 2 items extracted for the tests.", "",
        "Interpretive choices:",
        "- Annex 1 (34 items, false or exaggerated) and Annex 4 (20 items, medical efficacy) FAIL, one card per item, "
        "matched on the printed Chinese wording. The English patterns are my reading of the same items.",
        "- Art.5(1) disease wording (treat, cure, heal, therapeutic, disease names such as eczema, psoriasis, "
        "dermatitis, rosacea) FAILs. The disease names are my reading of the article; the criteria list none.",
        "- Art.5(2) drug or medical-device efficacy (drug, medical device, 醫療級, 藥品級) FAILs.",
        "- Annex 2 wording PASSes (no card). Items marked *1 (抗屑, 抗痘, 抗菌, 改善黑眼圈 / 泡泡眼) WARN: allowed "
        "only with objective, impartial test data. Annex 2 note 6 lets wording be used across product types, so "
        "Annex 2 is not limited by category.",
        "- Annex 3 oral-care claims (caries and enamel; tooth sensitivity; plaque and gums) WARN in oral products "
        "with the conditions (配合正確刷牙習慣, evidence, ingredient limits) and FAIL in other categories.",
        "- Oral claims are kept out of the Art.5(1) disease card and Annex 4 item 10 (疼痛): Annexes 2 and 3 allow "
        "'降低牙周病發生率', '減少牙齦炎之發生率' and '減低敏感性牙齒疼痛' for toothpaste.",
        "- Annex 4 item 13 '除毛、脫毛' (hair removal) FAILs as printed, also for depilatory products.",
        "- Annex 4 item 20 '藥用、藥皂' : the transition marked *1 ended five years after the Act took effect "
        "(2024-07-01), so it FAILs now.",
        "- Softened wording does not lower these to WARN (noSoftening), as for Japan and Korea.",
        "- Not covered: Art.2 overall impression (images, sounds, product names read together), Art.3(1)-(3) "
        "(untrue, unsupported, outside the cosmetic definition) beyond the listed wording, whether the evidence "
        "for *1 / Annex 3 claims exists, and the '配合正確刷牙習慣' note on Annex 2 item 14 claims.", "",
        "## Patterns", "",
        *[f"- {c['citation']}: {c['target']} | `{c['claimPatterns'][0]}`" for c in cards], "",
    ]
    (OUT / "claims-review.md").write_text("\n".join(lines))
    print(f"{len(cards)} cards; annex 2 phrases {len(phrases)}")


if __name__ == "__main__":
    main()
