import { evaluateCompliance, type EvaluateOptions } from "@/lib/ai/evaluate";
import type {
  ComplianceCheckRequest,
  VerdictStatus,
} from "@/lib/schemas/compliance";

export interface GoldenEvalCase {
  id: string;
  description: string;
  input: ComplianceCheckRequest;
  expectedStatus: VerdictStatus;
  expectedCitation: string;
  /** Known gap: the data can't pass this yet. A market can't go ACTIVE with pending cases. */
  pending?: string;
}

export interface EvalCaseResult {
  id: string;
  passed: boolean;
  actualStatus: VerdictStatus;
  expectedStatus: VerdictStatus;
  hasExpectedCitation: boolean;
  pending?: string;
}

export interface EvalSummary {
  total: number;
  passed: number;
  failed: number;
  accuracy: number;
  results: EvalCaseResult[];
}

/** Golden test cases covering PASS, WARN, and FAIL across US_FDA and EU_1223. */
export const GOLDEN_CASES: GoldenEvalCase[] = [
  {
    id: "eu-banned-hydroquinone",
    description: "EU leave-on cream with Hydroquinone must FAIL with Annex II citation",
    input: {
      productName: "Brightening Night Cream",
      market: "EU_1223",
      ingredients: ["Aqua", "Glycerin", "Hydroquinone"],
      claims: [],
    },
    expectedStatus: "FAIL",
    expectedCitation: "EU 1223/2009 Annex II/1339",
  },
  {
    id: "eu-restricted-salicylic-acid",
    description: "EU cleanser with Salicylic Acid must WARN with Annex III citation",
    input: {
      productName: "BHA Pore Cleanser",
      market: "EU_1223",
      ingredients: ["Aqua", "Salicylic Acid"],
      claims: [],
    },
    expectedStatus: "WARN",
    expectedCitation: "EU 1223/2009 Annex III/98",
  },
  {
    id: "us-restricted-titanium-dioxide",
    description: "US mineral lotion with Titanium Dioxide must WARN with 21 CFR citation",
    input: {
      productName: "Mineral Daily Tint",
      market: "US_FDA",
      ingredients: ["Aqua", "Titanium Dioxide", "Glycerin"],
      claims: [],
    },
    expectedStatus: "WARN",
    expectedCitation: "21 CFR 73.2575",
  },
  {
    id: "us-illegal-drug-claim",
    description: "US balm claiming 'cures eczema' must FAIL with FD&C Act citation",
    input: {
      productName: "Soothing Skin Balm",
      market: "US_FDA",
      ingredients: ["Glycerin"],
      claims: ["cures eczema"],
    },
    expectedStatus: "FAIL",
    expectedCitation: "FD&C Act § 201(g)(1)",
  },
  {
    id: "global-safe-glycerin",
    description: "Product with only Glycerin must PASS with CIR/CosIng citation",
    input: {
      productName: "Pure Hydration Gel",
      market: "US_FDA",
      ingredients: ["Glycerin"],
      claims: [],
    },
    expectedStatus: "PASS",
    expectedCitation: "CIR Safety Assessment / CosIng",
  },
];

const ASEAN_II = "ASEAN Cosmetic Directive Annex II";
const ASEAN_III = "ASEAN Cosmetic Directive Annex III";
const ASEAN_IV = "ASEAN Cosmetic Directive Annex IV";
const ASEAN_VI = "ASEAN Cosmetic Directive Annex VI";
const ASEAN_VII = "ASEAN Cosmetic Directive Annex VII";
const ASEAN_CLAIMS = "ASEAN Cosmetic Claim Guideline §3";
const BPOM_25 = "BPOM Reg. 25/2025";

/**
 * ASEAN golden cases, written before the data was loaded. Expected answers come
 * straight from the official annexes (version 2026-1, 22 June 2026).
 */
