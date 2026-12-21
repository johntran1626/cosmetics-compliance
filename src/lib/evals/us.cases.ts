import type { GoldenEvalCase } from "./run";

/**
 * US 21 CFR rules: Part 700 Subpart B, 21 CFR 250.250(e) and the color additives listed for
 * cosmetics in Parts 73 and 74 (eCFR version 2026-12-17). Written before the cards (2026-12-18).
 */
const us = (
  id: string,
  description: string,
  ingredients: GoldenEvalCase["input"]["ingredients"],
  expectedStatus: GoldenEvalCase["expectedStatus"],
  expectedCitation: string,
  extra: Partial<GoldenEvalCase["input"]> = {},
): GoldenEvalCase => ({
  id,
  description,
  input: { productName: "US test", market: "US_FDA", ingredients, ...extra } as GoldenEvalCase["input"],
  expectedStatus,
  expectedCitation,
});

const SKIN = { productCategory: "SKIN_CARE", productType: "LEAVE_ON" } as const;
const LIP = { productCategory: "LIP_PRODUCT", productType: "LEAVE_ON" } as const;
const EYE = { productCategory: "EYE_PRODUCT", productType: "LEAVE_ON" } as const;
const NAIL = { productCategory: "NAIL_PRODUCT", productType: "LEAVE_ON" } as const;

