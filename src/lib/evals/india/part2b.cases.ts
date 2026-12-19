import type { GoldenEvalCase } from "../run";

const B = "India IS 4707 Part 2 Annex B";
const base = { productName: "India test", market: "IN_CDSCO" } as const;
const lotion = { ...base, productCategory: "SKIN_CARE", productType: "LEAVE_ON" } as const;
const shampoo = { ...base, productCategory: "HAIR_CARE", productType: "RINSE_OFF" } as const;
const semiDye = { ...base, productCategory: "HAIR_DYE_NON_OXIDATIVE", productType: "RINSE_OFF" } as const;
const oxDye = { ...base, productCategory: "HAIR_DYE_OXIDATIVE", productType: "RINSE_OFF" } as const;

/**
 * India IS 4707 golden cases (part2b): Part 2 Annex B, substances allowed only with the
 * restrictions and conditions laid down, with Amendment No. 1 (2026): Sl No 66-89 substituted,
 * 300-301 corrected, 303-304 deleted (the deletions are checked in src/lib/evals/india-part2b.test.ts).
 */
export const CASES: GoldenEvalCase[] = [
  {
    id: "in-p2b-laureth-9-lotion-pass",
    description: "Body lotion with 1% Laureth-9 (#305: 3.0% in leave-on, no other conditions): PASS",
    input: { ...lotion, ingredients: ["Aqua", "Glycerin", { name: "Laureth-9", concentrationPct: 1 }] },
    expectedStatus: "PASS",
    expectedCitation: `${B}/305`,
  },
  {
    id: "in-p2b-laureth-9-near-limit",
    description: "Body lotion with 2.5% Laureth-9: 83% of the 3.0% leave-on cap is near the limit (WARN)",
    input: { ...lotion, ingredients: ["Aqua", { name: "Laureth-9", concentrationPct: 2.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${B}/305`,
  },
  {
    id: "in-p2b-polidocanol-shampoo-over-limit",
    description: "Shampoo with 4.5% Polidocanol (name printed beside Laureth-9, #305: 4.0% in rinse-off): FAIL",
    input: { ...shampoo, ingredients: ["Aqua", { name: "Polidocanol", concentrationPct: 4.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${B}/305`,
  },
  {
    id: "in-p2b-toluene-lotion-wrong-field",
    description: "Toluene in a body lotion: #180 allows it only in nail products: FAIL",
    input: { ...lotion, ingredients: ["Aqua", { name: "Toluene", concentrationPct: 1 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${B}/180`,
  },
  {
    id: "in-p2b-ppd-face-cream-fail",
    description: "p-Phenylenediamine in a face cream: #8a/#8b allow it only in oxidative hair dyes and eyelash dyes: FAIL",
    input: { ...lotion, ingredients: ["Aqua", { name: "p-Phenylenediamine", concentrationPct: 0.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${B}/8a`,
  },
  {
    id: "in-p2b-ppd-oxidative-dye-warn",
    description: "Oxidative hair dye with p-Phenylenediamine: allowed, 2% after mixing and label warnings (#8a): WARN",
    input: { ...oxDye, ingredients: ["Aqua", { name: "p-Phenylenediamine", concentrationPct: 1 }] },
    expectedStatus: "WARN",
    expectedCitation: `${B}/8a`,
  },
  {
    id: "in-p2b-climbazole-leave-on-fail",
    description: "Leave-on hair tonic with Climbazole: #302 allows it only in rinse-off antidandruff shampoo: FAIL",
    input: { ...base, productCategory: "HAIR_CARE", productType: "LEAVE_ON", ingredients: ["Aqua", { name: "Climbazole", concentrationPct: 0.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${B}/302`,
  },
  {
    id: "in-p2b-acid-orange-7-semi-dye-over-limit",
    description: "Semi-permanent hair dye with 0.6% Acid Orange 7 (#311: 0.5% in non-oxidative hair dyes): FAIL",
    input: { ...semiDye, ingredients: ["Aqua", { name: "Acid Orange 7", concentrationPct: 0.6 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${B}/311`,
  },
  {
    id: "in-p2b-acid-orange-7-soap-colourant-warn",
    description: "Acid Orange 7 colouring a body wash: also a Part 1 colourant (CI 15510), so #311 WARNs outside hair dyes instead of failing",
    input: { ...base, productCategory: "BATH", productType: "RINSE_OFF", ingredients: ["Aqua", { name: "Acid Orange 7", concentrationPct: 0.01 }] },
    expectedStatus: "WARN",
    expectedCitation: `${B}/311`,
  },
  {
    id: "in-p2b-disodium-fluorophosphate-toothpaste",
    description: "Toothpaste with Disodium fluorophosphate (#27, chemical name of sodium monofluorophosphate): 0.10% counted as F, so WARN",
    input: { ...base, productCategory: "ORAL_HYGIENE", productType: "RINSE_OFF", ingredients: ["Aqua", { name: "Disodium fluorophosphate", concentrationPct: 0.76 }] },
    expectedStatus: "WARN",
    expectedCitation: `${B}/27`,
  },
  {
    id: "in-p2b-sodium-mfp-face-cream-fail",
    description: "Sodium monofluorophosphate in a face cream: #27 allows it only in oral products: FAIL",
    input: { ...lotion, ingredients: ["Aqua", { name: "Sodium monofluorophosphate", concentrationPct: 0.1 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${B}/27`,
  },
  {
    id: "in-p2b-linalool-amd1-warn",
    description: "Body lotion with Linalool: Amendment No. 1 (#81) requires it on the ingredient list above 0.001% in leave-on: WARN",
    input: { ...lotion, ingredients: ["Aqua", "Parfum", { name: "Linalool", concentrationPct: 0.05 }] },
    expectedStatus: "WARN",
    expectedCitation: `${B}/81 (Amd. 1)`,
  },
  {
    id: "in-p2b-tagetes-minuta-amd1-over-limit",
    description: "Leave-on cream with 0.02% Tagetes minuta flower oil (#300 as corrected by Amd. 1: 0.01% in leave-on): FAIL",
    input: { ...lotion, ingredients: ["Aqua", { name: "Tagetes minuta flower oil", concentrationPct: 0.02 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${B}/300 (Amd. 1)`,
  },
  {
    id: "in-p2b-diaminopyrimidine-oxide-shampoo-pass",
    description: "Shampoo with 1% Diaminopyrimidine oxide (#90: hair products, 1.5%, no other conditions): PASS",
    input: { ...shampoo, ingredients: ["Aqua", { name: "Diaminopyrimidine oxide", concentrationPct: 1 }] },
    expectedStatus: "PASS",
    expectedCitation: `${B}/90`,
  },
];
