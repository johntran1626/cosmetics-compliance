import type { GoldenEvalCase } from "../run";

const P1 = "India IS 4707 Part 1";

/** India IS 4707 golden cases (part1): Table 1 colourants, with Amendment No. 1 (2023). */
export const CASES: GoldenEvalCase[] = [
  {
    id: "in-p1-lipstick-ci-15880-pass",
    description: "Lipstick with CI 15880 (Part 1 #29, all products, no conditions): PASS",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "LIP_PRODUCT", productType: "LEAVE_ON", ingredients: [{ name: "CI 15880", concentrationPct: 1 }] },
    expectedStatus: "PASS",
    expectedCitation: `${P1}/29`,
  },
  {
    id: "in-p1-lake-suffix-pass",
    description: "A lake written with a salt suffix (CI 15880:1) is covered by #29 (note 1: lakes and salts equally allowed)",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "LIP_PRODUCT", productType: "LEAVE_ON", ingredients: [{ name: "CI 15880:1", concentrationPct: 1 }] },
    expectedStatus: "PASS",
    expectedCitation: `${P1}/29`,
  },
  {
    id: "in-p1-eye-excluded-fail",
    description: "Eye shadow with CI 15510 (#21, not to be used in eye products): FAIL",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "EYE_PRODUCT", productType: "LEAVE_ON", ingredients: [{ name: "CI 15510", concentrationPct: 0.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P1}/21`,
  },
  {
    id: "in-p1-mucous-lip-fail",
    description: "Lip gloss with CI 11680 (#4, not on mucous membranes): FAIL",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "LIP_PRODUCT", productType: "LEAVE_ON", ingredients: [{ name: "CI 11680", concentrationPct: 0.5 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P1}/4`,
  },
  {
    id: "in-p1-rinse-off-only-leave-on-fail",
    description: "Body lotion (leave-on) with CI 42080 (#62, rinse-off products only): FAIL",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "SKIN_CARE", productType: "LEAVE_ON", ingredients: [{ name: "CI 42080", concentrationPct: 0.01 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P1}/62`,
  },
  {
    id: "in-p1-rinse-off-only-shampoo-pass",
    description: "Shampoo (rinse-off) with CI 42080 (#62, rinse-off products only): PASS",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "HAIR_CARE", productType: "RINSE_OFF", ingredients: [{ name: "CI 42080", concentrationPct: 0.01 }] },
    expectedStatus: "PASS",
    expectedCitation: `${P1}/62`,
  },
  {
    id: "in-p1-ci-45350-over-limit",
    description: "CI 45350 at 7% is over the 6 percent maximum (#74): FAIL",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "BATH", productType: "RINSE_OFF", ingredients: [{ name: "CI 45350", concentrationPct: 7 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P1}/74`,
  },
  {
    id: "in-p1-ci-45350-within-limit",
    description: "CI 45350 at 2% is a third of the 6 percent maximum (#74), no other conditions: PASS",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "BATH", productType: "RINSE_OFF", ingredients: [{ name: "CI 45350", concentrationPct: 2 }] },
    expectedStatus: "PASS",
    expectedCitation: `${P1}/74`,
  },
  {
    id: "in-p1-ci-12085-near-limit",
    description: "CI 12085 at 2.5% is 83% of the 3 percent maximum (#9): WARN near limit",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "MAKEUP", productType: "LEAVE_ON", ingredients: [{ name: "CI 12085", concentrationPct: 2.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P1}/9`,
  },
  {
    id: "in-p1-ci-42520-ppm-over",
    description: "Shampoo with CI 42520 at 0.001% (10 ppm) is over the 5 ppm maximum (#67): FAIL",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "HAIR_CARE", productType: "RINSE_OFF", ingredients: [{ name: "CI 42520", concentrationPct: 0.001 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${P1}/67`,
  },
  {
    id: "in-p1-magnesium-stearate-alias",
    description: "Face powder listing Magnesium Stearate: a name printed under #151 (stearates), no conditions: PASS",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "MAKEUP", productType: "LEAVE_ON", ingredients: [{ name: "Magnesium Stearate", concentrationPct: 3 }] },
    expectedStatus: "PASS",
    expectedCitation: `${P1}/151`,
  },
  {
    id: "in-p1-zinc-oxide-inhalation",
    description: "Loose powder with Zinc oxide (#145: not in applications that may expose the lungs by inhalation): WARN",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "MAKEUP", productType: "LEAVE_ON", ingredients: [{ name: "Zinc Oxide", concentrationPct: 5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P1}/145`,
  },
  {
    id: "in-p1-titanium-dioxide-purity",
    description: "Foundation with CI 77891 (#144): column 9 purity criteria (Directive 95/45/EC, E 171) kept as a condition: WARN",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "MAKEUP", productType: "LEAVE_ON", ingredients: [{ name: "CI 77891", concentrationPct: 5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P1}/144`,
  },
  {
    id: "in-p1-amd1-ci-15500",
    description: "CI 15500, added by Amendment No. 1 (2023) as #158-160, no conditions: PASS",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "SKIN_CARE", productType: "LEAVE_ON", ingredients: [{ name: "CI 15500", concentrationPct: 0.1 }] },
    expectedStatus: "PASS",
    expectedCitation: `${P1}/158 (Amd. 1)`,
  },
  {
    id: "in-p1-ci-45396-lip",
    description: "Lip balm with CI 45396 at 0.5% (#77: 1 percent and free acid form only in lip products): WARN for the free-acid condition",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "LIP_PRODUCT", productType: "LEAVE_ON", ingredients: [{ name: "CI 45396", concentrationPct: 0.5 }] },
    expectedStatus: "WARN",
    expectedCitation: `${P1}/77`,
  },
];
