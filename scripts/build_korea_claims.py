#!/usr/bin/env python3
"""Build South Korea (KR_MFDS) claim rule cards.

Sources (saved in data/sources/korea/):
- enforcement-rule.html: Cosmetics Act Enforcement Rule (화장품법 시행규칙), Prime Minister
  Ordinance 2176, in force 2026-11-27. Art.2 lists the 11 kinds of functional cosmetics
  (기능성화장품), which need MFDS review or a report before sale (Cosmetics Act Art.4).
  Annex 5 (enforcement-rule-annex5.pdf/.txt): no labeling or advertising that may be mistaken
  for a drug (2.가) or for a functional cosmetic when the product is not one (2.나).
- ad-guideline-2026.pdf/.txt: MFDS 화장품 표시·광고 관리 지침 (민원인안내서, 안내서-0086-08,
  2026-11-30). Annex 1 lists prohibited expressions under Cosmetics Act Art.13(1); Annex 2
  lists claims that are allowed with substantiation. Its note 4: the same words in English or
  another language are judged the same way.

Functional claims -> RECLASSIFIES (WARN: needs functional-cosmetic review or report).
Prohibited expressions -> BANNED (FAIL). Where Annex 1 states an exception (a functional
cosmetic's reviewed wording, or an Annex 2 substantiated wording), the pattern leaves that
wording out; an exception that depends on facts the checker does not have keeps the ban as a
condition (WARN).

Outputs: data/rules/korea/claims.json, claims-review.md
Run: python3 -I scripts/build_korea_claims.py
"""
import html
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "data/sources/korea"
OUT = ROOT / "data/rules/korea"
VERIFIED = "2026-12-18"
FUNC = "Korea Cosmetics Act Enforcement Rule"
AD = "Korea MFDS Ad Guideline"
RULE_URL = "https://www.law.go.kr/LSW/lsInfoP.do?lsiSeq=292311"
AD_URL = "https://www.mfds.go.kr/brd/m_1060/view.do?seq=16018"
REVIEW = "functional cosmetic (기능성화장품) with MFDS review or report before sale (Cosmetics Act Art.4)"


def flat(t: str) -> str:
    return re.sub(r"\s+", "", t)


def rule_text() -> str:
    s = (SRC / "enforcement-rule.html").read_text(encoding="utf-8", errors="ignore")
    s = re.sub(r"<script.*?</script>|<style.*?</style>", "", s, flags=re.S)
    return flat(html.unescape(re.sub(r"<[^>]+>", " ", s)))


