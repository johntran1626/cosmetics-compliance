import type { GoldenEvalCase } from "./run";

/**
 * EU Regulation 1223/2009 Annexes II–VI (consolidated 18 May 2026). Written before the
 * cards were built (2026-12-18); refs checked against the consolidated text.
 */
const II = "EU 1223/2009 Annex II";
const III = "EU 1223/2009 Annex III";
const IV = "EU 1223/2009 Annex IV";
const V = "EU 1223/2009 Annex V";
const VI = "EU 1223/2009 Annex VI";

const eu = (
  id: string,
  description: string,
  ingredients: GoldenEvalCase["input"]["ingredients"],
  expectedStatus: GoldenEvalCase["expectedStatus"],
  expectedCitation: string,
  extra: Partial<GoldenEvalCase["input"]> = {},
): GoldenEvalCase => ({
  id,
  description,
  input: { productName: "EU test", market: "EU_1223", ingredients, ...extra } as GoldenEvalCase["input"],
  expectedStatus,
  expectedCitation,
});

const SKIN = { productCategory: "SKIN_CARE", productType: "LEAVE_ON" } as const;
const RINSE = { productCategory: "SKIN_CARE", productType: "RINSE_OFF" } as const;

export const EU_ANNEX_CASES: GoldenEvalCase[] = [
  // Annex II: prohibited
  eu("eu-ii-dichloromethane", "Dichloromethane is prohibited (Annex II/1389)", ["Dichloromethane"], "FAIL", `${II}/1389`),
  eu("eu-ii-methylene-chloride", "The synonym printed in the same entry, methylene chloride, matches II/1389", ["Methylene Chloride"], "FAIL", `${II}/1389`),
  eu("eu-ii-isobutylparaben", "The INCI name Isobutylparaben matches II/1375", ["Isobutylparaben"], "FAIL", `${II}/1375`),
  eu("eu-ii-zinc-pyrithione", "Pyrithione zinc moved to Annex II (1670) in 2022: prohibited in the EU, unlike ASEAN", ["Pyrithione Zinc"], "FAIL", `${II}/1670`, RINSE),
  eu("eu-ii-hydroquinone-nails", "Hydroquinone in an artificial nail system: Annex III/14 allows it (0.02%, professional use): WARN", [{ name: "Hydroquinone", concentrationPct: 0.01 }], "WARN", `${III}/14`, { productCategory: "ARTIFICIAL_NAIL_SYSTEM", productType: "LEAVE_ON" }),
  // Annex III: restricted
  eu("eu-iii-triclocarban-within", "Triclocarban 1% rinse-off is within 1.5%, but has purity criteria: WARN", [{ name: "Triclocarban", concentrationPct: 1 }], "WARN", `${III}/100`, RINSE),
  eu("eu-iii-triclocarban-over", "Triclocarban 2% rinse-off exceeds 1.5% (III/100): FAIL", [{ name: "Triclocarban", concentrationPct: 2 }], "FAIL", `${III}/100`, RINSE),
  eu("eu-iii-triclocarban-leave-on", "Triclocarban is for rinse-off products only (III/100): a leave-on cream FAILs", [{ name: "Triclocarban", concentrationPct: 1 }], "FAIL", `${III}/100`, SKIN),
  eu("eu-iii-hc-yellow-2-shampoo", "HC Yellow No 2 is a hair dye substance only (III/255): a shampoo FAILs", ["HC Yellow No 2"], "FAIL", `${III}/255`, { productCategory: "HAIR_CARE", productType: "RINSE_OFF" }),
  eu("eu-iii-hc-yellow-2-dye", "HC Yellow No 2 in a non-oxidative hair dye: WARN with conditions (III/255)", [{ name: "HC Yellow No 2", concentrationPct: 0.5 }], "WARN", `${III}/255`, { productCategory: "HAIR_DYE_NON_OXIDATIVE", productType: "RINSE_OFF" }),
  eu("eu-iii-fluorophosphate-cream", "Calcium monofluorophosphate is for oral products only (III/29): a face cream FAILs", ["Calcium Monofluorophosphate"], "FAIL", `${III}/29`, SKIN),
  eu("eu-iii-retinol", "Retinol in a face cream is restricted (III/376, limits by product): WARN", [{ name: "Retinol", concentrationPct: 0.3 }], "WARN", `${III}/376`, SKIN),
  // Annex IV: colorants (positive list, Article 14(1)(c))
  eu("eu-iv-ci-12085-over", "CI 12085 is capped at 3% (IV/9): 4% FAILs", [{ name: "CI 12085", concentrationPct: 4 }], "FAIL", `${IV}/9`, { productCategory: "LIP_PRODUCT", productType: "LEAVE_ON" }),
  eu("eu-iv-ci-10316-eye", "CI 10316 is not for eye products (IV/3): mascara FAILs", ["CI 10316"], "FAIL", `${IV}/3`, { productCategory: "EYE_PRODUCT", productType: "LEAVE_ON" }),
  eu("eu-iv-ci-10020-lip", "CI 10020 is not for products on mucous membranes (IV/2): a lipstick FAILs", ["CI 10020"], "FAIL", `${IV}/2`, { productCategory: "LIP_PRODUCT", productType: "LEAVE_ON" }),
  eu("eu-iv-ci-10006-leave-on", "CI 10006 is for rinse-off products only (IV/1): a leave-on cream FAILs", ["CI 10006"], "FAIL", `${IV}/1`, SKIN),
  eu("eu-iv-ci-10006-rinse-off", "CI 10006 in a rinse-off product: WARN with its field of application", ["CI 10006"], "WARN", `${IV}/1`, RINSE),
  eu("eu-iv-unlisted", "CI 12055 is not in Annex IV, and Article 14(1)(c) bans colorants not listed: FAIL", ["CI 12055"], "FAIL", `${IV} (not listed)`, SKIN),
  // Annex V: preservatives
  eu("eu-v-phenoxyethanol-over", "Phenoxyethanol 1.5% exceeds 1.0% (V/29): FAIL", [{ name: "Phenoxyethanol", concentrationPct: 1.5 }], "FAIL", `${V}/29`, SKIN),
  eu("eu-v-phenoxyethanol-within", "Phenoxyethanol 0.5% is half the 1.0% limit: PASS", [{ name: "Phenoxyethanol", concentrationPct: 0.5 }], "PASS", `${V}/29`, SKIN),
  eu("eu-v-mit-leave-on", "Methylisothiazolinone is for rinse-off products only (V/57): a leave-on cream FAILs", [{ name: "Methylisothiazolinone", concentrationPct: 0.001 }], "FAIL", `${V}/57`, SKIN),
  eu("eu-v-mit-rinse-off-over", "Methylisothiazolinone 0.01% rinse-off exceeds 0.0015% (V/57): FAIL", [{ name: "Methylisothiazolinone", concentrationPct: 0.01 }], "FAIL", `${V}/57`, RINSE),
  // Annex VI: UV filters
  eu("eu-vi-zinc-oxide-sunscreen-over", "Zinc oxide 30% in a sunscreen exceeds 25% (VI/30): FAIL", [{ name: "Zinc Oxide", concentrationPct: 30 }], "FAIL", `${VI}/30`, { productCategory: "SUNSCREEN", productType: "LEAVE_ON" }),
  eu("eu-vi-zinc-oxide-no-category", "Zinc oxide 30% with no category: could be colorant CI 77947, so WARN (VI/30)", [{ name: "Zinc Oxide", concentrationPct: 30 }], "WARN", `${VI}/30`),
  eu("eu-vi-avobenzone-over", "Butyl Methoxydibenzoylmethane (avobenzone) 6% exceeds 5% (VI/8): FAIL", [{ name: "Butyl Methoxydibenzoylmethane", concentrationPct: 6 }], "FAIL", `${VI}/8`, { productCategory: "SUNSCREEN", productType: "LEAVE_ON" }),
  eu("eu-vi-octocrylene-over", "Octocrylene 12% exceeds both limits (9% sprays, 10% other) (VI/10): FAIL", [{ name: "Octocrylene", concentrationPct: 12 }], "FAIL", `${VI}/10`, { productCategory: "SUNSCREEN", productType: "LEAVE_ON" }),
  eu("eu-vi-octocrylene-between", "Octocrylene 9.5% depends on spray vs other products (VI/10): WARN", [{ name: "Octocrylene", concentrationPct: 9.5 }], "WARN", `${VI}/10`, { productCategory: "SUNSCREEN", productType: "LEAVE_ON" }),
  eu("eu-vi-homosalate-over", "Homosalate 10% exceeds 7.34% (VI/3): FAIL", [{ name: "Homosalate", concentrationPct: 10 }], "FAIL", `${VI}/3`, { productCategory: "SUNSCREEN", productType: "LEAVE_ON" }),
];
