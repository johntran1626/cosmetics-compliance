import type { GoldenEvalCase } from "./run";

/**
 * Philippines (PH_FDA): no national overlay. The FDA adopted the ASEAN Cosmetic Directive through
 * Administrative Orders 2005-0015 and 2005-0025, and FDA Circular No. 2026-0001 (22 April 2026) says
 * "Only grace periods specific to the Philippines will be applied locally, otherwise, all cosmetic
 * products to be placed or are in the Philippine market must be compliant with the standards set in
 * the ACD". The only Philippine-specific grace period in it (zinc pyrithione, Annex III/101) is
 * aligned with ASEAN and took effect on 14 May 2026. See data/rules/philippines/review.md.
 *
 * So these cases prove PH_FDA = plain ASEAN: every expectation is the ASEAN annex entry. Where another
 * member has a printed exception or a national overlay (Indonesia, Malaysia, Lao PDR), the Philippines
 * case shows the plain ASEAN result instead. Written before any card change (2026-12-18).
 */
const II = "ASEAN Cosmetic Directive Annex II";
const III = "ASEAN Cosmetic Directive Annex III";
const VI = "ASEAN Cosmetic Directive Annex VI";

const ph = (
  id: string,
  description: string,
  ingredients: GoldenEvalCase["input"]["ingredients"],
  expectedStatus: GoldenEvalCase["expectedStatus"],
  expectedCitation: string,
  extra: Partial<GoldenEvalCase["input"]> = {},
): GoldenEvalCase => ({
  id,
  description,
  input: { productName: "Philippines test", market: "PH_FDA", ingredients, ...extra } as GoldenEvalCase["input"],
  expectedStatus,
  expectedCitation,
});

const SKIN = { productCategory: "SKIN_CARE", productType: "LEAVE_ON" } as const;
const SHAMPOO = { productCategory: "HAIR_CARE", productType: "RINSE_OFF" } as const;
const HAIR_LEAVE_ON = { productCategory: "HAIR_CARE", productType: "LEAVE_ON" } as const;

export const PHILIPPINES_CASES: GoldenEvalCase[] = [
  // Same as ASEAN, where another member differs
  ph("ph-phenacetin-banned", "Phenacetin: the ASEAN ban (II/1722) is marked 'Except Malaysia' only, so it applies in the Philippines", ["Aqua", "Phenacetin"], "FAIL", `${II}/1722`, SKIN),
  ph("ph-formaldehyde-nail-banned", "Formaldehyde stays banned in nail hardeners (II/1577); only Lao PDR has the Annex III/13 exception", ["Formaldehyde"], "FAIL", `${II}/1577`, { productCategory: "NAIL_PRODUCT", productType: "LEAVE_ON" }),
  ph("ph-hc-red-7-restricted", "HC Red No 7 keeps the ASEAN restriction (III/266); the ban is Indonesia only", ["HC Red No 7"], "WARN", `${III}/266`, { productCategory: "HAIR_DYE_NON_OXIDATIVE" }),
  ph("ph-isobutylparaben-banned", "Isobutylparaben is banned (II/1375); Indonesia's 0.14% allowance is national only", [{ name: "Isobutylparaben", concentrationPct: 0.1 }], "FAIL", `${II}/1375`, SKIN),
  ph("ph-wheat-protein-restricted", "Hydrolyzed wheat protein keeps the ASEAN limit (III/323); the exception is Indonesia only", ["Aqua", "Hydrolyzed wheat protein"], "WARN", `${III}/323`, SHAMPOO),
  // Entries the FDA circular 2026-0001 adopted
  ph("ph-barium-peroxide-conditional", "Barium peroxide: II/46 (the wording the Philippines proposed) is a ban with exceptions, so WARN to confirm, as in ASEAN", ["Barium Peroxide"], "WARN", `${II}/46`, { productCategory: "HAIR_DYE_OXIDATIVE" }),
  ph("ph-miconazole-nitrate-banned", "Miconazole nitrate is banned (II/1724, effective 21 November 2025)", ["Miconazole Nitrate"], "FAIL", `${II}/1724`, SKIN),
  ph("ph-zpt-shampoo-within", "Zinc pyrithione 0.5% in a shampoo is within the 1.0% rinse-off hair cap (III/101; Philippine date 14 May 2026): WARN for its other limitations", [{ name: "Pyrithione Zinc", concentrationPct: 0.5 }], "WARN", `${III}/101`, SHAMPOO),
  ph("ph-zpt-leave-on-over", "Zinc pyrithione 0.2% in a leave-on hair product exceeds the 0.1% cap (III/101)", [{ name: "Pyrithione Zinc", concentrationPct: 0.2 }], "FAIL", `${III}/101`, HAIR_LEAVE_ON),
  ph("ph-genistein-over", "Genistein 0.01% exceeds the 0.007% cap (III/343; 'Except Indonesia' does not cover the Philippines)", [{ name: "Genistein", concentrationPct: 0.01 }], "FAIL", `${III}/343`, SKIN),
  // Ordinary ASEAN entries
  ph("ph-bifonazole-banned", "Bifonazole is banned (II/1725, 43rd ACC; FDA announcement of 23 November 2026)", ["Bifonazole"], "FAIL", `${II}/1725`, SKIN),
  ph("ph-hydroquinone-skin-care", "Hydroquinone in a skin cream fails: Annex III/14 allows it only in artificial nail systems", ["Hydroquinone"], "FAIL", `${III}/14`, SKIN),
  ph("ph-phenoxyethanol-within", "Phenoxyethanol 0.5% is within the 1% cap (VI/29)", [{ name: "Phenoxyethanol", concentrationPct: 0.5 }], "PASS", `${VI}/29`, SKIN),
  ph("ph-phenoxyethanol-over", "Phenoxyethanol 1.2% exceeds the 1% cap (VI/29)", [{ name: "Phenoxyethanol", concentrationPct: 1.2 }], "FAIL", `${VI}/29`, SKIN),
];