export const US_CFR_CASES: GoldenEvalCase[] = [
  // Part 700 Subpart B
  us("us-methylene-chloride", "Methylene chloride is prohibited as a cosmetic ingredient (700.19)", ["Methylene Chloride"], "FAIL", "21 CFR 700.19", SKIN),
  us("us-dichloromethane", "Its synonym dichloromethane matches 700.19", ["Dichloromethane"], "FAIL", "21 CFR 700.19", SKIN),
  us("us-chloroform", "Chloroform as an ingredient is prohibited (700.18)", ["Chloroform"], "FAIL", "21 CFR 700.18", SKIN),
  us("us-bithionol", "Bithionol is prohibited (700.11)", ["Bithionol"], "FAIL", "21 CFR 700.11", SKIN),
  us("us-tribromsalan", "Tribromsalan, a halogenated salicylanilide, is prohibited at any level (700.15)", ["Tribromsalan"], "FAIL", "21 CFR 700.15", SKIN),
  us("us-zirconium-aerosol", "Zirconium is prohibited in aerosols only: an antiperspirant salt WARNs (700.16)", ["Aluminum Zirconium Tetrachlorohydrex Gly"], "WARN", "21 CFR 700.16", { productCategory: "DEODORANT_ANTIPERSPIRANT", productType: "LEAVE_ON" }),
  us("us-mercury-skin", "Thimerosal 0.001% in a skin cream exceeds the 1 ppm trace allowance (700.13): FAIL", [{ name: "Thimerosal", concentrationPct: 0.001 }], "FAIL", "21 CFR 700.13", SKIN),
  us("us-mercury-eye", "Thimerosal 0.005% in mascara is within 65 ppm, but only where no other preservative works: WARN", [{ name: "Thimerosal", concentrationPct: 0.005 }], "WARN", "21 CFR 700.13", EYE),
  // 21 CFR 250.250(e)
  us("us-hexachlorophene-within", "Hexachlorophene 0.05% in a cream: within 0.1%, preservative-only conditions: WARN", [{ name: "Hexachlorophene", concentrationPct: 0.05 }], "WARN", "21 CFR 250.250(e)", SKIN),
  us("us-hexachlorophene-over", "Hexachlorophene 0.2% exceeds 0.1%: FAIL", [{ name: "Hexachlorophene", concentrationPct: 0.2 }], "FAIL", "21 CFR 250.250(e)", SKIN),
  us("us-hexachlorophene-lip", "Hexachlorophene is not allowed in products applied to mucous membranes (lips): FAIL", [{ name: "Hexachlorophene", concentrationPct: 0.05 }], "FAIL", "21 CFR 250.250(e)", LIP),
  // Color additives, Part 74 (certified)
  us("us-red-7-lipstick", "D&C Red No. 7 is listed for cosmetics generally: PASS in a lipstick", ["D&C Red No. 7"], "PASS", "21 CFR 74.2307", LIP),
  us("us-red-7-mascara", "D&C Red No. 7 is not listed for the eye area (70.5(a)): FAIL in mascara", ["D&C Red No. 7"], "FAIL", "21 CFR 74.2307", EYE),
  us("us-red-7-lake-label", "The label name 'Red 7 Lake' matches D&C Red No. 7", ["Red 7 Lake"], "FAIL", "21 CFR 74.2307", EYE),
  us("us-red-4-lipstick", "FD&C Red No. 4 is for externally applied cosmetics only (not lips): FAIL", ["FD&C Red No. 4"], "FAIL", "21 CFR 74.2304", LIP),
  us("us-red-40-not-red-4", "Red 40 matches its own listing, not Red 4: PASS in a lipstick", ["Red 40"], "PASS", "21 CFR 74.2340", LIP),
  us("us-red-40-al-lake-eye", "FD&C Red No. 40 Aluminum Lake is listed for the eye area: PASS", ["FD&C Red No. 40 Aluminum Lake"], "PASS", "21 CFR 74.2340", EYE),
  us("us-red-40-ca-lake-eye", "Other Red 40 lakes are not listed for the eye area: FAIL", ["Red 40 Calcium Lake"], "FAIL", "21 CFR 74.2340", EYE),
  us("us-red-33-over", "D&C Red No. 33 at 4% in a lipstick exceeds the 3% lip cap: FAIL", [{ name: "D&C Red No. 33", concentrationPct: 4 }], "FAIL", "21 CFR 74.2333", LIP),
  us("us-red-33-within", "D&C Red No. 33 at 1% in a lipstick is within 3%: PASS", [{ name: "Red 33", concentrationPct: 1 }], "PASS", "21 CFR 74.2333", LIP),
  us("us-blue-1-eye", "FD&C Blue No. 1 is listed including the eye area: PASS", ["Blue 1"], "PASS", "21 CFR 74.2101", EYE),
  us("us-ext-violet-2-skin", "Ext. D&C Violet No. 2 in an externally applied cream: PASS", ["Ext. D&C Violet No. 2"], "PASS", "21 CFR 74.2602a", SKIN),
  us("us-black-2-skin", "D&C Black No. 2 is listed only for named product types: FAIL in a skin cream", ["D&C Black No. 2"], "FAIL", "21 CFR 74.2052", SKIN),
  // Color additives, Part 73 (exempt from certification)
  us("us-iron-oxides-mascara", "Iron oxides are listed including the eye area: PASS in mascara", ["Iron Oxides"], "PASS", "21 CFR 73.2250", EYE),
  us("us-henna-skin", "Henna is for colouring hair only: FAIL in a skin cream", ["Henna"], "FAIL", "21 CFR 73.2190", SKIN),
  us("us-silver-nail-over", "Silver at 2% in nail polish exceeds 1%: FAIL", [{ name: "Silver", concentrationPct: 2 }], "FAIL", "21 CFR 73.2500", NAIL),
  us("us-ultramarines-lip", "Ultramarines are for externally applied cosmetics (not lips): FAIL in a lipstick", ["Ultramarines"], "FAIL", "21 CFR 73.2725", LIP),
  us("us-dha-tanner", "Dihydroxyacetone in a self-tanning lotion (externally applied): PASS", ["Dihydroxyacetone"], "PASS", "21 CFR 73.2150", SKIN),
  us("us-zinc-oxide", "Zinc oxide is also a sunscreen active (700.35): WARN", ["Zinc Oxide"], "WARN", "21 CFR 73.2991", SKIN),
];
