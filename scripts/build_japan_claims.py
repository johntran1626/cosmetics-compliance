#!/usr/bin/env python3
"""Build Japan (JP_MHLW) claim rule cards.

Sources (saved in data/sources/japan/):
- efficacy-range-2011.pdf: MHLW notice 薬食発0721第1号 (2011-07-21), 化粧品の効能の範囲:
  the 56 efficacies a cosmetic may claim. Claims inside the 56 get no card (PASS).
- ad-standards-2017.pdf/.txt: 医薬品等適正広告基準 (MHLW notice 薬生発0929第4号, 2017-09-29).
  4-3(2): a cosmetic's efficacy wording may not exceed the 2011 range. 4-3(5): no guarantee of
  efficacy or safety. 4-3(6): no superlatives about efficacy or safety. 4-10: no endorsement by
  medical professionals, hospitals, pharmacies or other bodies.
- ad-standards-notes-2017.pdf/.txt: 医薬品等適正広告基準の解説及び留意事項等 (薬生監麻発0929第5号).
  The 薬用化粧品 efficacy range and the new-designated quasi-drug table (育毛剤, 腋臭防止剤,
  除毛剤, てんか粉類); cosmetics may also state makeup effects and how the product feels;
  "売上げNo.1" is not barred for cosmetics; patents fall under 4-10 even when true.

Quasi-drug efficacies -> RECLASSIFIES (WARN: needs approval as a quasi-drug, 医薬部外品).
Wording barred by the Standards -> BANNED (FAIL). Efficacies inside the 56 and the makeup
and feel wording the notes allow are left out of the patterns.

Outputs: data/rules/japan/claims.json, claims-review.md
Run: python3 -I scripts/build_japan_claims.py
"""
import json
import pathlib
import re
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data/sources/japan"
OUT = ROOT / "data/rules/japan"
VERIFIED = "2026-12-18"
QD = "Japan MHLW Ad Standards Notes quasi-drug range"
AD = "Japan MHLW Ad Standards"
URL = "https://www.mhlw.go.jp/stf/seisakunitsuite/bunya/kenkou_iryou/iyakuhin/koukokukisei/index.html"
QUASI = "quasi-drug (医薬部外品) approved by MHLW for that efficacy (PMD Act Art.14)"