# ---- Functional cosmetics: Enforcement Rule Art.2 ----
# English words: those printed in the guideline (whitening, wrinkle, UV) plus common English
# forms of each Art.2 item (guideline note 4). Listed in claims-review.md.
FUNCTIONAL = [
    ("1)-(2", "Whitening (미백)",
     ["피부의 미백에 도움을 주는 기능을 가진 화장품"],
     r"미백|화이트닝|\bwhiten(ing|s)?\b|\bskin[- ]?whitening\b|(기미|주근깨).*완화에 도움"),
    ("3", "Wrinkle improvement (주름 개선)",
     ["피부에 탄력을 주어 피부의 주름을 완화 또는 개선하는 기능을 가진 화장품"],
     r"주름.{0,6}(개선|완화)|링클|\bwrinkles?\b"),
    ("4", "Tanning (피부를 곱게 태워주는)",
     ["강한 햇볕을 방지하여 피부를 곱게 태워주는 기능을 가진 화장품"],
     r"선탠|태닝|곱게 태워|\bsun ?tan(ning)?\b"),
    ("5", "UV protection (자외선 차단)",
     ["자외선을 차단 또는 산란시켜 자외선으로부터 피부를 보호하는 기능을 가진 화장품"],
     r"자외선.{0,4}(차단|보호|산란)|\buv\b.{0,12}(차단|protect|block|filter|defen[cs]e)|\bspf ?\d|\bpa ?\+|\bsunscreen\b|\bsun ?(block|protection)\b|\bbroad[- ]spectrum\b"),
    ("6", "Hair colour change (모발의 색상 변화)",
     ["모발의 색상을 변화", "일시적으로 모발의 색상을 변화시키는 제품은 제외한다"],
     r"^(?!.*(일시적|temporary|wash[- ]?out|보호|유지|염색모|염색 ?(한|된|후)|protect|preserv|maintain|lock|keep|safe for|color[- ]treated|colou?red hair)).*(염모|염색|탈색|탈염|\bhair ?(dye|colou?r(ing|ant)?|bleach)\b)"),
    ("7", "Hair removal (체모 제거)",
     ["체모를 제거하는 기능을 가진 화장품", "물리적으로 체모를 제거하는 제품은 제외한다"],
     r"^(?!.*(면도|왁스|wax|shav|물리적)).*(제모|체모.{0,4}제거|\bdepilat|\bhair remov)"),
    ("8", "Relief of hair-loss symptoms (탈모 증상 완화)",
     ["탈모 증상의 완화에 도움을 주는 화장품"],
     r"탈모 ?증상.{0,6}완화|빠지는 모발.{0,4}감소|\bhair ?loss\b|\bhair fall\b"),
    ("9", "Relief of acne-prone skin (여드름성 피부 완화)",
     ["여드름성 피부를 완화하는 데 도움을 주는 화장품", "인체세정용 제품류로 한정한다"],
     r"여드름성 ?피부.{0,4}완화|\bacne[- ]prone skin\b.{0,20}(relie|sooth|calm|improv)|\bacne (care|relief)\b"),
    ("10", "Skin barrier and itch (피부장벽, 가려움 개선)",
     ["피부장벽(피부의 가장 바깥 쪽에 존재하는 각질층의 표피를 말한다)의 기능을 회복하여 가려움 등의 개선에 도움을 주는 화장품"],
     r"피부 ?장벽.{0,12}(회복|가려움)|가려움.{0,12}피부 ?장벽|\b(skin )?barrier\b.{0,20}\b(itch|restor|repair)"),
    ("11", "Stretch marks (튼살 붉은 선)",
     ["튼살로 인한 붉은 선을 엷게 하는 데 도움을 주는 화장품"],
     r"튼살.{0,12}붉은 ?선|\bstretch ?marks?\b"),
]

