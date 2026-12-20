import type { GoldenEvalCase } from "./run";

/**
 * Saudi Arabia: SFDA's cosmetic ingredient lists (Implementing Regulation of the Cosmetic Products Law,
 * Article Four), as published on 18 December 2026 (data/sources/saudi/). Every expectation comes from
 * the SFDA list text. Saudi Arabia went ACTIVE on 2026-12-20.
 */
const PRO = "Saudi Arabia SFDA Prohibited Ingredients List";
const RES = "Saudi Arabia SFDA Restricted Substances List";
const COL = "Saudi Arabia SFDA Allowed Colorants List";
const PRE = "Saudi Arabia SFDA Allowed Preservatives List";
const UV = "Saudi Arabia SFDA Allowed UV Filters List";

const sa = (
  id: string,
  description: string,
  ingredients: GoldenEvalCase["input"]["ingredients"],
  expectedStatus: GoldenEvalCase["expectedStatus"],
  expectedCitation: string,
  extra: Partial<GoldenEvalCase["input"]> = {},
): GoldenEvalCase => ({
  id,
  description,
  input: { productName: "Saudi Arabia test", market: "SA_SFDA", ingredients, ...extra } as GoldenEvalCase["input"],
  expectedStatus,
  expectedCitation,
});

const SKIN = { productCategory: "SKIN_CARE", productType: "LEAVE_ON" } as const;
const EYE = { productCategory: "EYE_PRODUCT", productType: "LEAVE_ON" } as const;
const SUN = { productCategory: "SUNSCREEN", productType: "LEAVE_ON" } as const;
const NAILS = { productCategory: "ARTIFICIAL_NAIL_SYSTEM", productType: "LEAVE_ON" } as const;

export const SAUDI_CASES: GoldenEvalCase[] = [
  // Prohibited list
  sa("sa-chloroform", "Chloroform is prohibited (list entry 366)", ["Aqua", "Chloroform"], "FAIL", `${PRO}/366`, SKIN),
  sa("sa-hydroquinone-skin", "Hydroquinone is prohibited except under restricted entry 14 (artificial nails only): FAIL in a skin cream", ["Aqua", "Hydroquinone"], "FAIL", `${PRO}/1339`, SKIN),
  sa("sa-tpo-nails", "TPO is on SFDA's prohibited list (1731, the EU's 2025 ban): FAIL even in artificial nails (Turkey still allows it)", ["Trimethylbenzoyl Diphenylphosphine Oxide"], "FAIL", `${PRO}/1731`, NAILS),
  sa("sa-4mbc-prohibited", "4-Methylbenzylidene camphor is on the prohibited list (1730) although UV list entry 18 still allows 4%: FAIL", [{ name: "4-Methylbenzylidene Camphor", concentrationPct: 3 }], "FAIL", `${PRO}/1730`, SUN),
  sa("sa-silver-zinc-zeolite", "Silver zinc zeolite is a plain ban in Saudi Arabia (the EU's exception points to Annex V/61, which SFDA's list does not have): FAIL", ["Silver Zinc Zeolite"], "FAIL", `${PRO}/1597`, SKIN),
  // Restricted list
  sa("sa-salicylic-acid-no-pct", "Salicylic acid with no % and no product type: WARN (restricted 98)", ["Aqua", "Salicylic Acid"], "WARN", `${RES}/98`),
  sa("sa-retinol", "Retinol is restricted (376, Retinol Equivalent limits; the EU's 2024 entry, which Turkey lacks): WARN", ["Retinol"], "WARN", `${RES}/376`, SKIN),
  sa("sa-azelaic-acid", "Azelaic acid is a Saudi-only restriction (379, printed \"0.15\" with no unit): WARN", ["Azelaic Acid"], "WARN", `${RES}/379`, SKIN),
  sa("sa-urea", "Urea is a Saudi-only restriction (380: 10%, more in bath products): WARN with the condition", [{ name: "Urea", concentrationPct: 5 }], "WARN", `${RES}/380`, SKIN),
  // Colorants
  sa("sa-ultramarines-mascara", "CI 77007 (ultramarines) has no condition: PASS in mascara", ["CI 77007"], "PASS", `${COL}/120`, EYE),
  sa("sa-ci-10316-eye", "CI 10316 is \"Not to be used in eye products\": FAIL in mascara", ["CI 10316"], "FAIL", `${COL}/3`, EYE),
  sa("sa-ci-unlisted-lipstick", "A CI number not on SFDA's allowed colorants list WARNs (no readable text bans it; decision sa-q-colorant-positive-list, 2026-12-20)", ["CI 12100"], "WARN", `${COL} (not listed)`, { productCategory: "LIP_PRODUCT", productType: "LEAVE_ON" }),
  sa("sa-ci-10006-leave-on", "CI 10006 is for \"Rinse-off product\" only: FAIL in a leave-on cream", ["CI 10006"], "FAIL", `${COL}/1`, SKIN),
  // Preservatives
  sa("sa-phenoxyethanol-within", "Phenoxyethanol 0.5% is half of the 1.0% cap: PASS", [{ name: "Phenoxyethanol", concentrationPct: 0.5 }], "PASS", `${PRE}/29`, SKIN),
  sa("sa-phenoxyethanol-near", "Phenoxyethanol 0.9% is at least 80% of the 1.0% cap: WARN (near limit)", [{ name: "Phenoxyethanol", concentrationPct: 0.9 }], "WARN", `${PRE}/29`, SKIN),
  sa("sa-phenoxyethanol-over", "Phenoxyethanol 1.2% exceeds the 1.0% cap: FAIL", [{ name: "Phenoxyethanol", concentrationPct: 1.2 }], "FAIL", `${PRE}/29`, SKIN),
  // UV filters
  sa("sa-octinoxate-alias-over", "\"Octinoxate\" (printed after the chemical name in UV entry 12) at 12% exceeds the 10% cap: FAIL", [{ name: "Octinoxate", concentrationPct: 12 }], "FAIL", `${UV}/12`, SUN),
  sa("sa-avobenzone-bare-number", "Avobenzone's maximum is printed \"0.05\" with no unit (the EU says 5%): WARN, not read as a limit", [{ name: "Butyl Methoxydibenzoylmethane", concentrationPct: 4 }], "WARN", `${UV}/8`, SUN),
  sa("sa-zinc-oxide-sunscreen-over", "Zinc oxide 30% in a sunscreen exceeds the 25% UV-filter cap: FAIL", [{ name: "Zinc Oxide", concentrationPct: 30 }], "FAIL", `${UV}/30`, SUN),
];