def flat(t: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", t))


# (label, quotes, pattern)
QUASI_DRUG = [
    ("しみ・そばかす",
     ["日やけによるしみ・そばかすを防ぐ。（注１）", "「メラニンの生成を抑え、しみ、そばかすを防ぐ。」も認められ"],
     # Efficacy (37) "日やけによるシミ、ソバカスを防ぐ" is a cosmetic efficacy: left out.
     r"^(?!.*(日や?焼?けによる|sunburn|sun-induced)).*(メラニン|しみ|シミ|そばかす|ソバカス|美白|\bwhiten(ing|s)?\b|\bdark spots?\b|\bmelanin\b)"),
    ("にきび",
     ["あせも・しもやけ・ひび・あかぎれ・にきびを防ぐ。", "体臭・汗臭及びにきびを防ぐ。"],
     # Efficacy (18) "（洗浄により）ニキビ、アセモを防ぐ（洗顔料）": left out when the claim is about washing.
     r"^(?!.*(洗浄|洗顔|洗い|wash|cleans)).*(にきび|ニキビ|面皰|\bacne\b|\bblemish(es)?\b|\bbreakouts?\b)"),
    ("しもやけ・ひび・あかぎれ・かみそりまけ・ほてり",
     ["あせも・しもやけ・ひび・あかぎれ・にきびを防ぐ。", "かみそりまけを防ぐ。", "日やけ・雪やけ後のほてりを防ぐ。"],
     r"しもやけ|あかぎれ|ひび.{0,2}(を防|割れ)|かみそり ?まけ|カミソリ ?負け|剃刀負け|ほてり|\brazor (burn|bumps)\b|\bchilblains?\b"),
    ("ふけ・かゆみを防ぐ",
     ["ふけ、かゆみを防ぐ。"],
     # Cosmetics may say フケ、カユミがとれる / を抑える (efficacies 11, 12).
     r"(ふけ|フケ|かゆみ|カユミ|痒み)(、|・|や|と)?(ふけ|フケ|かゆみ|カユミ|痒み)?を?(防ぐ|予防)|\b(prevents?|anti)[- ]?dandruff\b"),
    ("腋臭防止剤",
     ["わきが（腋臭）、皮膚汗", "臭、制汗。"],
     r"制汗|わきが|腋臭|(体臭|汗臭|汗のにおい).{0,4}(を?防|予防)|\bantiperspirant\b|\b(prevents?|stops?) (body|sweat|underarm) odou?r\b"),
    ("殺菌・消毒",
     ["皮膚の清浄・殺菌・消毒。"],
     r"殺菌|消毒|除菌|\bantibacterial\b|\bdisinfect|\bsteriliz|\bkills? (germs|bacteria)\b"),
    ("育毛剤",
     ["育毛、薄毛、かゆみ、", "脱毛の予防、毛生促進、", "発毛促進、ふけ、病後・", "産後の脱毛、養毛。"],
     r"育毛|薄毛|発毛|養毛|毛生|脱毛の?(予防|防止)|抜け毛.{0,4}(防|予防|減)|\bhair ?(re)?growth\b|\bhair ?loss\b|\bthinning hair\b"),
    ("除毛剤",
     ["５．除毛剤", "除毛。"],
     r"^(?!.*(剃|シェービング|shav|wax)).*(除毛|\bdepilat|\bhair remov)"),
    ("てんか粉類",
     ["あせも、おしめ（おむ", "つ）かぶれ、ただれ、", "股ずれ、かみそりまけ。"],
     # (35) あせもを防ぐ（打粉） and (18) アセモ are cosmetic efficacies: only the others.
     r"おむつかぶれ|おしめかぶれ|ただれ|股ずれ|\bdiaper rash\b|\bnappy rash\b|\bchafing\b"),
]

# (citation suffix, label, quotes, pattern, source file)
STANDARDS = [
    ("4-3(2): outside the 56 efficacies",
     "Efficacy beyond the cosmetic range (pharmacological or medical effect)",
     ["承認を要しない化粧品の効能効果についての表現は、平成23年", "７月21日薬食発第0721第１号医薬食品局長通知「化粧品の効能の範囲の",
      "改正について」に定める範囲をこえてはならない。", "よる効能効果の表現はできない。"],
     # Wrinkles: only (56) 乾燥による小ジワを目立たなくする and the makeup effect 目立たなく見せる are allowed.
     r"^(?!.*(乾燥による小ジワ|乾燥による小じわ|目立たなく見せる|fine lines (caused by|due to|from) dry)).*((しわ|シワ|皺|wrinkles?).{0,6}(改善|減ら|消|なくす|取る|伸ば|reduc|eliminat|eras|remov|improv|smooth)|(改善|reduc|eliminat).{0,6}(しわ|シワ|皺|wrinkles?)|\banti[- ]?wrinkle\b)"
     r"|治る|治す|治療|治癒|根治|全快|完治|\bcures?\b|\bheals?\b|\btreats? (acne|eczema|psoriasis|dermatitis)\b"
     r"|アトピー|湿疹|皮膚炎|乾癬|\beczema\b|\bpsoriasis\b|\bdermatitis\b"
     r"|抗炎症|炎症を(抑え|鎮め)|\banti[- ]?inflammatory\b"
     r"|細胞.{0,4}(再生|活性|活性化|修復)|肌の?再生|\b(cell|skin) (regeneration|renewal|repair)\b"
     r"|若返|\brejuvenat"
     r"|脂肪.{0,4}(燃焼|分解)|痩せ|やせる|\bfat[- ]?burn|\bslimming\b"
     r"|血行(促進|を良く)|\bblood circulation\b",
     "ad-standards-2017.txt"),
    ("4-3(5): guarantee of efficacy or safety",
     "Guarantee of efficacy or safety",
     ["「全快する」等又は「安全性は確認済み」、「副作用の心配はない」等の表"],
     r"副作用.{0,6}(ない|なし|心配はない|少ない)|安全性は確認済み|絶対(に)?安全|100 ?% ?安全|必ず効|効果を保証|\bno side effects\b|\b(100 ?%|completely|totally|absolutely) safe\b|\bguaranteed (results|effect)\b",
     "ad-standards-notes-2017.txt"),
    ("4-3(6): superlative",
     "Superlative about efficacy or safety",
     ["「最高のききめ」、「無類のききめ」、", "「世界一を誇る○○ＫＫの○○」、「売上げＮｏ．１（注）」等の表現は認め",
      "（注）新指定医薬部外品以外の医薬部外品及び化粧品を除く。", "「比類なき安全性」、「絶対安全」等のような最大級の表現は認められな",
      "効能効果の表現で「強力な・・・」、 「強い・・・」の表現は、原則とし"],
     # Sales No.1 is not barred for cosmetics (note to 4-3(6)(1)).
     r"最高の(きき|効)|無類の|世界一|比類なき|最強|強力な|\bmost effective\b|\bbest results\b|\bunrivall?ed\b|\bworld'?s best\b",
     "ad-standards-notes-2017.txt"),
    ("4-10: endorsement",
     "Endorsement by medical professionals, hospitals, pharmacies or other bodies; patents",
     ["医薬関係者、理容師、美容師、病院、診療所、薬局、その他医薬品等の効能",
      "特許に関する表現は、事実であっても本項に抵触し、事実でない場合は"],
     r"(医師|皮膚科医?|歯科医|薬剤師|病院|クリニック|薬局|美容師|学会).{0,6}(推薦|推奨|おすすめ|お勧め|公認|監修|指導|愛用|選用)"
     r"|特許|\bpatent(ed)?\b|\b(dermatologist|doctor|physician|pharmacist)[- ](recommended|approved|endorsed)\b|\brecommended by (dermatologists|doctors)\b",
     "ad-standards-notes-2017.txt"),
]


def main():
    texts = {f: flat((SRC / f).read_text()) for f in ("ad-standards-2017.txt", "ad-standards-notes-2017.txt")}
    notes = texts["ad-standards-notes-2017.txt"]
    cards = []
    for i, (label, quotes, pattern) in enumerate(QUASI_DRUG, start=1):
        for q in quotes:
            assert flat(q) in notes, q
        re.compile(pattern)
        cards.append({
            "id": f"jp-claim-qd-{i}", "markets": ["JP_MHLW"], "kind": "CLAIM", "target": label,
            "ruleStatus": "RECLASSIFIES", "reclassifiesAs": QUASI, "claimPatterns": [pattern],
            "citation": f"{QD}: {label}",
            "text": f"'{label}' is a quasi-drug (医薬部外品) efficacy in Japan, not one of the 56 cosmetic efficacies (MHLW Proper Advertising Standards notes, 2017: 薬用化粧品 and new-designated quasi-drug ranges; efficacy range notice 2011).",
            "sourceUrl": URL, "effectiveDate": "2017-09-29", "lastVerified": VERIFIED,
            "sourceQuotes": quotes, "noSoftening": True,
        })
    for i, (section, label, quotes, pattern, src) in enumerate(STANDARDS, start=1):
        for q in quotes:
            assert flat(q) in texts["ad-standards-2017.txt"] + texts["ad-standards-notes-2017.txt"], q
        re.compile(pattern)
        cards.append({
            "id": f"jp-claim-ad-{i}", "markets": ["JP_MHLW"], "kind": "CLAIM", "target": label,
            "ruleStatus": "BANNED", "claimPatterns": [pattern],
            "citation": f"{AD} {section}",
            "text": f"{label}: not allowed in cosmetic labeling or advertising in Japan (MHLW Proper Advertising Standards 2017, {section.split(':')[0]}; PMD Act Art.66).",
            "sourceUrl": URL, "effectiveDate": "2017-09-29", "lastVerified": VERIFIED,
            "sourceQuotes": quotes, "noSoftening": True,
        })

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "claims.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# Japan claims: review list (step 3.2, Japan)",
        "",
        f"Sources: MHLW efficacy range notice 2011 (56 efficacies); MHLW Proper Advertising Standards 2017 and its notes. {len(QUASI_DRUG)} quasi-drug cards, {len(STANDARDS)} Standards cards.",
        "",
        "Interpretive choices:",
        "- The 56 efficacies, makeup effects ('小じわを目立たなく見せる') and feel ('清涼感を与える') get no card: PASS. Claims outside all cards also PASS: the checker cannot list every wording outside the 56 (noted as not covered).",
        "- Quasi-drug efficacies from the notes' 薬用化粧品 table and the new-designated quasi-drug table give WARN: the product needs quasi-drug approval. Citation: 'Japan MHLW Ad Standards Notes quasi-drug range: <efficacy as printed>'.",
        "- 美白 / whitening and dark spots go to the quasi-drug spot card (WARN), unless the claim is the cosmetic efficacy (37) about spots from sunburn.",
        "- Acne claims go to the quasi-drug card unless they are about washing (efficacy 18, face wash).",
        "- Dandruff: 'フケ、カユミがとれる / を抑える' are cosmetic efficacies (11, 12); only '防ぐ / 予防' is quasi-drug.",
        "- Wrinkles: only efficacy (56) '乾燥による小ジワを目立たなくする' and the makeup wording '目立たなく見せる' pass; other wrinkle improvement FAILs as outside the cosmetic range (4-3(2)). Products individually approved as quasi-drugs with a wrinkle efficacy exist, but the sources here do not list that efficacy, so it is not given a WARN route.",
        "- Disease names, cure words, anti-inflammatory, cell regeneration, rejuvenation, fat-burning and blood circulation are treated as outside the cosmetic range (4-3(2), notes 4-3(2)(5): no pharmacological efficacy beyond the list). These words are my reading of that rule; the sources do not list them.",
        "- Guarantees (4-3(5)), superlatives (4-3(6)) and endorsements including patents (4-10) FAIL, with the examples printed in the notes. Sales 'No.1' is not barred for cosmetics.",
        "- Softened wording does not lower these to WARN (noSoftening). English patterns are my reading of the same claims.",
        "- Not covered: before/after images, testimonials, speed-of-effect wording, comparisons with other products, and whether a product is in fact an approved quasi-drug.",
        "",
    ]
    (OUT / "claims-review.md").write_text("\n".join(lines))
    print(f"japan claims: {len(cards)} ({len(QUASI_DRUG)} quasi-drug, {len(STANDARDS)} standards)")


if __name__ == "__main__":
    main()
