#!/usr/bin/env python3
"""Build China (CN_NMPA) claim rule cards -> data/rules/china/claims.json.

Sources (saved under data/sources/china/):
  regulation/reg-727.txt            Cosmetics Supervision and Administration Regulation
                                    (State Council Order 727), Art.16: special cosmetics.
  claims/classification-2021-49.txt NMPA 2021 No.49 Classification Rules and Catalogue,
                                    Table 1 (efficacy claims) and Table 3 (user groups).
  claims/labeling-2021-77.txt       NMPA 2021 No.77 Cosmetic Labeling Measures, Art.19.

The cards are written by hand: each quotes its official wording in sourceQuotes (checked by
a provenance test). The claim patterns are our interpretation of which label wording
triggers each rule; they are listed for review in data/rules/china/claims-review.md.

Run: python3 -I scripts/build_china_claims.py
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data/rules/china/claims.json"
REVIEW = ROOT / "data/rules/china/claims-review.md"

CLASS_URL = "https://www.nmpa.gov.cn/directory/web/nmpa/images/1617955301585009428.doc"
LABEL_URL = "https://www.nmpa.gov.cn/directory/web/nmpa/images/1622711949452030361.docx"
REG_URL = "https://www.gov.cn/gongbao/content/2020/content_5525087.htm"
CLASS = "NMPA 2021 No.49 Classification"
LABEL = "NMPA 2021 No.77 Labeling Measures"
VERIFIED = "2026-12-18"

ART16 = "用于染发、烫发、祛斑美白、防晒、防脱发的化妆品以及宣称新功效的化妆品为特殊化妆品"
SPECIAL_AS = "special cosmetic (特殊化妆品) with NMPA before production or import"

# Negative lookahead shared by colour patterns: colour-care claims (Table 1/24) are ordinary.
NOT_COLOUR_CARE = r"(?!.*(protect|preserv|maintain|lock|keep|extend|护色|锁色|固色))"

CARDS = [
    # ---- Special cosmetics: registration required (Regulation Art.16 + catalogue Table 1) ----
    dict(
        id="cn-claim-special-01",
        target="Hair dye (染发)",
        status="RECLASSIFIES",
        citation=f"{CLASS} Table 1/01",
        patterns=[
            r"^" + NOT_COLOUR_CARE + r".*(染发|染髮|hair ?dye|\bdyes? (the )?hair|\bhair colou?r(s|ing|ant)?\b|\bcolou?rs? (the )?hair|(gr[ae]y|white) (hair )?coverage|covers? (gr[ae]y|white) hair)",
        ],
        text="Hair dye (染发: changing hair colour so that washing does not restore it) is a special cosmetic in China (Regulation Art.16; Classification Catalogue Table 1/01).",
        quotes=[ART16, "以改变头发颜色为目的，使用后即时清洗不能恢复头发原有颜色"],
        url=CLASS_URL,
        effective="2021-05-01",
    ),
    dict(
        id="cn-claim-special-02",
        target="Perm or straightening (烫发)",
        status="RECLASSIFIES",
        citation=f"{CLASS} Table 1/02",
        patterns=[
            r"(烫发|烫直|拉直头发|头发拉直|\bperm(s|ed|ing)?\b|permanent wav|hair straighten|straighten(s|ing)? (the )?hair|hair relaxer|relax(es|ing)? (the )?hair)",
        ],
        text="Perming or straightening (烫发: changing hair curl, curled or straightened, and keeping it relatively stable) is a special cosmetic in China (Regulation Art.16; Table 1/02). Products whose effect washes out are not in this class.",
        quotes=[ART16, "用于改变头发弯曲度（弯曲或拉直），并维持相对稳定", "清洗后即恢复头发原有形态的产品，不属于此类"],
        url=CLASS_URL,
        effective="2021-05-01",
    ),
    dict(
        id="cn-claim-special-03",
        target="Spot removal and whitening (祛斑美白)",
        status="RECLASSIFIES",
        citation=f"{CLASS} Table 1/03",
        patterns=[
            r"^(?!.*(teeth|tooth|牙)).*(祛斑|淡斑|美白|增白|亮白|提亮肤色|痘印|whiten|skin[- ]lighten|lighten(s|ing)? (the )?(skin|complexion)|dark spots?|age spots?|sun spots?|pigment|freckle|melasma|melanin|brighten|even(s|ing)? (out )?(the )?skin ?tone|post[- ]acne marks?)",
        ],
        text="Spot removal and whitening claims (祛斑美白: reducing or slowing pigmentation, whitening by physical covering, and fading post-acne marks caused by pigment) make a product a special cosmetic in China (Regulation Art.16; Table 1/03).",
        quotes=[ART16, "有助于减轻或减缓皮肤色素沉着，达到皮肤美白增白效果；通过物理遮盖形式达到皮肤美白增白效果", "含改善因色素沉积导致痘印的产品"],
        url=CLASS_URL,
        effective="2021-05-01",
    ),
    dict(
        id="cn-claim-special-04",
        target="Sun protection (防晒)",
        status="RECLASSIFIES",
        citation=f"{CLASS} Table 1/04",
        patterns=[
            r"(防晒|\bspf\b|\bpa ?\+|sun ?screen|sun ?block|sun protection|protects? (the )?(skin |lips )?(against|from) (the )?(sun|uv)|\buv[ab]?[- ](protection|filter|defen[cs]e|shield|block)|broad[- ]spectrum)",
        ],
        text="Sun protection claims (防晒: protecting skin or lips from damage by specific UV rays) make a product a special cosmetic in China (Regulation Art.16; Table 1/04). Sunscreens for babies and children may be for skin only.",
        quotes=[ART16, "用于保护皮肤、口唇免受特定紫外线所带来的损伤", "婴幼儿和儿童的防晒化妆品作用部位仅限皮肤"],
        url=CLASS_URL,
        effective="2021-05-01",
    ),
    dict(
        id="cn-claim-special-05",
        target="Anti-hair-loss (防脱发)",
        status="RECLASSIFIES",
        citation=f"{CLASS} Table 1/05",
        patterns=[
            r"(防脱|脱发|掉发|固发|hair ?loss|hair ?fall|hair shedding|reduc(es|ing) shedding|thinning hair|hair thinning)",
        ],
        text="Anti-hair-loss claims (防脱发: helping to improve or reduce hair loss) make a product a special cosmetic in China (Regulation Art.16; Table 1/05).",
        quotes=[ART16, "有助于改善或减少头发脱落"],
        url=CLASS_URL,
        effective="2021-05-01",
    ),
    dict(
        id="cn-claim-special-c",
        target="For pregnant or breastfeeding women",
        status="RECLASSIFIES",
        citation=f"{CLASS} Table 3/C",
        patterns=[
            r"(孕妇|孕期|孕产|哺乳|pregnan|breast[- ]?feeding|nursing mothers?|lactating|expecting mothers?|(mums?|moms?|mothers?)[- ]to[- ]be)",
        ],
        text="Claiming a product suits pregnant or breastfeeding women puts it in user-group code C, which the catalogue treats as a new-efficacy claim (Rules Art.9); new-efficacy cosmetics are special cosmetics (Regulation Art.16).",
        quotes=[ART16, "宣称孕妇和哺乳期妇女适用的产品", "功效宣称、作用部位或者使用人群编码中出现字母的，应当判定为宣称新功效的化妆品"],
        url=CLASS_URL,
        effective="2021-05-01",
    ),
    # ---- Not cosmetics (catalogue Table 1 notes) ----
    dict(
        id="cn-claim-not-cosmetic-05",
        target="Hair growth or hormone-regulating (促进生发)",
        status="BANNED",
        citation=f"{CLASS} Table 1/05 note",
        patterns=[
            r"((?<!产)生发|育发|毛发再生|头发再生|调节激素|^(?!.*\b(reduc|slow|inhibit|minimi[sz]|unwanted|remov|less)).*\bhair (re)?growth|\bgrows? (new |back |more )?hair|\bregrow|follicles? (activat|stimulat|regenerat)|stimulat\w* (the )?(hair )?follicles?|regulat\w* hormon|hormon\w* (balanc|regulat)|anti[- ]?androgen|\bdht[- ]block)",
        ],
        text="Products that regulate hormones or promote hair growth (促进生发) are not cosmetics in China (Classification Catalogue Table 1/05, note).",
        quotes=["调节激素影响的产品，促进生发作用的产品，不属于化妆品"],
        url=CLASS_URL,
        effective="2021-05-01",
        strict=True,
    ),
    dict(
        id="cn-claim-not-cosmetic-06",
        target="Antibacterial or anti-inflammatory acne products",
        status="BANNED",
        citation=f"{CLASS} Table 1/06 note",
        patterns=[
            r"^(?=.*(痘|粉刺|acne|pimples?|breakouts?|blemish|comedo|blackheads?|whiteheads?))(?=.*(杀菌|抗菌|抑菌|除菌|消炎|抗炎|调节激素|anti[- ]?bacteri|anti[- ]?microb|kills? (acne |the )?(bacteria|germs|microbes)|bactericid|anti[- ]?inflammat|antiseptic|hormon))",
        ],
        text="Acne products that regulate hormones, or kill, fight or inhibit bacteria, or reduce inflammation are not cosmetics in China (Table 1/06, note). An ordinary acne claim (祛痘: helping reduce comedones) is allowed.",
        quotes=["调节激素影响的、杀（抗、抑）菌的和消炎的产品，不属于化妆品"],
        url=CLASS_URL,
        effective="2021-05-01",
        strict=True,
    ),
    dict(
        id="cn-claim-not-cosmetic-08",
        target="Scars, scalds, burns or broken skin",
        status="BANNED",
        citation=f"{CLASS} Table 1/08 note",
        patterns=[
            r"(疤痕|瘢痕|祛疤|去疤|烫伤|烧伤|伤口|破损|\bscars?\b|\bscarring\b|\bscalds?\b|\bburns?\b|\bwounds?\b|broken skin)",
        ],
        text="Products for scars, scalds, burns or broken skin are not cosmetics in China (Table 1/08, note).",
        quotes=["用于疤痕、烫伤、烧伤、破损等损伤部位的产品，不属于化妆品"],
        url=CLASS_URL,
        effective="2021-05-01",
        strict=True,
    ),
    dict(
        id="cn-claim-not-cosmetic-14",
        target="Deodorant by inhibiting microbes",
        status="BANNED",
        citation=f"{CLASS} Table 1/14 note",
        patterns=[
            r"^(?=.*(除臭|体臭|异味|狐臭|腋臭|odou?r|deodor|smell|\bb\.?o\.?\b))(?=.*(菌|微生物|bacteri|microb|germ))",
        ],
        text="Products that deodorise purely by inhibiting microbial growth are not cosmetics in China (Table 1/14, note).",
        quotes=["单纯通过抑制微生物生长达到除臭目的产品，不属于化妆品"],
        url=CLASS_URL,
        effective="2021-05-01",
        strict=True,
    ),
    dict(
        id="cn-claim-not-cosmetic-20",
        target="Pathological hyperhidrosis",
        status="BANNED",
        citation=f"{CLASS} Table 1/20 note",
        patterns=[r"(多汗症|病理性多汗|hyperhidrosis|excessive (sweating|perspiration))"],
        text="Products for pathological hyperhidrosis (excessive sweating) are not cosmetics in China (Table 1/20, note).",
        quotes=["针对病理性多汗的产品，不属于化妆品"],
        url=CLASS_URL,
        effective="2021-05-01",
        strict=True,
    ),
    # ---- Prohibited label claims (Labeling Measures Art.19) ----
    dict(
        id="cn-claim-label-19-1",
        target="Medical terms or medical effects",
        status="BANNED",
        citation=f"{LABEL} Art.19(1)",
        patterns=[
            r"(治疗|治愈|疗效|药效|医治|根治|处方|消炎|抗炎|止痒|湿疹|皮炎|银屑病|牛皮癣|抗过敏|脱敏|药妆|医学护肤|械字号|\bcures?\b|\bcured\b|\bheals?\b|\bhealing\b|\btreat(s|ing|ment)? (of |for )?(the )?(eczema|psoriasis|dermatitis|rosacea|acne|infections?|disease|allerg)|eczema|psoriasis|dermatitis|rosacea|cosmeceutical|medical[- ]grade|prescription|\btherapeutic|anti[- ]?inflammat|anti[- ]?itch|anti[- ]?allerg)",
        ],
        text="Labels must not use medical terms, names of medical celebrities, words describing medical effects, or approved drug names to state or imply a medical effect (Cosmetic Labeling Measures Art.19(1); Regulation Art.37).",
        quotes=["使用医疗术语、医学名人的姓名、描述医疗作用和效果的词语或者已经批准的药品名明示或者暗示产品具有医疗作用", "明示或者暗示具有医疗作用的内容"],
        url=LABEL_URL,
        effective="2022-05-01",
        strict=True,
    ),
    dict(
        id="cn-claim-label-19-2",
        target="False, exaggerated or absolute words",
        status="BANNED",
        citation=f"{LABEL} Art.19(2)",
        patterns=[
            r"(最|第一|首选|顶级|极品|万能|百分之百|永久|彻底|特效|奇效|神效|立竿见影|\bbest\b|number one|\bno\. ?1\b|#1\b|\bthe most\b|\bforever\b|\bmiracle|\bpermanently\b|100 ?% (effective|results?|guaranteed))",
        ],
        text="Labels must not use false, exaggerated or absolute words (such as 最, 第一, 永久, best, number one) to describe a product falsely or misleadingly (Cosmetic Labeling Measures Art.19(2)).",
        quotes=["使用虚假、夸大、绝对化的词语进行虚假或者引人误解地描述"],
        url=LABEL_URL,
        effective="2022-05-01",
        strict=True,
    ),
    dict(
        id="cn-claim-label-19-9",
        target="Endorsement by doctors, hospitals or state bodies",
        status="BANNED",
        citation=f"{LABEL} Art.19(9)",
        patterns=[
            r"(医生推荐|医师推荐|皮肤科医生推荐|专家推荐|医院推荐|医院专用|医疗机构|dermatologists?[- ](recommended|approved|endorsed|developed)|doctors?[- ](recommended|approved|endorsed)|recommended by (dermatologists?|doctors?|physicians?|hospitals?|experts?)|hospital[- ](grade|approved|recommended))",
        ],
        text="Labels must not use the name or image of state bodies, public institutions, medical institutions or public-interest organisations, or their staff or appointed experts, as proof or recommendation (Cosmetic Labeling Measures Art.19(9)).",
        quotes=["利用国家机关、事业单位、医疗机构、公益性机构等单位及其工作人员、聘任的专家的名义、形象作证明或者推荐"],
        url=LABEL_URL,
        effective="2022-05-01",
        strict=True,
    ),
    dict(
        id="cn-claim-label-19-10",
        target="Assertions or guarantees of efficacy or safety",
        status="BANNED",
        citation=f"{LABEL} Art.19(10)",
        patterns=[
            r"(保证|无副作用|零副作用|无任何副作用|无刺激|零刺激|绝对安全|100 ?% ?安全|guarantee|no side[- ]effects?|zero side[- ]effects?|without side[- ]effects?|100 ?% safe|completely safe|totally safe|absolutely safe|risk[- ]free|zero irritation|no irritation)",
        ],
        text="Labels must not assert or guarantee efficacy or safety (Cosmetic Labeling Measures Art.19(10)).",
        quotes=["表示功效、安全性的断言或者保证"],
        url=LABEL_URL,
        effective="2022-05-01",
        strict=True,
    ),
]


def flat(s: str) -> str:
    import unicodedata

    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s)).strip()


def main() -> None:
    sources = "".join(
        flat((ROOT / "data/sources/china" / f).read_text())
        for f in ("regulation/reg-727.txt", "claims/classification-2021-49.txt", "claims/labeling-2021-77.txt")
    )
    out = []
    for c in CARDS:
        for q in c["quotes"]:
            assert flat(q) in sources, f"{c['id']}: quote not in sources: {q}"
        for p in c["patterns"]:
            re.compile(p, re.I)
        card = {
            "id": c["id"],
            "markets": ["CN_NMPA"],
            "kind": "CLAIM",
            "target": c["target"],
            "ruleStatus": c["status"],
            "claimPatterns": c["patterns"],
            "citation": c["citation"],
            "text": c["text"],
            "sourceUrl": c["url"],
            "effectiveDate": c["effective"],
            "lastVerified": VERIFIED,
            "sourceQuotes": c["quotes"],
        }
        if c["status"] == "RECLASSIFIES":
            card["reclassifiesAs"] = SPECIAL_AS
        if c.get("strict"):
            card["noSoftening"] = True
        out.append(card)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n")

    lines = [
        "# China claim cards: review list (step 2.3)",
        "",
        "Status words are verbatim in the cited source; the claim patterns (which label wording",
        "triggers each rule) are our interpretation. Regulation Art.16 source: " + REG_URL,
        "",
        "| Card | Citation | Verdict | Pattern (abridged) |",
        "|---|---|---|---|",
    ]
    for c in CARDS:
        verdict = "WARN (register as special)" if c["status"] == "RECLASSIFIES" else "FAIL"
        pat = c["patterns"][0].replace("|", "\\|")
        if len(pat) > 160:
            pat = pat[:157] + "..."
        lines.append(f"| {c['target']} | {c['citation']} | {verdict} | `{pat}` |")
    REVIEW.write_text("\n".join(lines) + "\n")
    print(f"{len(out)} cards -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