# ---- Prohibited expressions: guideline Annex 1 ----
# (label as printed, quotes, pattern, condition or None, section)
D1 = "Art.13(1)1: may be mistaken for a drug"
D2 = "Art.13(1)2: may be mistaken for a functional cosmetic"
D4 = "Art.13(1)4: misleading"
PROHIBITED = [
    ("아토피", ["아토피"], r"아토피|\batop(ic|y)\b|\beczema\b", None, D1),
    ("모낭충", ["모낭충"], r"모낭충|\bdemodex\b", None, D1),
    ("건선, 소양증", ["건선", "소양증"], r"건선|소양증|\bpsoriasis\b|\bpruritus\b", None, D1),
    ("살균·소독", ["살균", "소독"], r"살균|소독|\bdisinfect|\bsteriliz", None, D1),
    ("항염·진통, 통증 경감, 근육 이완", ["항염", "진통", "통증 경감", "근육 이완"],
     r"항염|진통|통증|근육 ?이완|\banti[- ]?inflammat|\bpain ?relie|\bmuscle relax", None, D1),
    ("해독, 이뇨, 항암", ["해독", "이뇨", "항암"], r"해독|이뇨|항암|\bdiuretic\b|\banti[- ]?cancer\b", None, D1),
    ("항진균·항바이러스", ["항진균", "항바이러스"], r"항진균|항바이러스|\bantifungal\b|\banti[- ]?viral\b", None, D1),
    ("면역 강화, 항알레르기", ["면역 강화, 항알레르기"], r"면역|항알레르기|\bimmun|\banti[- ]?allerg", None, D1),
    ("찰과상, 화상 치료·회복", ["찰과상, 화상 치료"], r"찰과상|화상 ?(치료|회복)|\bburns?\b.{0,10}(heal|treat)", None, D1),
    ("기저귀 발진", ["기저귀 발진"], r"기저귀 ?발진|\bdiaper rash\b|\bnappy rash\b", None, D1),
    ("검버섯, 사마귀, 쥐젖, 곤지름, 질염, 헤르페스, 무좀, 백선, 비염, 지루성 두피염",
     ["검버섯(지루각화증), 사마귀, 쥐젖", "곤지름(콘딜로마), 질염, 헤르페스", "무좀, 백선", "비염", "지루성 두피염"],
     r"검버섯|사마귀|쥐젖|곤지름|질염|헤르페스|무좀|백선|비염|지루성 ?(두피염|피부염)|\bwarts?\b|\bherpes\b|\bathlete'?s foot\b|\bseborrh?eic dermatitis\b",
     None, D1),
    # Exceptions: a reviewed functional wording (Art.2(9)) and Annex 2 "여드름성 피부에 사용에 적합".
    ("여드름", ["여드름", "단, 기능성화장품의 심사(보고)된", "‘효능효과’ 표현 또는 [별표2] 1.에"],
     r"^(?!.*(가려|conceal|cover)).*(여드름(?!성 ?피부.{0,4}(완화|에 사용에 적합|사용에 적합))|\bacne\b(?![- ]prone))", None, D1),
    # Exception: Annex 2 "기미, 주근깨 완화에 도움" (whitening functional review).
    ("기미, 주근깨", ["기미, 주근깨(과색소침착증)"],
     r"^(?!.*완화에 도움).*(기미|주근깨|과색소침착)|\bfreckles?\b|\bmelasma\b", None, D1),
    ("항균", ["항균"], r"항균|\banti[- ]?bacterial\b|\bantimicrobial\b",
     "항균: allowed only as a substantiated claim for body-cleansing products (인체세정용 제품, guideline Annex 2), and never as a comparison based on triclosan or triclocarban in liquid soap",
     D1),
    ("임신선, 튼살", ["임신선, 튼살"], r"임신선|^(?!.*붉은 ?선).*튼살", None, D1),
    ("피부 독소를 제거한다(디톡스, detox)", ["독소를", "제거한다(디톡스,", "detox)"], r"디톡스|독소.{0,6}제거|\bdetox", None, D1),
    ("흉터, 흔적 제거", ["상처로", "인한 반흔을 제거 또는", "의 흔적을 없애준다."],
     r"^(?!.*가려).*(흉터|반흔|흔적).{0,8}(제거|없애|완화)|\bscars?\b.{0,12}(remov|fad|eras)", None, D1),
    # Exceptions: temporary relief through moisturizing; a reviewed functional wording (Art.2(10)).
    ("가려움을 완화, 개선, 해결한다", ["가려움을 완화, 개선, 해결한다."],
     r"^(?!.*(보습.*일시적|일시적.*보습|피부 ?장벽)).*가려움|^(?!.*(moistur|hydrat).*(temporar)).*\b(anti[- ]?itch|relieves? itch)", None, D1),
    ("홍조, 홍반, 뾰루지 개선", ["홍조, 홍반을 개선, 제거한다.", "뾰루지를 개선한다."],
     r"홍조|홍반|뾰루지|\brosacea\b|\berythema\b", None, D1),
    # Exceptions: Annex 2 "피부장벽 손상의 개선에 도움", "모발의 손상을 개선한다".
    ("손상 치료·회복·복구", ["손상을 치료하거나 회복 또는", "복구한다."],
     r"^(?!.*(피부 ?장벽 ?손상의 개선|모발의? 손상)).*손상.{0,6}(치료|회복|복구)", None, D1),
    # Exceptions: Annex 2 substantiated wording (피부노화 완화, 일시적 셀룰라이트 감소, 붓기 완화, 다크서클 완화).
    ("피부노화, 셀룰라이트, 붓기, 다크서클", ["피부노화", "셀룰라이트", "붓기", "다크서클"],
     r"^(?!.*(피부 ?노화 ?(지수 ?감소|징후 ?감소|완화)|일시적 ?셀룰라이트 ?감소|붓기 ?완화|다크서클 ?완화)).*(피부 ?노화|셀룰라이트|붓기|다크서클)",
     None, D1),
    ("피부구성 물질 증가, 감소 또는 활성화", ["물질(예 : 효소, 콜라겐", "등)을 증가, 감소 또는 활성화시"],
     r"(콜라겐|효소|엘라스틴).{0,8}(증가|감소|활성|생성|합성)|\b(collagen|elastin)\b.{0,12}(boost|increas|stimulat|production|synthes)",
     "Collagen or enzyme increase is allowed only for a wrinkle functional cosmetic whose MFDS review data (or separate substantiation) covers it (guideline Annex 2, 1.)",
     D1),
    ("발모·육모·양모", ["발모·육모·양모", "모발 등의 성장을 촉진 또는 억제", "속눈썹, 눈썹이 자란다."],
     r"발모|육모|양모(?!지)|모발.{0,4}(성장|두께)|(속눈썹|눈썹).{0,4}자란|\bhair (re)?growth\b|\bgrows? (hair|lashes|brows)\b|\blash growth\b", None, D1),
    ("탈모방지, 탈모치료", ["탈모방지, 탈모치료"], r"탈모 ?(방지|치료|예방)|\b(prevents?|stops?|treats?) hair ?loss\b|\banti[- ]?hair ?loss\b", None, D1),
    ("혈액순환", ["혈액순환"], r"혈액 ?순환|혈행|\bblood circulation\b", None, D1),
    ("피부재생, 세포 재생", ["피부재생, 세포 재생"], r"(피부|세포) ?재생|\b(skin|cell(ular)?) regenerat", None, D1),
    ("호르몬, 유익균, 질 내 산도, 땀 억제, 세포 성장·활력, 유전자(DNA) 활성화",
     ["호르몬 분비촉진 등 내분비 작용", "유익균의 균형 보호", "질 내 산도 유지, 질염 예방", "땀 발생을 억제한다.", "세포 성장을 촉진한다."],
     r"호르몬|유익균|질 ?내 ?산도|땀.{0,4}억제|세포 ?(성장|활력|활성)|유전자|dna|\bhormon", None, D1),
    ("다이어트, 체중감량", ["다이어트, 체중감량"], r"다이어트|체중 ?감량|\bdiet\b|\bweight ?loss\b|\blose weight\b", None, D1),
    ("피하지방 분해, 체형변화, 몸매 개선, 가슴 확대, 얼굴 크기",
     ["피하지방 분해", "체형변화", "가슴에 탄력을 주거나 확대시킨다.", "얼굴 크기가 작아진다."],
     r"지방 ?분해|체형 ?변화|몸매 ?개선|가슴.{0,6}(확대|탄력)|얼굴 ?크기|\bfat[- ]?burn|\bbreast (enlarg|firm)|\bslimming\b", None, D1),
    ("얼굴 윤곽개선, V라인, 이중턱 개선", ["얼굴 윤곽개선, V라인, 이중턱"],
     r"^(?!.*연출).*(윤곽 ?개선|v ?라인|이중턱|중안부 ?축소)", None, D1),
    ("메디슨(medicine), 드럭(drug), 코스메슈티컬, 치유", ["메디슨(medicine), 드럭(drug), 코스", "메슈티컬, 치유"],
     r"메디슨|드럭|코스메슈티컬|치유|\bmedicine\b|\bdrug\b|\bcosmeceutical|\bmedicated\b", None, D1),
    # Art.13(1)2: functional wording on a product that has not been reviewed is covered by the
    # functional cards (WARN, needs review). The ingredient wording below is banned outright.
    ("식약처 미백 고시 성분 함유 등 기능성 오인 원료 표현", ["‘식약처 미백 고시", "성분 OO 함유’ 등의 표현", "고기능성 OO"],
     r"식약처 ?(미백|주름|기능성) ?고시 ?성분|고기능성", None, D2),
    # Art.13(1)4
    ("병원용, 병원전용, 피부과전용, 피부과시술용, 약국용, 약국전용 화장품",
     ["병원용, 병원전용, 피부과전용, 피부", "과시술용, 약국용, 약국전용 화장품"],
     r"병원 ?(용|전용)|피부과 ?(전용|시술용)|약국 ?(용|전용)|\b(hospital|pharmacy|dermatologist)[- ]?(only|use|exclusive|grade)\b", None, D4),
    ("의사·병원·협회의 개발·추천·인증", ["아토피 협회 인증 화장품", "의사가 개발한 화장품", "병원에서 추천하는 안전한"],
     r"(의사|병원|의료기관|협회).{0,8}(개발|추천|인증|공동)|\bdoctor[- ]?(developed|recommended|formulated)\b", None, D4),
    ("배합금지 원료를 사용하지 않았다는 표현(무첨가, free 포함)", ["배합금지", "원료를 사용하지 않았", "다는 표현(무첨가, free 포함)"],
     r"무 ?스테로이드|無 ?스테로이드|\bsteroid[- ]?free\b|무 ?벤조피렌|\bbenzo\[?a\]?pyrene[- ]?free\b", None, D4),
    ("부작용이 전혀 없다, 먹을 수 있다, 명현현상", ["부작용이 전혀 없다.", "먹을 수 있다.", "일시적 악화(명현현상)가 있을 수"],
     r"부작용.{0,4}(전혀 )?없|먹을 ?수 ?있|명현|\bno side effects\b|\bedible\b", None, D4),
    ("지방볼륨생성, 보톡스, 시술, 의료기기", ["지방볼륨생성", "보톡스", "레이저, 카복시 등 시술 관련 표현", "의료기기,", "메디컬", "디바이스"],
     r"지방 ?볼륨|보톡스|레이저|카복시|의료 ?기기|메디컬 ?디바이스|\bbotox\b|\bmedical device\b", None, D4),
    ("체내 노폐물 제거", ["체내 노폐물 제거"], r"체내 ?노폐물", None, D4),
    ("필러(filler)", ["필러(filler)"], r"^(?!.*(채워|연출)).*(필러|\bfiller\b)", None, D4),
    ("인체 유래 줄기세포", ["인체에서 유래한 줄기세포가 들어", "줄기세포 화장품, stem"],
     # Exception (Annex 1 note): stem cells from plants or other non-human sources.
     r"^(?!.*(식물|plant|phyto|사과|apple|유래 ?배양|callus)).*(줄기 ?세포|\bstem ?cells?\b)", None, D4),
    ("엑소좀, ECM 등 인체 유래 성분", ["엑소좀 화장품, 엑소좀,", "ECM 화장품, ECM 등"],
     # Exception (Annex 1 note): exosomes not of human origin, e.g. milk or plant exosomes.
     r"^(?!.*(우유|식물|milk|plant|phyto)).*(엑소좀|\bexosomes?\b|\becm\b)", None, D4),
    ("성생활 관련 표현", ["러브젤, 여성크림, 성 윤활작용", "질 보습, 질 수축 작용"], r"러브젤|여성 ?크림|성 ?윤활|질 ?(보습|수축)|쾌감", None, D4),
    ("바늘, 니들, 마이크로니들 등 사용방법 오인 표현", ["바늘, 니들, 마이크로니들,", "미세침, MTS(Microneedle Therapy", "‘질 내 주입/사용’, ‘바르"],
     r"바늘|니들|미세침|\bmts\b|\bmicro[- ]?needl|이너 ?케어|질 ?내 ?(주입|사용)|바르는 ?질유산균", None, D4),
    ("식품의약품안전처 허가, 인증", ["동 제품은 식품의약품안전처 허가,", "인증을 받은 제품임"],
     r"(식약처|식품의약품안전처|mfds|kfda).{0,6}(허가|인증|승인|approv|certif)",
     "Wording about a completed functional-cosmetic review or report is excepted (guideline Annex 1)", D4),
    ("피부 나이 감소, 어려진다", ["피부 나이 n(세 등 기간을 의미하는", "감소 또는 어려진다는 표현"],
     r"피부 ?나이.{0,8}(\d|감소|어려)|\bskin age\b.{0,10}(\d|younger)", None, D4),
]


