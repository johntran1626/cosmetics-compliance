import type { GoldenEvalCase } from "../run";

const P3 = "India IS 4707 Part 3";
const base = { productName: "India preservative test", market: "IN_CDSCO" } as const;

/** India IS 4707 golden cases (part3): preservatives allowed with restriction, IS 4707 (Part 3) : 2025. */
export const CASES: GoldenEvalCase[] = [
  {
    id: "in-p3-phenoxyethanol-pass",
    description: "Face cream with 0.5% phenoxyethanol: half the 1.0% cap (xxvi), no other conditions: PASS",
    input: { ...base, productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: ["Aqua", "Glycerin", { name: "Phenoxyethanol", concentrationPct: 0.5 }] },
    expectedStatus: "PASS",
    expectedCitation: `${P3}/xxvi`,
  },
  {
    id: "in-p3-phenoxyethanol-near-limit",
    description: "Body lotion with 0.9% phenoxyethanol: 90% of the 1.0% cap (xxvi): WARN near limit",
    input: { ...base, productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: ["Aqua", { name: "Phenoxyethanol", concentrationPct: 0.9 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P3}/xxvi`,
  },
  {
    id: "in-p3-phenoxyethanol-over",
    description: "Serum with 1.2% phenoxyethanol: over the 1.0% cap (xxvi): FAIL",
    input: { ...base, productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: ["Aqua", { name: "Phenoxyethanol", concentrationPct: 1.2 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P3}/xxvi`,
  },
  {
    id: "in-p3-mit-leave-on",
    description: "Leave-on lotion with methylisothiazolinone: rinse-off products only (l): FAIL on product type",
    input: { ...base, productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: ["Aqua", { name: "Methylisothiazolinone", concentrationPct: 0.001 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P3}/l`,
  },
  {
    id: "in-p3-mit-shampoo",
    description: "Shampoo with 0.001% methylisothiazolinone: within the rinse-off cap, but MIT and MCI/MIT may not be combined (l): WARN",
    input: { ...base, productType: "RINSE_OFF", productCategory: "HAIR_CARE", ingredients: ["Aqua", "Sodium Laureth Sulfate", { name: "Methylisothiazolinone", concentrationPct: 0.001 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P3}/l`,
  },
  {
    id: "in-p3-benzoic-acid-mouthwash-over",
    description: "Mouthwash with 2% benzoic acid: oral products are capped at 1.7% (i), not the 2.5% rinse-off cap: FAIL",
    input: { ...base, productType: "RINSE_OFF", productCategory: "ORAL_HYGIENE", ingredients: ["Aqua", { name: "Benzoic Acid", concentrationPct: 2 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P3}/i`,
  },
  {
    id: "in-p3-benzoic-acid-shampoo-pass",
    description: "Shampoo with 1% benzoic acid: 40% of the 2.5% rinse-off cap (i): PASS",
    input: { ...base, productType: "RINSE_OFF", productCategory: "HAIR_CARE", ingredients: ["Aqua", { name: "Benzoic Acid", concentrationPct: 1 }] },
    expectedStatus: "PASS",
    expectedCitation: `${P3}/i`,
  },
  {
    id: "in-p3-sodium-benzoate-salt",
    description: "Toner with 0.4% sodium benzoate: the 0.5% leave-on cap is counted as benzoic acid (i), so the salt WARNs",
    input: { ...base, productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: ["Aqua", { name: "Sodium Benzoate", concentrationPct: 0.4 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P3}/i`,
  },
  {
    id: "in-p3-potassium-sorbate-salt",
    description: "Cream with potassium sorbate: a salt of sorbic acid, cap 0.6% as acid (iv): WARN",
    input: { ...base, productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: ["Aqua", { name: "Potassium Sorbate", concentrationPct: 0.3 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P3}/iv`,
  },
  {
    id: "in-p3-chlorocresol-lipstick",
    description: "Lipstick with chlorocresol: not in products applied on mucous membranes (xxi): FAIL on category",
    input: { ...base, productType: "LEAVE_ON", productCategory: "LIP_PRODUCT", ingredients: ["Ricinus Communis Seed Oil", { name: "p-Chloro-m-Cresol", concentrationPct: 0.1 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P3}/xxi`,
  },
  {
    id: "in-p3-ipbc-deodorant-near-limit",
    description: "Deodorant with 0.007% iodopropynyl butylcarbamate: 93% of the 0.0075% deodorant cap (xlix): WARN",
    input: { ...base, productType: "LEAVE_ON", productCategory: "DEODORANT_ANTIPERSPIRANT", ingredients: ["Aqua", { name: "Iodopropynyl Butylcarbamate", concentrationPct: 0.007 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P3}/xlix`,
  },
  {
    id: "in-p3-ipbc-deodorant-over",
    description: "Deodorant with 0.009% iodopropynyl butylcarbamate: under the 0.01% leave-on cap but over the 0.0075% deodorant cap (xlix): FAIL",
    input: { ...base, productType: "LEAVE_ON", productCategory: "DEODORANT_ANTIPERSPIRANT", ingredients: ["Aqua", { name: "Iodopropynyl Butylcarbamate", concentrationPct: 0.009 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P3}/xlix`,
  },
  {
    id: "in-p3-thimerosal-skin-cream",
    description: "Skin cream with thimerosal (alias of thiomersal): eye products only (xiii): FAIL on category",
    input: { ...base, productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: ["Aqua", { name: "Thimerosal", concentrationPct: 0.001 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P3}/xiii`,
  },
  {
    id: "in-p3-phenoxyisopropanol-dual-use",
    description: "Leave-on cream with 1.5% phenoxyisopropanol: a (*) entry, other concentrations allowed for other purposes (xxxvi): WARN, not FAIL",
    input: { ...base, productType: "LEAVE_ON", productCategory: "SKIN_CARE", ingredients: ["Aqua", { name: "Phenoxyisopropanol", concentrationPct: 1.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P3}/xxxvi`,
  },
  {
    id: "in-p3-dmdm-hydantoin-near-limit",
    description: "Conditioner with 0.5% DMDM hydantoin: 83% of the 0.6% cap (xxix): WARN near limit",
    input: { ...base, productType: "RINSE_OFF", productCategory: "HAIR_CARE", ingredients: ["Aqua", { name: "DMDM Hydantoin", concentrationPct: 0.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P3}/xxix`,
  },
];
