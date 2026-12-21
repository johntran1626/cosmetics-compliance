import type { GoldenEvalCase } from "./run";

/**
 * Vietnam (VN_DAV): no national overlay. Circular 06/2011/TT-BYT (as amended, last by Circular
 * 34/2025/TT-BYT from 18 August 2025) requires cosmetic formulas to meet "các Phụ lục (Annexes) -
 * bản mới nhất của Hiệp định mỹ phẩm ASEAN" (Art. 13), bans and restricts ingredients only by
 * reference to ASEAN Annexes II-VII (Art. 14), and says changes decided by the ASEAN Cosmetic
 * Committee "sẽ tự động được cập nhật và có giá trị tại Việt Nam" (Art. 14, last paragraph). The
 * only Vietnam-specific term found (a 12-month grace period for barium peroxide, ACD Annex II/46)
 * ended on 19 November 2025. See data/rules/vietnam/review.md.
 *
 * So these cases prove VN_DAV = plain ASEAN: every expectation is the ASEAN annex entry. Where another
 * member has a printed exception or a national overlay (Indonesia, Malaysia, Lao PDR), the Vietnam
 * case shows the plain ASEAN result instead. Written before any card change (2026-12-18).
 */
const II = "ASEAN Cosmetic Directive Annex II";
const III = "ASEAN Cosmetic Directive Annex III";
const VI = "ASEAN Cosmetic Directive Annex VI";
const VII = "ASEAN Cosmetic Directive Annex VII";

const vn = (
  id: string,
  description: string,
  ingredients: GoldenEvalCase["input"]["ingredients"],
  expectedStatus: GoldenEvalCase["expectedStatus"],
  expectedCitation: string,
  extra: Partial<GoldenEvalCase["input"]> = {},
): GoldenEvalCase => ({
  id,
  description,
  input: { productName: "Vietnam test", market: "VN_DAV", ingredients, ...extra } as GoldenEvalCase["input"],
  expectedStatus,
  expectedCitation,
});

const SKIN = { productCategory: "SKIN_CARE", productType: "LEAVE_ON" } as const;
const SHAMPOO = { productCategory: "HAIR_CARE", productType: "RINSE_OFF" } as const;

export const VIETNAM_CASES: GoldenEvalCase[] = [
  // Where Vietnam once had its own term: the barium peroxide grace period ended on 19 November 2025
  vn("vn-barium-peroxide-conditional", "Barium peroxide in a powder hair dye: Vietnam's 12-month grace period (3 notified products) ended 19 November 2025, so II/46 applies as in ASEAN (a ban with exceptions: WARN to confirm)", ["Barium Peroxide"], "WARN", `${II}/46`, { productCategory: "HAIR_DYE_OXIDATIVE" }),
  vn("vn-miconazole-banned", "Miconazole nitrate is banned (II/1724, the entry Vietnam asked the 42nd ACC to clarify; immediate ban from 21 November 2025)", ["Miconazole Nitrate"], "FAIL", `${II}/1724`, SKIN),
  // Same as ASEAN, where another member differs
  vn("vn-phenacetin-banned", "Phenacetin: the ASEAN ban (II/1722) is marked 'Except Malaysia' only, so it applies in Vietnam", ["Aqua", "Phenacetin"], "FAIL", `${II}/1722`, SKIN),
  vn("vn-formaldehyde-nail-banned", "Formaldehyde stays banned in nail hardeners (II/1577); only Lao PDR has the Annex III/13 exception", ["Formaldehyde"], "FAIL", `${II}/1577`, { productCategory: "NAIL_PRODUCT", productType: "LEAVE_ON" }),
  vn("vn-hc-red-7-restricted", "HC Red No 7 keeps the ASEAN restriction (III/266); the ban is Indonesia only", ["HC Red No 7"], "WARN", `${III}/266`, { productCategory: "HAIR_DYE_NON_OXIDATIVE" }),
  vn("vn-isobutylparaben-banned", "Isobutylparaben is banned (II/1375); Indonesia's 0.14% allowance is national only", [{ name: "Isobutylparaben", concentrationPct: 0.1 }], "FAIL", `${II}/1375`, SKIN),
  vn("vn-wheat-protein-restricted", "Hydrolyzed wheat protein keeps the ASEAN limit (III/323); the exception is Indonesia only", ["Aqua", "Hydrolyzed wheat protein"], "WARN", `${III}/323`, SHAMPOO),
  vn("vn-genistein-over", "Genistein 0.01% exceeds the 0.007% cap (III/343; 'Except Indonesia' does not cover Vietnam)", [{ name: "Genistein", concentrationPct: 0.01 }], "FAIL", `${III}/343`, SKIN),
  // Ordinary ASEAN entries, applied in Vietnam through DAV letters after each ACC meeting
  vn("vn-bifonazole-banned", "Bifonazole is banned (II/1725, 43rd ACC; DAV letter 2502/QLD-MP of 1 July 2026)", ["Bifonazole"], "FAIL", `${II}/1725`, SKIN),
  vn("vn-hydroquinone-skin-care", "Hydroquinone in a skin cream fails: Annex III/14 allows it only in artificial nail systems", ["Hydroquinone"], "FAIL", `${III}/14`, SKIN),
  vn("vn-homosalate-over", "Homosalate 10% exceeds the 7.34% face-product cap (VII/3)", [{ name: "Homosalate", concentrationPct: 10 }], "FAIL", `${VII}/3`, { productCategory: "SUNSCREEN", productType: "LEAVE_ON" }),
  vn("vn-phenoxyethanol-within", "Phenoxyethanol 0.5% is within the 1% cap (VI/29)", [{ name: "Phenoxyethanol", concentrationPct: 0.5 }], "PASS", `${VI}/29`, SKIN),
  vn("vn-phenoxyethanol-over", "Phenoxyethanol 1.2% exceeds the 1% cap (VI/29)", [{ name: "Phenoxyethanol", concentrationPct: 1.2 }], "FAIL", `${VI}/29`, SKIN),
];