export const ASEAN_GOLDEN_CASES: GoldenEvalCase[] = [
  {
    id: "asean-banned-methylene-chloride",
    description: "Methylene chloride is Annex II A1138",
    input: { productName: "Nail Polish Remover", market: "ASEAN_ACD", ingredients: ["Aqua", "Methylene chloride"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/A1138`,
  },
  {
    id: "asean-banned-synonym-dichloromethane",
    description: "The synonym Dichloromethane matches the same Annex II entry",
    input: { productName: "Nail Polish Remover", market: "ASEAN_ACD", ingredients: ["Dichloromethane"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/A1138`,
  },
  {
    id: "asean-banned-theophylline",
    description: "Theophylline is Annex II A1137",
    input: { productName: "Slimming Gel", market: "ASEAN_ACD", ingredients: ["Glycerin", "Theophylline"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/A1137`,
  },
  {
    id: "asean-member-inherits-silver-nitrate",
    description: "Singapore inherits the ASEAN ban on Silver Nitrate (A1143)",
    input: { productName: "Brow Tint", market: "SG_HSA", ingredients: ["silver nitrate"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/A1143`,
  },
  {
    id: "asean-banned-isobutylparaben-inci",
    description: "The INCI name Isobutylparaben matches Annex II/1375 (its name line sits above the Ref)",
    input: { productName: "Body Lotion", market: "ASEAN_ACD", ingredients: ["Aqua", "Isobutylparaben"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/1375`,
  },
  {
    id: "asean-banned-isopropylparaben-inci",
    description: "The INCI name Isopropylparaben matches Annex II/1374",
    input: { productName: "Body Lotion", market: "SG_HSA", ingredients: ["Isopropylparaben"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/1374`,
  },
  {
    id: "asean-banned-phenylparaben-inci",
    description: "The INCI name Phenylparaben matches Annex II/1376",
    input: { productName: "Face Cream", market: "ASEAN_ACD", ingredients: ["Phenylparaben"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/1376`,
  },
  {
    id: "asean-banned-nickel-silicate-list-entry",
    description: "Annex II/1442 lists nickel silicates by name; it is not a contaminant group entry",
    input: { productName: "Eye Shadow", market: "ASEAN_ACD", ingredients: ["Dinickel orthosilicate"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/1442`,
  },
  {
    id: "asean-banned-nickel-list-continues-next-page",
    description: "Annex II/1462's list continues onto the next page (Nickel disilicide, item 6)",
    input: { productName: "Eye Shadow", market: "ASEAN_ACD", ingredients: ["Nickel disilicide"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/1462`,
  },
  {
    id: "asean-banned-azelaic-acid",
    description: "Azelaic acid is Annex II A1141 (an ASEAN-specific A-numbered entry)",
    input: { productName: "Clarifying Serum", market: "ASEAN_ACD", ingredients: ["Azelaic acid"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/A1141`,
  },
  {
    id: "asean-conditional-ban-hydroquinone",
    description: "Conditional Annex II entry (Hydroquinone, except Annex III/14) gives WARN with its citation (approved policy 2026-12-18)",
    input: { productName: "Brightening Cream", market: "ASEAN_ACD", ingredients: ["Hydroquinone"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_II}/1339`,
  },
  {
    id: "asean-split-combined-cholecalciferol",
    description: "Combined entry 'Ergocalciferol and Cholecalciferol' matches each substance alone",
    input: { productName: "Vitamin Cream", market: "ASEAN_ACD", ingredients: ["Cholecalciferol"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/335`,
  },
  // Annex III (restricted), written before the Annex III parser.
  {
    id: "asean-iii-triclocarban-within-limit",
    description: "Triclocarban 1% in a rinse-off product is within the 1.5% limit: WARN (conditions apply)",
    input: { productName: "Body Wash", market: "ASEAN_ACD", productType: "RINSE_OFF", ingredients: [{ name: "Triclocarban", concentrationPct: 1 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_III}/100`,
  },
  {
    id: "asean-iii-triclocarban-over-limit",
    description: "Triclocarban 2% in a rinse-off product exceeds 1.5%: FAIL",
    input: { productName: "Body Wash", market: "ASEAN_ACD", productType: "RINSE_OFF", ingredients: [{ name: "Triclocarban", concentrationPct: 2 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_III}/100`,
  },
  {
    id: "asean-iii-triclocarban-leave-on-not-permitted",
    description: "Triclocarban is only authorised in rinse-off products: a leave-on product FAILs",
    input: { productName: "Body Lotion", market: "ASEAN_ACD", productType: "LEAVE_ON", ingredients: [{ name: "Triclocarban", concentrationPct: 0.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_III}/100`,
  },
  {
    id: "asean-iii-zinc-pyrithione-leave-on-over",
    description: "Zinc pyrithione 0.5% in leave-on hair product exceeds 0.1%: FAIL",
    input: { productName: "Scalp Tonic", market: "ASEAN_ACD", productType: "LEAVE_ON", ingredients: [{ name: "Zinc pyrithione", concentrationPct: 0.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_III}/101`,
  },
  {
    id: "asean-iii-zinc-pyrithione-rinse-off-ok",
    description: "Zinc pyrithione 0.5% in rinse-off hair product is within 1.0%: WARN",
    input: { productName: "Anti-dandruff Shampoo", market: "ASEAN_ACD", productType: "RINSE_OFF", ingredients: [{ name: "Pyrithione Zinc", concentrationPct: 0.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_III}/101`,
  },
  {
    id: "asean-iii-glyoxal-restricted",
    description: "Glyoxal is restricted (100 mg/kg): WARN with Annex III citation",
    input: { productName: "Hair Smoothing Cream", market: "ASEAN_ACD", ingredients: ["Glyoxal"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_III}/102`,
  },
  // Product categories: field-of-application rules (written before the category feature).
  {
    id: "asean-hydroquinone-skin-care",
    description: "Hydroquinone in a skin cream must FAIL: Annex III/14 authorises it only in artificial nail systems",
    input: { productName: "Brightening Cream", market: "ASEAN_ACD", productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: ["Hydroquinone"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_III}/14`,
  },
  {
    id: "asean-hydroquinone-artificial-nails",
    description: "Hydroquinone in an artificial nail system is within its field: WARN (0.02%, professional use only)",
    input: { productName: "Nail Gel System", market: "ASEAN_ACD", productCategory: "ARTIFICIAL_NAIL_SYSTEM", ingredients: ["Hydroquinone"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_III}/14`,
  },
  {
    id: "asean-hair-dye-in-shampoo",
    description: "HC Yellow No 2 is authorised only as a hair dye substance: a shampoo FAILs (Annex III/268)",
    input: { productName: "Colour Shampoo", market: "ASEAN_ACD", productCategory: "HAIR_CARE", ingredients: ["HC Yellow No 2"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_III}/268`,
  },
  {
    id: "asean-hair-dye-in-hair-dye",
    description: "HC Yellow No 2 in a non-oxidative hair dye: WARN with conditions (Annex III/268)",
    input: { productName: "Semi-permanent Colour", market: "ASEAN_ACD", productCategory: "HAIR_DYE_NON_OXIDATIVE", ingredients: ["HC Yellow No 2"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_III}/268`,
  },
  {
    id: "asean-oral-fluoride-in-skin-care",
    description: "Calcium fluorophosphate is authorised for oral hygiene only: a face cream FAILs (Annex III/29)",
    input: { productName: "Face Cream", market: "ASEAN_ACD", productCategory: "SKIN_CARE", ingredients: ["Calcium fluorophosphate"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_III}/29`,
  },
  // Annex IV (colouring agents), VI (preservatives), VII (UV filters): written before their parser.
  {
    id: "asean-iv-colorant-all-products",
    description: "CI 15985 is in Annex IV column 1 (all cosmetic products) with no other limitation: PASS",
    input: { productName: "Lip Gloss", market: "ASEAN_ACD", productCategory: "LIP_PRODUCT", ingredients: ["CI 15985"] },
    expectedStatus: "PASS",
    expectedCitation: `${ASEAN_IV}/CI 15985`,
  },
  {
    id: "asean-iv-colorant-over-limit",
    description: "CI 12085 has '3% max. concentration in the finished products': 4% FAILs",
    input: { productName: "Blush", market: "ASEAN_ACD", ingredients: [{ name: "CI 12085", concentrationPct: 4 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_IV}/CI 12085`,
  },
  {
    id: "asean-iv-colorant-within-limit",
    description: "CI 12085 at 2% is within its 3% limit: WARN",
    input: { productName: "Blush", market: "ASEAN_ACD", ingredients: [{ name: "CI 12085", concentrationPct: 2 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_IV}/CI 12085`,
  },
  {
    id: "asean-iv-colorant-not-near-eyes",
    description: "CI 10316 is column 2 (not in eye make-up): an eye product FAILs",
    input: { productName: "Eyeshadow", market: "ASEAN_ACD", productCategory: "EYE_PRODUCT", ingredients: ["CI 10316"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_IV}/CI 10316`,
  },
  {
    id: "asean-iv-colorant-column-2-other-product",
    description: "CI 10316 outside the eye area: WARN with the official field of application",
    input: { productName: "Body Lotion", market: "ASEAN_ACD", productCategory: "SKIN_CARE", ingredients: ["CI 10316"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_IV}/CI 10316`,
  },
  // Approved 2026-12-18 (review batch 1.3c): positive colourant list, columns 3/4, sunscreen UV limits.
  {
    id: "asean-iv-unlisted-colourant",
    description: "CI 12055 is not in Annex IV, the list of colouring agents allowed: FAIL",
    input: { productName: "Lipstick", market: "ASEAN_ACD", ingredients: ["CI 12055"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_IV} (not listed)`,
  },
  {
    id: "asean-iv-column-3-mucous-membranes",
    description: "CI 10020 is column 3 (no contact with mucous membranes): a lip product FAILs",
    input: { productName: "Lip Balm", market: "ASEAN_ACD", productCategory: "LIP_PRODUCT", ingredients: ["CI 10020"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_IV}/CI 10020`,
  },
  {
    id: "asean-iv-column-3-skin",
    description: "CI 10020 in a body lotion: WARN with the official field of application",
    input: { productName: "Body Lotion", market: "ASEAN_ACD", productCategory: "SKIN_CARE", ingredients: ["CI 10020"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_IV}/CI 10020`,
  },
  {
    id: "asean-iv-column-4-leave-on",
    description: "CI 10006 is column 4 (only brief contact with the skin): a leave-on product FAILs",
    input: { productName: "Face Cream", market: "ASEAN_ACD", productType: "LEAVE_ON", ingredients: ["CI 10006"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_IV}/CI 10006`,
  },
  {
    id: "asean-iv-column-4-rinse-off",
    description: "CI 10006 in a rinse-off product: WARN",
    input: { productName: "Bubble Bath", market: "ASEAN_ACD", productType: "RINSE_OFF", ingredients: ["CI 10006"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_IV}/CI 10006`,
  },
  {
    id: "asean-vii-zinc-oxide-sunscreen-over",
    description: "Zinc oxide 30% in a sunscreen is UV-filter use: over 25% FAILs (VII/A29)",
    input: { productName: "Mineral Sunscreen", market: "ASEAN_ACD", productCategory: "SUNSCREEN", ingredients: [{ name: "Zinc oxide", concentrationPct: 30 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_VII}/A29`,
  },
  {
    id: "asean-vii-zinc-oxide-sunscreen-within",
    description: "Zinc oxide 20% in a sunscreen is within 25%: WARN",
    input: { productName: "Mineral Sunscreen", market: "ASEAN_ACD", productCategory: "SUNSCREEN", ingredients: [{ name: "Zinc oxide", concentrationPct: 20 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_VII}/A29`,
  },
  {
    id: "asean-vi-phenoxyethanol-over",
    description: "Phenoxyethanol 1.5% exceeds the 1.0% preservative limit (Annex VI/29): FAIL",
    input: { productName: "Face Serum", market: "ASEAN_ACD", ingredients: [{ name: "Phenoxyethanol", concentrationPct: 1.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_VI}/29`,
  },
  {
    id: "asean-vi-phenoxyethanol-within",
    description: "Phenoxyethanol 0.8% is within 1.0%: WARN",
    input: { productName: "Face Serum", market: "ASEAN_ACD", ingredients: [{ name: "Phenoxyethanol", concentrationPct: 0.8 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_VI}/29`,
  },
  {
    id: "asean-vi-mi-leave-on",
    description: "Methylisothiazolinone is 'Rinse-off products only' (Annex VI/57): a leave-on product FAILs",
    input: { productName: "Body Lotion", market: "ASEAN_ACD", productType: "LEAVE_ON", ingredients: [{ name: "Methylisothiazolinone", concentrationPct: 0.001 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_VI}/57`,
  },
  {
    id: "asean-vi-mi-rinse-off-within",
    description: "Methylisothiazolinone 0.001% in a rinse-off product is within 0.0015%: WARN",
    input: { productName: "Shampoo", market: "ASEAN_ACD", productType: "RINSE_OFF", ingredients: [{ name: "Methylisothiazolinone", concentrationPct: 0.001 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_VI}/57`,
  },
  {
    id: "asean-vi-mi-rinse-off-over",
    description: "Methylisothiazolinone 0.01% in a rinse-off product exceeds 0.0015%: FAIL",
    input: { productName: "Shampoo", market: "ASEAN_ACD", productType: "RINSE_OFF", ingredients: [{ name: "Methylisothiazolinone", concentrationPct: 0.01 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_VI}/57`,
  },
  {
    id: "asean-vi-purpose-dependent-uses-annex-iii",
    description: "Phenoxyisopropanol in a leave-on product: VI/43 depends on purpose (footnote 10), but Annex III/54 allows rinse-off only: FAIL",
    input: { productName: "Body Lotion", market: "ASEAN_ACD", productType: "LEAVE_ON", ingredients: [{ name: "Phenoxyisopropanol", concentrationPct: 0.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_III}/54`,
  },
  {
    id: "asean-vi-triclocarban-not-failed-by-preservative-limit",
    description: "Triclocarban 1% rinse-off exceeds the VI/23 preservative limit (0.2%) but non-preservative use is Annex III/100 (1.5%): WARN, both cited",
    input: { productName: "Body Wash", market: "ASEAN_ACD", productType: "RINSE_OFF", ingredients: [{ name: "Triclocarban", concentrationPct: 1 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_VI}/23`,
  },
  {
    id: "asean-vi-methylparaben",
    description: "Methylparaben is listed under Annex VI/12 (0.4% single ester, 0.8% mixtures): WARN",
    input: { productName: "Cream", market: "ASEAN_ACD", ingredients: [{ name: "Methylparaben", concentrationPct: 0.3 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_VI}/12`,
  },
  {
    id: "asean-vii-zinc-oxide-purpose",
    description: "Zinc oxide 30% with no product category: could be colourant CI 77947, so WARN (VII/A29)",
    input: { productName: "Tinted Powder", market: "ASEAN_ACD", ingredients: [{ name: "Zinc oxide", concentrationPct: 30 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_VII}/A29`,
  },
  {
    id: "asean-vii-avobenzone-inci-over",
    description: "Butyl Methoxydibenzoylmethane (INCI for Avobenzone) 6% exceeds 5% (Annex VII/8): FAIL",
    input: { productName: "Sunscreen", market: "ASEAN_ACD", ingredients: [{ name: "Butyl Methoxydibenzoylmethane", concentrationPct: 6 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_VII}/8`,
  },
  {
    id: "asean-vii-octocrylene-over-every-limit",
    description: "Octocrylene 12% exceeds both its limits (9% sprays, 10% other): FAIL",
    input: { productName: "Sunscreen", market: "ASEAN_ACD", ingredients: [{ name: "Octocrylene", concentrationPct: 12 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_VII}/10`,
  },
  {
    id: "asean-vii-octocrylene-between-limits",
    description: "Octocrylene 9.5% depends on spray vs other products: WARN",
    input: { productName: "Sunscreen", market: "ASEAN_ACD", ingredients: [{ name: "Octocrylene", concentrationPct: 9.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_VII}/10`,
  },
  {
    id: "asean-vii-homosalate-over",
    description: "Homosalate 10% exceeds its 7.34% maximum (Annex VII/3): FAIL",
    input: { productName: "Sunscreen", market: "ASEAN_ACD", ingredients: [{ name: "Homosalate", concentrationPct: 10 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_VII}/3`,
  },
  // ASEAN Cosmetic Claim Guideline (Appendix III), written before the claim cards.
  {
    id: "asean-claim-hair-growth",
    description: "Claim 'Stimulates hair growth': FAIL under the ASEAN claim guideline",
    input: { productName: "Shampoo", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Stimulates hair growth"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Hair care products): Stimulates hair growth`,
  },
  {
    id: "asean-claim-dandruff-permanent",
    description: "Claim 'Eliminates dandruff permanently': FAIL under the ASEAN claim guideline",
    input: { productName: "Shampoo", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Eliminates dandruff permanently"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Hair care products): Eliminates dandruff permanently`,
  },
  {
    id: "asean-claim-treats-acne",
    description: "Claim 'Treats acne': FAIL under the ASEAN claim guideline",
    input: { productName: "Spot Gel", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Treats acne"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Skin products): Prevents, heals, treats or stops acne`,
  },
  {
    id: "asean-claim-reverses-aging",
    description: "Claim 'Reverses aging': FAIL under the ASEAN claim guideline",
    input: { productName: "Night Cream", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Reverses aging"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Skin products): Prevents, reduces or reverses the physiological changes and degeneration conditions brought about by aging`,
  },
  {
    id: "asean-claim-softened-aging",
    description: "Claim 'Reduces the visible signs of aging': WARN under the ASEAN claim guideline",
    input: { productName: "Night Cream", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Reduces the visible signs of aging"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_CLAIMS} (Skin products): Prevents, reduces or reverses the physiological changes and degeneration conditions brought about by aging`,
  },
  {
    id: "asean-claim-burns-fat",
    description: "Claim 'Burns fat': FAIL under the ASEAN claim guideline",
    input: { productName: "Body Gel", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Burns fat"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Skin products): Removes/burns fat`,
  },
  {
    id: "asean-claim-gum-inflammation",
    description: "Claim 'Treats gum inflammation': FAIL under the ASEAN claim guideline",
    input: { productName: "Mouthwash", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Treats gum inflammation"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Oral or dental hygiene products): Treatment or prevention of dental abscess, gumboils, inflammation, mouth ulcers, periodontitis, pyorrhoea, periodontal disease, stomatitis, thrush or any oral diseases or infections`,
  },
  {
    id: "asean-claim-sweat",
    description: "Claim 'Completely prevents sweating': FAIL under the ASEAN claim guideline",
    input: { productName: "Antiperspirant", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Completely prevents sweating"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Deodorants & Anti-perspirants): Completely prevents sweating/perspiration`,
  },
  {
    id: "asean-claim-aphrodisiac",
    description: "Claim 'Aphrodisiac fragrance': FAIL under the ASEAN claim guideline",
    input: { productName: "Eau de Parfum", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Aphrodisiac fragrance"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Perfumes/fragrances/colognes): Aphrodisiac or hormonal attraction`,
  },
  {
    id: "asean-claim-depilatory",
    description: "Claim 'Retards hair growth': FAIL under the ASEAN claim guideline",
    input: { productName: "Hair Removal Cream", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Retards hair growth"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Depilatories): Stops/retards/prevents hair growth`,
  },
  // Approved 2026-12-18: synonyms of the guideline's wording also match.
  {
    id: "asean-claim-syn-promotes-hair-growth",
    description: "Synonym claim 'Promotes hair growth': FAIL under the ASEAN claim guideline",
    input: { productName: "Hair Tonic", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Promotes hair growth"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Hair care products): Stimulates hair growth`,
  },
  {
    id: "asean-claim-syn-regrows-hair",
    description: "Synonym claim 'Regrows hair in 8 weeks': FAIL under the ASEAN claim guideline",
    input: { productName: "Hair Tonic", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Regrows hair in 8 weeks"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Hair care products): Stimulates hair growth`,
  },
  {
    id: "asean-claim-syn-cures-acne",
    description: "Synonym claim 'Cures acne': FAIL under the ASEAN claim guideline",
    input: { productName: "Spot Gel", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Cures acne"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Skin products): Prevents, heals, treats or stops acne`,
  },
  {
    id: "asean-claim-syn-antifungal",
    description: "Synonym claim 'Antifungal formula': FAIL under the ASEAN claim guideline",
    input: { productName: "Foot Cream", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Antifungal formula"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Skin products): Fungicidal action`,
  },
  {
    id: "asean-claim-syn-stops-hair-loss",
    description: "Synonym claim 'Stops hair loss': FAIL under the ASEAN claim guideline",
    input: { productName: "Shampoo", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Stops hair loss"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Hair care products): Hair loss can be arrested or reversed`,
  },
  {
    id: "asean-claim-syn-gingivitis",
    description: "Synonym claim 'Prevents gingivitis': FAIL under the ASEAN claim guideline",
    input: { productName: "Toothpaste", market: "ASEAN_ACD", ingredients: ["Aqua"], claims: ["Prevents gingivitis"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_CLAIMS} (Oral or dental hygiene products): Treatment or prevention of dental abscess, gumboils, inflammation, mouth ulcers, periodontitis, pyorrhoea, periodontal disease, stomatitis, thrush or any oral diseases or infections`,
  },
  // Indonesia overlay (BPOM Reg. 25/2025). Each Indonesian rule is paired with a case for
  // another ASEAN member, which must still get the plain ASEAN verdict.
  {
    id: "id-isobutylparaben-within-cap",
    description: "Indonesia allows Isobutylparaben as a preservative up to 0.14%: WARN (restricted), not the ASEAN ban",
    input: { productName: "Body Lotion", market: "ID_BPOM", ingredients: [{ name: "Isobutylparaben", concentrationPct: 0.1 }] },
    expectedStatus: "WARN",
    expectedCitation: `${BPOM_25} Lampiran III/14`,
  },
  {
    id: "id-isobutylparaben-over-cap",
    description: "Above 0.14% Isobutylparaben fails in Indonesia",
    input: { productName: "Body Lotion", market: "ID_BPOM", ingredients: [{ name: "Isobutylparaben", concentrationPct: 0.2 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${BPOM_25} Lampiran III/14`,
  },
  {
    id: "id-benzylparaben-inci",
    description: "Benzylparaben is covered by the same Indonesian entry",
    input: { productName: "Face Cream", market: "ID_BPOM", ingredients: ["Benzylparaben"] },
    expectedStatus: "WARN",
    expectedCitation: `${BPOM_25} Lampiran III/14`,
  },
  {
    id: "my-isobutylparaben-still-banned",
    description: "Malaysia keeps the ASEAN ban on Isobutylparaben (Annex II/1375)",
    input: { productName: "Body Lotion", market: "MY_NPRA", ingredients: [{ name: "Isobutylparaben", concentrationPct: 0.1 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/1375`,
  },
  {
    id: "id-hc-red-7-banned",
    description: "HC Red No 7 is banned in Indonesia (Lampiran V/46), though ASEAN allows it in non-oxidative hair dye",
    input: { productName: "Hair Colour", market: "ID_BPOM", productCategory: "HAIR_DYE_NON_OXIDATIVE", ingredients: ["HC Red No 7"] },
    expectedStatus: "FAIL",
    expectedCitation: `${BPOM_25} Lampiran V/46`,
  },
  {
    id: "th-hc-red-7-restricted",
    description: "Thailand keeps the ASEAN restriction on HC Red No 7 (Annex III/266)",
    input: { productName: "Hair Colour", market: "TH_FDA", productCategory: "HAIR_DYE_NON_OXIDATIVE", ingredients: ["HC Red No 7"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_III}/266`,
  },
  {
    id: "id-wheat-protein-exception",
    description: "Hydrolyzed wheat protein: the ASEAN limit is marked 'Except Indonesia', so it passes in Indonesia",
    input: { productName: "Shampoo", market: "ID_BPOM", ingredients: ["Aqua", "Hydrolyzed wheat protein"] },
    expectedStatus: "PASS",
    expectedCitation: `${ASEAN_III}/323 (Except Indonesia)`,
  },
  {
    id: "sg-wheat-protein-restricted",
    description: "Singapore keeps the ASEAN limit on hydrolyzed wheat protein",
    input: { productName: "Shampoo", market: "SG_HSA", ingredients: ["Aqua", "Hydrolyzed wheat protein"] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_III}/323`,
  },
  {
    id: "id-peanut-oil-exception",
    description: "Arachis Hypogaea Oil: the ASEAN peanut-protein limit does not apply in Indonesia",
    input: { productName: "Body Oil", market: "ID_BPOM", ingredients: ["Arachis Hypogaea Oil"] },
    expectedStatus: "PASS",
    expectedCitation: `${ASEAN_III}/322 (Except Indonesia)`,
  },
  {
    id: "id-deoxyarbutin-inherits-ban",
    description: "Indonesia inherits the ASEAN ban on Deoxyarbutin (Annex II/1657)",
    input: { productName: "Brightening Serum", market: "ID_BPOM", ingredients: ["Deoxyarbutin"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/1657`,
  },
  {
    id: "id-camphor-restricted",
    description: "Camphor is restricted in Indonesian body powder (Lampiran I/36): WARN to check the product type",
    input: { productName: "Cooling Powder", market: "ID_BPOM", ingredients: ["Talc", "Camphor"] },
    expectedStatus: "WARN",
    expectedCitation: `${BPOM_25} Lampiran I/36`,
  },
  {
    id: "id-microbeads-conditional-ban",
    description: "Plastic microbeads are banned in Indonesian rinse-off products: WARN with the condition",
    input: { productName: "Scrub", market: "ID_BPOM", ingredients: ["Microbeads"] },
    expectedStatus: "WARN",
    expectedCitation: `${BPOM_25} Lampiran V/1374`,
  },
  // Member-state notes printed in the ASEAN annexes ("Except Lao PDR", "Except Malaysia").
  {
    id: "la-formaldehyde-nail-hardener",
    description: "Lao PDR: formaldehyde allowed only in nail hardeners up to 2.2% (Annex III/13)",
    input: { productName: "Nail Hardener", market: "LA_FDD", productCategory: "NAIL_PRODUCT", ingredients: [{ name: "Formaldehyde", concentrationPct: 2 }] },
    expectedStatus: "WARN",
    expectedCitation: `${ASEAN_III}/13 (Allowed only in Lao PDR)`,
  },
  {
    id: "la-formaldehyde-skin-care",
    description: "Lao PDR: formaldehyde outside nail products fails",
    input: { productName: "Face Cream", market: "LA_FDD", productCategory: "SKIN_CARE", ingredients: ["Formaldehyde"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_III}/13 (Allowed only in Lao PDR)`,
  },
  {
    id: "th-formaldehyde-banned",
    description: "Thailand keeps the ASEAN ban on formaldehyde, even in nail hardeners (Annex II/1577)",
    input: { productName: "Nail Hardener", market: "TH_FDA", productCategory: "NAIL_PRODUCT", ingredients: ["Formaldehyde"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/1577`,
  },
  {
    id: "my-phenacetin-exception",
    description: "Malaysia: the ASEAN phenacetin ban is marked 'Except Malaysia'",
    input: { productName: "Cream", market: "MY_NPRA", ingredients: ["Aqua", "Phenacetin"] },
    expectedStatus: "PASS",
    expectedCitation: `${ASEAN_II}/1722 (Except Malaysia)`,
  },
  {
    id: "sg-phenacetin-banned",
    description: "Singapore keeps the ASEAN ban on phenacetin",
    input: { productName: "Cream", market: "SG_HSA", ingredients: ["Phenacetin"] },
    expectedStatus: "FAIL",
    expectedCitation: `${ASEAN_II}/1722`,
  },
];

const STSC = "China STSC 2015";
const IECIC = "IECIC 2021";
const CN_CLASS = "NMPA 2021 No.49 Classification";
const CN_LABEL = "NMPA 2021 No.77 Labeling Measures";

/**
 * China golden cases, written before the data was loaded. Expected answers come from
 * IECIC 2021 (NMPA 2021 No.62), STSC 2015 and its amendments: banned lists 2021 No.74,
 * 2023 No.41 (#1285), 2024 No.12 (#1286–1290), 2026 No.6 (#1291–1297, revised limits),
 * 2026 No.48 (o-phenylphenol, mercury), 2026 No.113 (#1298, hair dyes #76–78).
 * Cases avoid limits that change between today's rule and a pending revision, except
 * the two future-ban cases, whose expected WARN is a policy awaiting review.
 */
export const CHINA_GOLDEN_CASES: GoldenEvalCase[] = [
  {
    id: "cn-iecic-listed-glycerin",
    description: "Glycerin is IECIC 2021 #2421 and has no STSC restriction: PASS",
    input: { productName: "Hydrating Toner", market: "CN_NMPA", ingredients: ["Glycerin"] },
    expectedStatus: "PASS",
    expectedCitation: `${IECIC}/2421`,
  },
  {
    id: "cn-iecic-listed-chinese-name",
    description: "The standard Chinese name 甘油 matches the same IECIC entry",
    input: { productName: "Hydrating Toner", market: "CN_NMPA", ingredients: ["甘油"] },
    expectedStatus: "PASS",
    expectedCitation: `${IECIC}/2421`,
  },
  {
    id: "cn-not-on-iecic",
    description: "China is a positive-list market: an ingredient absent from IECIC fails (synthetic test name)",
    input: { productName: "Serum", market: "CN_NMPA", ingredients: ["Glycerin", "Zzx Unlisted Test Peptide-999"] },
    expectedStatus: "FAIL",
    expectedCitation: "Inventory of Existing Cosmetic Ingredients in China (IECIC): not listed",
  },
  {
    id: "cn-banned-hydroquinone",
    description: "Hydroquinone is in IECIC (#5428, marked banned) but STSC Table 1/34 bans it: the ban wins",
    input: { productName: "Brightening Cream", market: "CN_NMPA", productType: "LEAVE_ON", ingredients: ["Hydroquinone"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 1/34`,
  },
  {
    id: "cn-banned-hydroquinone-chinese",
    description: "The Chinese name 氢醌 matches Table 1/34",
    input: { productName: "Brightening Cream", market: "CN_NMPA", ingredients: ["氢醌"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 1/34`,
  },
  {
    id: "cn-banned-benvitimod-2023",
    description: "本维莫德 (benvitimod) added to Table 1 as #1285 by NMPA 2023 No.41",
    input: { productName: "Soothing Cream", market: "CN_NMPA", ingredients: ["本维莫德"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 1/1285`,
  },
  {
    id: "cn-banned-bimatoprost-2024",
    description: "比马前列素 (bimatoprost) added to Table 1 as #1286 by NMPA 2024 No.12",
    input: { productName: "Lash Serum", market: "CN_NMPA", productCategory: "EYE_PRODUCT", ingredients: ["比马前列素"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 1/1286`,
  },
  {
    id: "cn-banned-bimatoprost-english",
    description: "The English INN Bimatoprost matches Table 1/1286 (curated name; the notice gives Chinese only)",
    input: { productName: "Lash Serum", market: "CN_NMPA", productCategory: "EYE_PRODUCT", ingredients: ["Bimatoprost"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 1/1286`,
  },
  {
    id: "cn-banned-tapinarof-english",
    description: "Tapinarof (benvitimod) matches Table 1/1285",
    input: { productName: "Soothing Cream", market: "CN_NMPA", ingredients: ["Tapinarof"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 1/1285`,
  },
  {
    id: "cn-banned-mercury",
    description: "Mercury and its compounds: Table 1/888 (revised by 2026 No.48)",
    input: { productName: "Whitening Cream", market: "CN_NMPA", ingredients: ["Mercury"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 1/888`,
  },
  {
    id: "cn-banned-plant-aconitum",
    description: "Aconitum (毛茛科乌头属植物) is banned plant/animal Table 2/1: genus-level entry",
    input: { productName: "Herbal Balm", market: "CN_NMPA", ingredients: ["Aconitum Carmichaelii Root Extract"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 2/1`,
  },
  {
    id: "cn-plant-other-species-passes",
    description: "A species pattern must not catch other species of the genus: Brassica Oleracea Capitata (Cabbage) Leaf Extract passes",
    input: { productName: "Mask", market: "CN_NMPA", ingredients: ["Brassica Oleracea Capitata (Cabbage) Leaf Extract"] },
    expectedStatus: "PASS",
    expectedCitation: `${IECIC}/4065`,
  },
  {
    id: "cn-banned-plant-konjac",
    description: "Konjac (Amorphophallus konjac) is banned plant Table 2/93, whatever the part or preparation",
    input: { productName: "Konjac Sponge Cleanser", market: "CN_NMPA", ingredients: ["Amorphophallus Konjac Root Powder"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 2/93`,
  },
  {
    id: "cn-banned-plant-species-only",
    description: "Brassica juncea (mustard) is banned at species level (Table 2/95); Brassica oleracea (e.g. IECIC #4065) is not",
    input: { productName: "Mask", market: "CN_NMPA", ingredients: ["Brassica Juncea Seed Extract"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 2/95`,
  },
  {
    id: "cn-plant-genus-exception-candelilla",
    description: "Euphorbia is banned (Table 2/44) except candelilla wax: Euphorbia Cerifera (Candelilla) Wax passes",
    input: { productName: "Lip Balm", market: "CN_NMPA", ingredients: ["Euphorbia Cerifera (Candelilla) Wax"] },
    expectedStatus: "PASS",
    expectedCitation: `${IECIC}/7145`,
  },
  {
    id: "cn-plant-fragrance-condition",
    description: "Peru balsam is banned only 'when used as a fragrance ingredient' (Table 2/45): WARN",
    input: { productName: "Balm", market: "CN_NMPA", ingredients: ["Myroxylon Pereirae (Balsam Peru) Oil"] },
    expectedStatus: "WARN",
    expectedCitation: `${STSC} Table 2/45`,
  },
  {
    id: "cn-salicylic-leave-on-within",
    description: "Salicylic acid 1.0% in a leave-on face cream is within Table 3/8 (2.0%): WARN",
    input: { productName: "Clarifying Cream", market: "CN_NMPA", productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: [{ name: "Salicylic Acid", concentrationPct: 1 }] },
    expectedStatus: "WARN",
    expectedCitation: `${STSC} Table 3/8`,
  },
  {
    id: "cn-salicylic-leave-on-over",
    description: "Salicylic acid 2.5% in a leave-on face cream exceeds Table 3/8 (2.0%): FAIL",
    input: { productName: "Clarifying Cream", market: "CN_NMPA", productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: [{ name: "Salicylic Acid", concentrationPct: 2.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 3/8`,
  },
  {
    id: "cn-o-phenylphenol-leave-on-over",
    description: "o-Phenylphenol 0.25% leave-on exceeds Table 4/34 under both the old (0.2%) and 2026 No.48 (0.15%) limits",
    input: { productName: "Body Lotion", market: "CN_NMPA", productType: "LEAVE_ON", ingredients: [{ name: "o-Phenylphenol", concentrationPct: 0.25 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 4/34`,
  },
  {
    id: "cn-o-phenylphenol-rinse-off-within",
    description: "o-Phenylphenol 0.1% rinse-off is within Table 4/34: WARN",
    input: { productName: "Body Wash", market: "CN_NMPA", productType: "RINSE_OFF", ingredients: [{ name: "o-Phenylphenol", concentrationPct: 0.1 }] },
    expectedStatus: "WARN",
    expectedCitation: `${STSC} Table 4/34`,
  },
  {
    id: "cn-basic-violet-2-non-oxidative-over",
    description: "Basic Violet 2 (CI 42520) 0.8% in a non-oxidative dye exceeds Table 7/78 (0.5%, 2026 No.113)",
    input: { productName: "Color Gloss", market: "CN_NMPA", productCategory: "HAIR_DYE_NON_OXIDATIVE", ingredients: [{ name: "Basic Violet 2", concentrationPct: 0.8 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 7/78`,
  },
  {
    id: "cn-basic-violet-2-oxidative-within",
    description: "Basic Violet 2 0.8% in an oxidative dye is within Table 7/78 (1.0%): WARN",
    input: { productName: "Permanent Hair Color", market: "CN_NMPA", productCategory: "HAIR_DYE_OXIDATIVE", ingredients: [{ name: "Basic Violet 2", concentrationPct: 0.8 }] },
    expectedStatus: "WARN",
    expectedCitation: `${STSC} Table 7/78`,
  },
  {
    id: "cn-thimerosal-now-banned",
    description: "Thimerosal: its preservative entry (Table 4/47) was abolished from 2026-07-01 (2026 No.48); mercury compounds are banned, Table 1/888",
    input: { productName: "Eye Drops-style Lotion", market: "CN_NMPA", ingredients: ["Thimerosal"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 1/888`,
  },
  {
    id: "cn-hair-dye-outside-hair-dye",
    description: "Basic Violet 2 is permitted only in hair dye products (Table 7/78): FAIL in a skin cream",
    input: { productName: "Tinted Cream", market: "CN_NMPA", productCategory: "SKIN_CARE", ingredients: [{ name: "Basic Violet 2", concentrationPct: 0.1 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 7/78`,
  },
  {
    id: "cn-colorant-rinse-off-only",
    description: "CI 10006 is in Table 6 column 4 (brief skin contact only): FAIL in a leave-on product",
    input: { productName: "Face Cream", market: "CN_NMPA", productType: "LEAVE_ON", ingredients: ["CI 10006"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 6/1`,
  },
  {
    id: "cn-uv-filter-ban-announced",
    description: "4-Methylbenzylidene camphor is still a permitted UV filter (Table 5/2) but banned from 2027-01-01 (Table 1/1291): WARN",
    input: { productName: "Sunscreen", market: "CN_NMPA", productCategory: "SUNSCREEN", ingredients: [{ name: "4-Methylbenzylidene Camphor", concentrationPct: 3 }] },
    expectedStatus: "WARN",
    expectedCitation: `${STSC} Table 1/1291`,
  },
  {
    id: "cn-preservative-revision-announced",
    description: "Methylisothiazolinone in a leave-on product: the 2028 revision (Table 4/31, 2026 No.6) allows rinse-off only; WARN until then",
    input: { productName: "Body Lotion", market: "CN_NMPA", productType: "LEAVE_ON", ingredients: [{ name: "Methylisothiazolinone", concentrationPct: 0.001 }] },
    expectedStatus: "WARN",
    expectedCitation: `${STSC} Table 4/31`,
  },
  {
    id: "cn-paraben-salt-name",
    description: "Sodium methylparaben matches the 4-hydroxybenzoic acid salts and esters entry (Table 4/35)",
    input: { productName: "Toner", market: "CN_NMPA", ingredients: [{ name: "Sodium Methylparaben", concentrationPct: 0.2 }] },
    expectedStatus: "WARN",
    expectedCitation: `${STSC} Table 4/35`,
  },
  {
    id: "cn-banned-paraben-precedence",
    description: "Isobutylparaben is excluded from the paraben preservative entry (Table 4 note 3) and banned (Table 1/849)",
    input: { productName: "Toner", market: "CN_NMPA", ingredients: ["Isobutylparaben"] },
    expectedStatus: "FAIL",
    expectedCitation: `${STSC} Table 1/849`,
  },
  {
    id: "cn-future-ban-butylphenyl-methylpropional",
    description: "Butylphenyl methylpropional: Table 1/1293 (2026 No.6) applies from 2028-01-01; before that WARN (policy under review)",
    input: { productName: "Perfumed Lotion", market: "CN_NMPA", ingredients: ["Butylphenyl Methylpropional"] },
    expectedStatus: "WARN",
    expectedCitation: `${STSC} Table 1/1293`,
  },
  {
    id: "cn-future-ban-ir3535",
    description: "IR3535 (Ethyl Butylacetylaminopropionate): Table 1/1298 (2026 No.113) applies from 2028-12-01; before that WARN (policy under review)",
    input: { productName: "Insect Repellent Lotion", market: "CN_NMPA", ingredients: ["Ethyl Butylacetylaminopropionate"] },
    expectedStatus: "WARN",
    expectedCitation: `${STSC} Table 1/1298`,
  },  // China claims (step 2.3): Regulation Art.16, NMPA 2021 No.49 catalogue, 2021 No.77 Art.19.
  {
    id: "cn-claim-whitening",
    description: "Whitening (祛斑美白) makes a product a special cosmetic (Regulation Art.16; Table 1/03): WARN, needs registration",
    input: { productName: "Brightening Serum", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Whitening"] },
    expectedStatus: "WARN",
    expectedCitation: `${CN_CLASS} Table 1/03`,
  },
  {
    id: "cn-claim-whitening-chinese",
    description: "美白 in Chinese matches the same entry",
    input: { productName: "Serum", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["美白淡斑"] },
    expectedStatus: "WARN",
    expectedCitation: `${CN_CLASS} Table 1/03`,
  },
  {
    id: "cn-claim-sunscreen",
    description: "An SPF claim makes a product a special cosmetic (Table 1/04): WARN",
    input: { productName: "Day Cream", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["SPF 30 sun protection"] },
    expectedStatus: "WARN",
    expectedCitation: `${CN_CLASS} Table 1/04`,
  },
  {
    id: "cn-claim-hair-dye",
    description: "Hair dye (染发) is a special cosmetic (Table 1/01): WARN",
    input: { productName: "Hair Color", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Permanent hair color"] },
    expectedStatus: "WARN",
    expectedCitation: `${CN_CLASS} Table 1/01`,
  },
  {
    id: "cn-claim-perm",
    description: "Perm/straightening (烫发) is a special cosmetic (Table 1/02): WARN",
    input: { productName: "Hair Cream", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["烫发"] },
    expectedStatus: "WARN",
    expectedCitation: `${CN_CLASS} Table 1/02`,
  },
  {
    id: "cn-claim-anti-hair-loss",
    description: "Anti-hair-loss (防脱发) is a special cosmetic (Table 1/05): WARN",
    input: { productName: "Shampoo", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Reduces hair loss"] },
    expectedStatus: "WARN",
    expectedCitation: `${CN_CLASS} Table 1/05`,
  },
  {
    id: "cn-claim-pregnancy",
    description: "Claiming suitability for pregnant women is a new-efficacy (special) cosmetic (Table 3/C): WARN",
    input: { productName: "Body Oil", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Safe for pregnant women"] },
    expectedStatus: "WARN",
    expectedCitation: `${CN_CLASS} Table 3/C`,
  },
  {
    id: "cn-claim-hair-growth",
    description: "Hair growth (促进生发) products are not cosmetics (Table 1/05 note): FAIL",
    input: { productName: "Hair Tonic", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["促进生发"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_CLASS} Table 1/05 note`,
  },
  {
    id: "cn-claim-hair-growth-english",
    description: "Promotes hair growth: same note, FAIL",
    input: { productName: "Hair Tonic", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Promotes hair regrowth"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_CLASS} Table 1/05 note`,
  },
  {
    id: "cn-claim-acne-antibacterial",
    description: "Antibacterial acne products are not cosmetics (Table 1/06 note): FAIL",
    input: { productName: "Spot Gel", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Antibacterial acne gel"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_CLASS} Table 1/06 note`,
  },
  {
    id: "cn-claim-scars",
    description: "Products for scars or burns are not cosmetics (Table 1/08 note): FAIL",
    input: { productName: "Repair Balm", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Fades scars"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_CLASS} Table 1/08 note`,
  },
  {
    id: "cn-claim-deodorant-antimicrobial",
    description: "Deodorant purely by killing bacteria is not a cosmetic (Table 1/14 note): FAIL",
    input: { productName: "Deodorant", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Kills odor-causing bacteria"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_CLASS} Table 1/14 note`,
  },
  {
    id: "cn-claim-hyperhidrosis",
    description: "Products for pathological hyperhidrosis are not cosmetics (Table 1/20 note): FAIL",
    input: { productName: "Antiperspirant", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["For hyperhidrosis"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_CLASS} Table 1/20 note`,
  },
  {
    id: "cn-claim-medical",
    description: "Medical claims are prohibited on labels (Labeling Measures Art.19(1)): FAIL",
    input: { productName: "Calming Cream", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Treats eczema"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_LABEL} Art.19(1)`,
  },
  {
    id: "cn-claim-medical-chinese",
    description: "治疗 / 消炎 are medical terms (Art.19(1)): FAIL",
    input: { productName: "Calming Cream", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["消炎止痒"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_LABEL} Art.19(1)`,
  },
  {
    id: "cn-claim-absolute",
    description: "Absolute words such as 最 / 第一 are prohibited (Art.19(2)): FAIL",
    input: { productName: "Cream", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["全网最有效的面霜"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_LABEL} Art.19(2)`,
  },
  {
    id: "cn-claim-guarantee",
    description: "Guarantees of efficacy or safety are prohibited (Art.19(10)): FAIL",
    input: { productName: "Cream", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["No side effects, guaranteed results"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_LABEL} Art.19(10)`,
  },
  {
    id: "cn-claim-doctor-endorsement",
    description: "Endorsement by medical institutions or their staff is prohibited (Art.19(9)): FAIL",
    input: { productName: "Cream", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Dermatologist recommended"] },
    expectedStatus: "FAIL",
    expectedCitation: `${CN_LABEL} Art.19(9)`,
  },
  {
    id: "cn-claim-moisturizing-ok",
    description: "Moisturizing (保湿, Table 1/11) is an ordinary cosmetic claim: no claim finding, PASS",
    input: { productName: "Hydrating Toner", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Moisturizing", "保湿"] },
    expectedStatus: "PASS",
    expectedCitation: `${IECIC}/2421`,
  },
];

const JP_STD = "Japan Standards for Cosmetics";
const JP_TAR = "Japan Tar Color Ordinance";

/** Japan (MHLW), Phase 3. Written before the data (step 3.1). */
export const JAPAN_GOLDEN_CASES: GoldenEvalCase[] = [
  {
    id: "jp-banned-monobenzone",
    description: "Hydroquinone monobenzyl ether (INCI Monobenzone) is banned (Appendix 1/18)",
    input: { productName: "Toner", market: "JP_MHLW", ingredients: ["Monobenzone"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 1/18`,
  },
  {
    id: "jp-banned-formaldehyde",
    description: "Formalin/formaldehyde is banned in Japan (Appendix 1/29)",
    input: { productName: "Shampoo", market: "JP_MHLW", ingredients: ["Formaldehyde"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 1/29`,
  },
  {
    id: "jp-banned-methanol",
    description: "Methyl alcohol is banned (Appendix 1/30)",
    input: { productName: "Toner", market: "JP_MHLW", ingredients: ["Methyl Alcohol"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 1/30`,
  },
  {
    id: "jp-banned-boric-acid",
    description: "Boric acid is banned (Appendix 1/28)",
    input: { productName: "Powder", market: "JP_MHLW", ingredients: ["Boric Acid"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 1/28`,
  },
  {
    id: "jp-banned-hydrogen-peroxide",
    description: "Hydrogen peroxide is banned in cosmetics (Appendix 1/7); oxidative hair dyes are quasi-drugs",
    input: { productName: "Hair Bleach", market: "JP_MHLW", ingredients: ["Hydrogen Peroxide"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 1/7`,
  },
  {
    id: "jp-banned-mercury-japanese",
    description: "The Japanese name 水銀 matches mercury and its compounds (Appendix 1/13)",
    input: { productName: "Cream", market: "JP_MHLW", ingredients: ["水銀"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 1/13`,
  },
  {
    id: "jp-preservative-phenoxyethanol-over",
    description: "Phenoxyethanol 1.2% exceeds 1.0 g/100 g (Appendix 3-1)",
    input: { productName: "Lotion", market: "JP_MHLW", ingredients: [{ name: "Phenoxyethanol", concentrationPct: 1.2 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 3-1: Phenoxyethanol`,
  },
  {
    id: "jp-preservative-phenoxyethanol-within",
    description: "Phenoxyethanol 0.5% is within its cap (Appendix 3-1): WARN to confirm",
    input: { productName: "Lotion", market: "JP_MHLW", ingredients: [{ name: "Phenoxyethanol", concentrationPct: 0.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${JP_STD} Appendix 3-1: Phenoxyethanol`,
  },
  {
    id: "jp-preservative-paraben-over",
    description: "Methylparaben 1.2% exceeds the 1.0 g total for p-oxybenzoic acid esters (Appendix 3-1)",
    input: { productName: "Cream", market: "JP_MHLW", ingredients: [{ name: "Methylparaben", concentrationPct: 1.2 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 3-1: p-Oxybenzoic acid esters and their sodium salts`,
  },
  {
    id: "jp-preservative-zpt-leave-on",
    description: "Zinc pyrithione 0.05% in a leave-on non-mucosa product exceeds 0.010 (Appendix 3-2)",
    input: { productName: "Scalp Tonic", market: "JP_MHLW", productType: "LEAVE_ON", ingredients: [{ name: "Zinc Pyrithione", concentrationPct: 0.05 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 3-2: Zinc pyrithione`,
  },
  {
    id: "jp-preservative-zpt-rinse-off",
    description: "Zinc pyrithione 0.08% in a rinse-off product is within 0.10 (Appendix 3-2): WARN",
    input: { productName: "Shampoo", market: "JP_MHLW", productType: "RINSE_OFF", ingredients: [{ name: "Zinc Pyrithione", concentrationPct: 0.08 }] },
    expectedStatus: "WARN",
    expectedCitation: `${JP_STD} Appendix 3-2: Zinc pyrithione`,
  },
  {
    id: "jp-preservative-mci-mit-leave-on",
    description: "MCI/MIT solution is allowed only in rinse-off non-mucosa products (Appendix 3-2): FAIL in leave-on",
    input: { productName: "Body Lotion", market: "JP_MHLW", productType: "LEAVE_ON", ingredients: ["Methylchloroisothiazolinone"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 3-2: Methylchloro isothiazolinone and methyl isothiazolinone solution`,
  },
  {
    id: "jp-uv-ehmc-within",
    description: "Ethylhexyl methoxycinnamate 10% is within 20 g/100 g (Appendix 4-2): WARN",
    input: { productName: "Sunscreen", market: "JP_MHLW", productCategory: "SUNSCREEN", ingredients: [{ name: "Ethylhexyl Methoxycinnamate", concentrationPct: 10 }] },
    expectedStatus: "WARN",
    expectedCitation: `${JP_STD} Appendix 4-2: 2-Ethylhexyl p-methoxycinnamate`,
  },
  {
    id: "jp-uv-ehmc-over",
    description: "Ethylhexyl methoxycinnamate 25% exceeds 20 g/100 g (Appendix 4-2)",
    input: { productName: "Sunscreen", market: "JP_MHLW", productCategory: "SUNSCREEN", ingredients: [{ name: "Ethylhexyl Methoxycinnamate", concentrationPct: 25 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 4-2: 2-Ethylhexyl p-methoxycinnamate`,
  },
  {
    id: "jp-uv-octocrylene-over",
    description: "Octocrylene 12% exceeds 10 g/100 g (Appendix 4-1)",
    input: { productName: "Sunscreen", market: "JP_MHLW", ingredients: [{ name: "Octocrylene", concentrationPct: 12 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 4-1: 2-Cyano-3,3-diphenyl prop-2-enoic acid 2-ethylhexyl ester (octocrylene)`,
  },
  {
    id: "jp-uv-oxybenzone-lip",
    description: "Benzophenone-3 6% in a lip product exceeds the 5.0 mucosa cap (Appendix 4-2)",
    input: { productName: "Lip Balm SPF", market: "JP_MHLW", productCategory: "LIP_PRODUCT", ingredients: [{ name: "Benzophenone-3", concentrationPct: 6 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 4-2: 2-Hydroxy-4-methoxybenzophenone`,
  },
  {
    id: "jp-restricted-thiram-leave-on",
    description: "Thiram 0.4% in a leave-on product exceeds 0.30 g (Appendix 2-2)",
    input: { productName: "Cream", market: "JP_MHLW", productType: "LEAVE_ON", ingredients: [{ name: "Thiram", concentrationPct: 0.4 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 2-2: Thiram`,
  },
  {
    id: "jp-restricted-sarcosinate-leave-on",
    description: "Sodium lauroyl sarcosinate is prohibited in leave-on cosmetics (Appendix 2-2)",
    input: { productName: "Cream", market: "JP_MHLW", productType: "LEAVE_ON", ingredients: ["Sodium Lauroyl Sarcosinate"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 2-2: Sodium lauroyl sarcosinate`,
  },
  {
    id: "jp-restricted-ubiquinone-over",
    description: "Ubidecarenone (INCI Ubiquinone) 0.05% exceeds 0.03 g (Appendix 2-3)",
    input: { productName: "Serum", market: "JP_MHLW", ingredients: [{ name: "Ubiquinone", concentrationPct: 0.05 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_STD} Appendix 2-3: Ubidecarenone`,
  },
  {
    id: "jp-tar-red-202-lipstick",
    description: "Red No.202 is a Part 2 tar color, allowed in all cosmetics: PASS in a lipstick",
    input: { productName: "Lipstick", market: "JP_MHLW", productCategory: "LIP_PRODUCT", ingredients: ["Red 202"] },
    expectedStatus: "PASS",
    expectedCitation: `${JP_TAR} Part 2/2`,
  },
  {
    id: "jp-tar-part3-lipstick",
    description: "Red No.404 is a Part 3 tar color, only for cosmetics not used on mucosa: FAIL in a lipstick",
    input: { productName: "Lipstick", market: "JP_MHLW", productCategory: "LIP_PRODUCT", ingredients: ["Red 404"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_TAR} Part 3/2`,
  },
  {
    id: "jp-tar-red-219-skin",
    description: "Red No.219 may be used only in hair and nail cosmetics (Standards §4): FAIL in a skin cream",
    input: { productName: "Tinted Cream", market: "JP_MHLW", productCategory: "SKIN_CARE", ingredients: ["Red 219"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_TAR} Part 2/13`,
  },
  {
    id: "jp-tar-red-219-nail",
    description: "Red No.219 in a nail polish: PASS",
    input: { productName: "Nail Polish", market: "JP_MHLW", productCategory: "NAIL_PRODUCT", ingredients: ["赤色219号"] },
    expectedStatus: "PASS",
    expectedCitation: `${JP_TAR} Part 2/13`,
  },
  {
    id: "jp-tar-unlisted",
    description: "A numbered tar color not in the Ordinance (Red No.299, synthetic test name) is not permitted: FAIL",
    input: { productName: "Blush", market: "JP_MHLW", ingredients: ["Red 299"] },
    expectedStatus: "FAIL",
    expectedCitation: `${JP_TAR}: not listed`,
  },
];

const KR_STD = "Korea MFDS Safety Standards";
const KR_COLOR = "Korea MFDS Colorant Notice Annex 1";
const KR_FUNC = "Korea Cosmetics Act Enforcement Rule";
const KR_AD = "Korea MFDS Ad Guideline";

/** South Korea (MFDS), Phase 3. Written before the data (step 3.1b). */
export const KOREA_GOLDEN_CASES: GoldenEvalCase[] = [
  {
    id: "kr-banned-lead-acetate",
    description: "Lead acetate is listed under lead and its compounds (Annex 1), Korean chemical name 아세트산납",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["아세트산납"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 1: 납 및 그 화합물`,
  },
  {
    id: "kr-banned-mercury-korean",
    description: "수은 matches mercury and its compounds (Annex 1)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["수은"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 1: 수은 및 그 화합물`,
  },
  {
    id: "kr-banned-chloroform",
    description: "Chloroform (CAS 67-66-3) is banned (Annex 1)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["Chloroform"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 1: 클로로포름`,
  },
  {
    id: "kr-banned-tretinoin",
    description: "Tretinoin is banned (Annex 1)",
    input: { productName: "Serum", market: "KR_MFDS", ingredients: ["Tretinoin"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 1: 트레티노인(레티노익애씨드 및 그 염류)`,
  },
  {
    id: "kr-banned-formaldehyde",
    description: "Formaldehyde is banned (Annex 1)",
    input: { productName: "Shampoo", market: "KR_MFDS", ingredients: ["Formaldehyde"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 1: 포름알데하이드 및 p-포름알데하이드`,
  },
  {
    id: "kr-conditional-methanol",
    description: "Methanol is banned except as a denaturant of ethanol/isopropanol up to 5% of the alcohol (Annex 1): WARN",
    input: { productName: "Toner", market: "KR_MFDS", ingredients: ["Methanol"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_STD} Annex 1: 메탄올(에탄올 및 이소프로필알콜의 변성제로서만 알콜 중 5%까지 사용)`,
  },
  {
    id: "kr-ppd-skin",
    description: "p-Phenylenediamine is allowed only in oxidative hair dyes (Annex 2): FAIL in a skin cream",
    input: { productName: "Cream", market: "KR_MFDS", productCategory: "SKIN_CARE", ingredients: ["p-Phenylenediamine"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (Hair dyes): p-페닐렌디아민`,
  },
  {
    id: "kr-ppd-dye-within",
    description: "p-Phenylenediamine 1.5% in an oxidative hair dye is within 2.0% (Annex 2): WARN",
    input: { productName: "Hair Color", market: "KR_MFDS", productCategory: "HAIR_DYE_OXIDATIVE", ingredients: [{ name: "p-Phenylenediamine", concentrationPct: 1.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_STD} Annex 2 (Hair dyes): p-페닐렌디아민`,
  },
  {
    id: "kr-ppd-dye-over",
    description: "p-Phenylenediamine 2.5% in an oxidative hair dye exceeds 2.0% (Annex 2)",
    input: { productName: "Hair Color", market: "KR_MFDS", productCategory: "HAIR_DYE_OXIDATIVE", ingredients: [{ name: "p-Phenylenediamine", concentrationPct: 2.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (Hair dyes): p-페닐렌디아민`,
  },
  {
    id: "kr-phenoxyethanol-over",
    description: "Phenoxyethanol 1.2% exceeds 1.0% (Annex 2 preservatives)",
    input: { productName: "Lotion", market: "KR_MFDS", ingredients: [{ name: "Phenoxyethanol", concentrationPct: 1.2 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (Preservatives): 페녹시에탄올`,
  },
  {
    id: "kr-phenoxyethanol-korean",
    description: "The Korean name 페녹시에탄올 at 0.5%: within limit, WARN",
    input: { productName: "Lotion", market: "KR_MFDS", ingredients: [{ name: "페녹시에탄올", concentrationPct: 0.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_STD} Annex 2 (Preservatives): 페녹시에탄올`,
  },
  {
    id: "kr-mit-leave-on",
    description: "Methylisothiazolinone is allowed only in rinse-off products (Annex 2): FAIL in leave-on",
    input: { productName: "Lotion", market: "KR_MFDS", productType: "LEAVE_ON", ingredients: ["Methylisothiazolinone"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (Preservatives): 메칠이소치아졸리논`,
  },
  {
    id: "kr-mit-rinse-off",
    description: "Methylisothiazolinone 0.001% in a rinse-off product is within 0.0015%: WARN",
    input: { productName: "Shampoo", market: "KR_MFDS", productType: "RINSE_OFF", ingredients: [{ name: "Methylisothiazolinone", concentrationPct: 0.001 }] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_STD} Annex 2 (Preservatives): 메칠이소치아졸리논`,
  },
  {
    id: "kr-benzethonium-lip",
    description: "Benzethonium chloride is banned in products used on mucosa (Annex 2): FAIL in a lip product",
    input: { productName: "Lip Balm", market: "KR_MFDS", productCategory: "LIP_PRODUCT", ingredients: ["Benzethonium Chloride"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (Preservatives): 벤제토늄클로라이드`,
  },
  {
    id: "kr-climbazole-skin",
    description: "Climbazole is allowed only in hair products (Annex 2): FAIL in a skin cream",
    input: { productName: "Cream", market: "KR_MFDS", productCategory: "SKIN_CARE", ingredients: ["Climbazole"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (Preservatives): 클림바졸[1-(4-클로로페녹시)-1-(1H-이미다졸릴)-3, 3-디메칠-2-부타논]`,
  },
  {
    id: "kr-ehmc-over",
    description: "Ethylhexyl methoxycinnamate 10% exceeds 7.5% (Annex 2 UV filters)",
    input: { productName: "Sunscreen", market: "KR_MFDS", ingredients: [{ name: "Ethylhexyl Methoxycinnamate", concentrationPct: 10 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (UV filters): 에칠헥실메톡시신나메이트`,
  },
  {
    id: "kr-homosalate-within",
    description: "Homosalate 8% is within 10% (Annex 2 UV filters): WARN",
    input: { productName: "Sunscreen", market: "KR_MFDS", ingredients: [{ name: "Homosalate", concentrationPct: 8 }] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_STD} Annex 2 (UV filters): 호모살레이트`,
  },
  {
    id: "kr-resorcinol-cream",
    description: "Resorcinol 0.2% in a skin cream exceeds the 0.1% limit for non-hair-dye products (Annex 2 other)",
    input: { productName: "Cream", market: "KR_MFDS", productCategory: "SKIN_CARE", ingredients: [{ name: "Resorcinol", concentrationPct: 0.2 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (Other): 레조시놀`,
  },
  {
    id: "kr-resorcinol-dye",
    description: "Resorcinol 1.5% in an oxidative hair dye is within 2.0% (Annex 2): WARN",
    input: { productName: "Hair Color", market: "KR_MFDS", productCategory: "HAIR_DYE_OXIDATIVE", ingredients: [{ name: "Resorcinol", concentrationPct: 1.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_STD} Annex 2 (Other): 레조시놀`,
  },
  {
    id: "kr-toluene-skin",
    description: "Toluene is allowed only in nail products (Annex 2 other): FAIL in a skin cream",
    input: { productName: "Cream", market: "KR_MFDS", productCategory: "SKIN_CARE", ingredients: ["Toluene"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (Other): 톨루엔`,
  },
  {
    id: "kr-urea-over",
    description: "Urea 12% exceeds 10% (Annex 2 other)",
    input: { productName: "Foot Cream", market: "KR_MFDS", ingredients: [{ name: "Urea", concentrationPct: 12 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_STD} Annex 2 (Other): 우레아`,
  },
  // Colorants: MFDS Notice 2023-61 Annex 1 (positive list), Art.4 lakes
  {
    id: "kr-color-tartrazine-ci-lip",
    description: "CI 19140 (Yellow 4, Tartrazine) is a permitted colorant with no use limit",
    input: { productName: "Lipstick", market: "KR_MFDS", productCategory: "LIP_PRODUCT", ingredients: ["CI 19140"] },
    expectedStatus: "PASS",
    expectedCitation: `${KR_COLOR}/46`,
  },
  {
    id: "kr-color-yellow4-al-lake",
    description: "Aluminum lake of 황색 4 호 is permitted (Art.4)",
    input: { productName: "Lipstick", market: "KR_MFDS", productCategory: "LIP_PRODUCT", ingredients: ["황색4호 알루미늄레이크"] },
    expectedStatus: "PASS",
    expectedCitation: `${KR_COLOR}/46`,
  },
  {
    id: "kr-color-green204-lip",
    description: "녹색 204 호 may not be used on the lips or around the eyes",
    input: { productName: "Lip Tint", market: "KR_MFDS", productCategory: "LIP_PRODUCT", ingredients: [{ name: "녹색 204호", concentrationPct: 0.005 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_COLOR}/1`,
  },
  {
    id: "kr-color-red205-over-limit",
    description: "적색 205 호 (Lithol Red) is limited to 3%",
    input: { productName: "Blush", market: "KR_MFDS", productCategory: "MAKEUP", ingredients: [{ name: "적색 205호", concentrationPct: 4 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_COLOR}/6`,
  },
  {
    id: "kr-color-red205-barium-lake",
    description: "적색 205 호 is marked *: its barium lake is not permitted (Annex 1 note)",
    input: { productName: "Blush", market: "KR_MFDS", productCategory: "MAKEUP", ingredients: ["적색 205호 바륨레이크"] },
    expectedStatus: "FAIL",
    expectedCitation: "Korea MFDS Colorant Notice: not listed",
  },
  {
    id: "kr-color-unlisted-ci",
    description: "A CI number not in Annex 1 may not be used",
    input: { productName: "Eyeshadow", market: "KR_MFDS", productCategory: "EYE_PRODUCT", ingredients: ["CI 12345"] },
    expectedStatus: "FAIL",
    expectedCitation: "Korea MFDS Colorant Notice: not listed",
  },
  {
    id: "kr-color-red106-leave-on",
    description: "적색 106 호 is for rinse-off products and hair dyes only",
    input: { productName: "Lotion", market: "KR_MFDS", productType: "LEAVE_ON", ingredients: ["적색 106호"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_COLOR}/51`,
  },
  {
    id: "kr-color-red106-rinse-off",
    description: "적색 106 호 in a rinse-off product is permitted",
    input: { productName: "Body Wash", market: "KR_MFDS", productType: "RINSE_OFF", ingredients: ["적색 106호"] },
    expectedStatus: "PASS",
    expectedCitation: `${KR_COLOR}/51`,
  },
  {
    id: "kr-color-basic-red-76-skin",
    description: "Basic Red 76 is for hair dyes only",
    input: { productName: "Cream", market: "KR_MFDS", productCategory: "SKIN_CARE", ingredients: ["Basic Red 76"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_COLOR}/105`,
  },
  {
    id: "kr-color-basic-red-76-dye",
    description: "Basic Red 76 at 1.5% in a hair dye is within its 2% limit",
    input: { productName: "Hair Color", market: "KR_MFDS", productCategory: "HAIR_DYE_NON_OXIDATIVE", ingredients: [{ name: "Basic Red 76", concentrationPct: 1.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_COLOR}/105`,
  },
  {
    id: "kr-color-orange401-lip",
    description: "등색 401 호 may not be used on mucous membranes (lip products)",
    input: { productName: "Lip Gloss", market: "KR_MFDS", productCategory: "LIP_PRODUCT", ingredients: ["등색 401호"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_COLOR}/57`,
  },
  {
    id: "kr-color-red2-children",
    description: "적색 2 호 is barred from products for infants and children 13 or under: kept as text",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["적색 2호"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_COLOR}/26`,
  },
  {
    id: "kr-color-iron-oxide-eye",
    description: "CI 77491 (iron oxide red) is permitted in eye products",
    input: { productName: "Eyeshadow", market: "KR_MFDS", productCategory: "EYE_PRODUCT", ingredients: ["CI 77491"] },
    expectedStatus: "PASS",
    expectedCitation: `${KR_COLOR}/81`,
  },
  // Claims: Enforcement Rule Art.2 (functional cosmetics), MFDS advertising guideline 2026 Annex 1
  {
    id: "kr-claim-whitening",
    description: "미백 is a functional cosmetic claim (Enforcement Rule Art.2(1)-(2)): WARN, needs MFDS review or report",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["미백 크림"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_FUNC} Art.2(1)-(2)`,
  },
  {
    id: "kr-claim-whitening-en",
    description: "'Whitening' is printed in the guideline as a functional term",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["Whitening"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_FUNC} Art.2(1)-(2)`,
  },
  {
    id: "kr-claim-spots-help",
    description: "기미·주근깨 완화에 도움 is the whitening functional wording (guideline Annex 2, 1.)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["기미, 주근깨 완화에 도움"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_FUNC} Art.2(1)-(2)`,
  },
  {
    id: "kr-claim-spots-remove",
    description: "Removing 기미 (hyperpigmentation) is a drug claim (guideline Annex 1)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["기미 제거"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 기미, 주근깨`,
  },
  {
    id: "kr-claim-wrinkle",
    description: "주름 개선 is a functional claim (Art.2(3))",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["주름 개선"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_FUNC} Art.2(3)`,
  },
  {
    id: "kr-claim-wrinkle-en",
    description: "Anti-wrinkle is a functional claim (Art.2(3))",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["Anti-wrinkle"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_FUNC} Art.2(3)`,
  },
  {
    id: "kr-claim-spf",
    description: "SPF/PA is a UV-protection functional claim (Art.2(5))",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["SPF50+ PA++++"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_FUNC} Art.2(5)`,
  },
  {
    id: "kr-claim-hair-loss",
    description: "탈모 증상 완화에 도움 is a functional claim (Art.2(8))",
    input: { productName: "Shampoo", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["탈모 증상 완화에 도움"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_FUNC} Art.2(8)`,
  },
  {
    id: "kr-claim-hair-loss-prevent",
    description: "탈모방지 is a drug claim (guideline Annex 1, hair)",
    input: { productName: "Shampoo", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["탈모방지 샴푸"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 탈모방지, 탈모치료`,
  },
  {
    id: "kr-claim-acne-functional",
    description: "여드름성 피부 완화 is a functional claim (Art.2(9))",
    input: { productName: "Cleanser", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["여드름성 피부 완화에 도움"] },
    expectedStatus: "WARN",
    expectedCitation: `${KR_FUNC} Art.2(9)`,
  },
  {
    id: "kr-claim-acne-treat",
    description: "여드름 치료 is a drug claim (guideline Annex 1)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["여드름 치료"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 여드름`,
  },
  {
    id: "kr-claim-atopy",
    description: "아토피 is a disease claim (guideline Annex 1)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["아토피 피부 개선"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 아토피`,
  },
  {
    id: "kr-claim-regeneration",
    description: "피부재생 is a physiological-activity claim (guideline Annex 1)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["피부 재생"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 피부재생, 세포 재생`,
  },
  {
    id: "kr-claim-hair-growth",
    description: "발모 is a hair drug claim (guideline Annex 1)",
    input: { productName: "Tonic", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["발모 촉진"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 발모·육모·양모`,
  },
  {
    id: "kr-claim-dermatology-only",
    description: "피부과전용 is a misleading endorsement (guideline Annex 1, Art.13(1)4)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["피부과전용 화장품"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 병원용, 병원전용, 피부과전용, 피부과시술용, 약국용, 약국전용 화장품`,
  },
  {
    id: "kr-claim-stem-cell",
    description: "줄기세포 화장품 suggests human stem cells (guideline Annex 1)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["줄기세포 화장품"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 인체 유래 줄기세포`,
  },
  {
    id: "kr-claim-cosmeceutical",
    description: "코스메슈티컬 may be mistaken for a drug (guideline Annex 1)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["코스메슈티컬"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 메디슨(medicine), 드럭(drug), 코스메슈티컬, 치유`,
  },
  {
    id: "kr-claim-diet",
    description: "다이어트 is a body-improvement claim (guideline Annex 1)",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["다이어트 효과"] },
    expectedStatus: "FAIL",
    expectedCitation: `${KR_AD} Annex 1: 다이어트, 체중감량`,
  },
  {
    id: "kr-claim-acne-suitable-ok",
    description: "여드름성 피부에 사용에 적합 is a substantiation claim (guideline Annex 2), not a banned one: PASS",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["여드름성 피부에 사용에 적합"] },
    expectedStatus: "PASS",
    expectedCitation: `${KR_COLOR}/81`,
  },
  {
    id: "kr-claim-moisture-itch-ok",
    description: "Temporary relief of dryness itch through moisturizing is excepted (guideline Annex 1 note): PASS",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["보습으로 건조로 인한 가려움의 일시적 완화에 도움"] },
    expectedStatus: "PASS",
    expectedCitation: `${KR_COLOR}/81`,
  },
  {
    id: "kr-claim-moisturizing-ok",
    description: "보습 is an ordinary cosmetic claim: PASS",
    input: { productName: "Cream", market: "KR_MFDS", ingredients: ["CI 77491"], claims: ["보습", "Moisturizing"] },
    expectedStatus: "PASS",
    expectedCitation: `${KR_COLOR}/81`,
  },
];

/** Run all golden eval cases and report overall accuracy. */
export async function runEvals(
  cases: GoldenEvalCase[] = GOLDEN_CASES,
  options: EvaluateOptions = {}
): Promise<EvalSummary> {
  const results: EvalCaseResult[] = [];

  for (const testCase of cases) {
    const verdict = await evaluateCompliance(testCase.input, {
      ...options,
      allowPlannedMarkets: true,
    });
    const hasExpectedCitation = verdict.findings.some(
      (f) => f.citation === testCase.expectedCitation
    );
    const passed =
      verdict.status === testCase.expectedStatus && hasExpectedCitation;

    results.push({
      id: testCase.id,
      passed,
      actualStatus: verdict.status,
      expectedStatus: testCase.expectedStatus,
      hasExpectedCitation,
      pending: testCase.pending,
    });
  }

  const passedCount = results.filter((r) => r.passed).length;
  const total = results.length;

  return {
    total,
    passed: passedCount,
    failed: total - passedCount,
    accuracy: total === 0 ? 0 : passedCount / total,
    results,
  };
}