def main():
    rule = rule_text()
    ad = flat((SRC / "ad-guideline-2026.txt").read_text())
    annex5 = flat((SRC / "enforcement-rule-annex5.txt").read_text())
    cards = []
    for item, label, quotes, pattern in FUNCTIONAL:
        for q in quotes:
            assert flat(q) in rule, q
        cite = f"{FUNC} Art.2({item})"
        cards.append({
            "id": f"kr-claim-func-{item.split(')')[0]}",
            "markets": ["KR_MFDS"], "kind": "CLAIM", "target": label,
            "ruleStatus": "RECLASSIFIES", "reclassifiesAs": REVIEW,
            "claimPatterns": [pattern], "citation": cite,
            "text": f"{label} is a functional cosmetic claim in Korea ({FUNC} Art.2({item})). A product that is not a reviewed or reported functional cosmetic may not be labelled or advertised with it (Annex 5, 2.나; Cosmetics Act Art.13(1)2).",
            "sourceUrl": RULE_URL, "effectiveDate": "2026-11-27", "lastVerified": VERIFIED,
            "sourceQuotes": quotes, "noSoftening": True,
        })
    assert flat("기능성화장품이 아님에도 불구하고") in annex5
    review_cond = []
    for i, (label, quotes, pattern, condition, section) in enumerate(PROHIBITED, start=1):
        for q in quotes:
            assert flat(q) in ad, q
        re.compile(pattern)
        c = {
            "id": f"kr-claim-ad-{i}",
            "markets": ["KR_MFDS"], "kind": "CLAIM", "target": label,
            "ruleStatus": "BANNED", "claimPatterns": [pattern],
            "citation": f"{AD} Annex 1: {label}",
            "text": f"'{label}' is a prohibited expression for cosmetics in Korea (MFDS labeling and advertising guideline 2026, Annex 1; Cosmetics Act {section}).",
            "sourceUrl": AD_URL, "effectiveDate": "2026-11-30", "lastVerified": VERIFIED,
            "sourceQuotes": quotes, "noSoftening": True,
        }
        if condition:
            c["condition"] = condition
            review_cond.append(f"- {label}: {condition}")
        cards.append(c)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "claims.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# Korea claims: review list (step 3.2, Korea)",
        "",
        f"Sources: Cosmetics Act Enforcement Rule (in force 2026-11-27) Art.2 and Annex 5; MFDS labeling and advertising guideline (안내서-0086-08, 2026-11-30) Annex 1 and 2. {len(FUNCTIONAL)} functional cards, {len(PROHIBITED)} prohibited-expression cards.",
        "",
        "Interpretive choices:",
        "- Functional claims (Art.2 items 1-11) give WARN: the product needs MFDS functional-cosmetic review or a report. Citation: 'Korea Cosmetics Act Enforcement Rule Art.2(N)'.",
        "- Prohibited expressions give FAIL. Citation: 'Korea MFDS Ad Guideline Annex 1: <expression as printed>'. The guideline is MFDS guidance (민원인안내서) applying Cosmetics Act Art.13(1).",
        "- Stated exceptions are written into the patterns: the functional wording (e.g. '여드름성 피부 완화', '탈모 증상 완화', '기미, 주근깨 완화에 도움') goes to the functional card; Annex 2 substantiated wording ('여드름성 피부에 사용에 적합', '피부노화 완화', '붓기 완화', '다크서클 완화', '일시적 셀룰라이트 감소', '피부장벽 손상의 개선에 도움') matches nothing; 'temporary relief of itch from dryness through moisturizing' matches nothing; makeup wording that 'covers' or 'creates the look of' (가려준다, 연출한다, 채워준다) matches nothing.",
        "- Softened wording ('helps', '도움') does not lower a prohibited expression to WARN (noSoftening), as for China.",
        "- English: guideline note 4 judges foreign-language equivalents the same way. Patterns include the English printed in the guideline (whitening, wrinkle, UV, detox, medicine, drug, filler, stem cell, exosome, ECM, Medical Device, MTS, microneedle) and common English forms of the same claims (e.g. 'anti-wrinkle', 'SPF', 'sunscreen', 'hair loss', 'eczema', 'anti-inflammatory', 'hair growth', 'cell regeneration', 'dermatologist only'). These English forms are my reading, not printed in the source.",
        "- Not covered: claims that need substantiation data (Annex 2) are not checked for evidence; comparative claims and 'best/최고' superlatives (Annex 5, 2.사), natural/organic claims and ISO 16128 indices, and AI-generated expert endorsements (Annex 5, 2.라) need manual review.",
        "",
        f"## Kept as conditions (WARN) — {len(review_cond)}",
        *review_cond,
        "",
    ]
    (OUT / "claims-review.md").write_text("\n".join(lines))
    print(f"korea claims: {len(cards)} ({len(FUNCTIONAL)} functional, {len(PROHIBITED)} prohibited, {len(review_cond)} conditional)")


if __name__ == "__main__":
    main()
