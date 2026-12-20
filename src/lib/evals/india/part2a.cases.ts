import type { GoldenEvalCase } from "../run";

const A = "India IS 4707 Part 2 Annex A";
const skin = { productName: "India test", market: "IN_CDSCO", productCategory: "SKIN_CARE", productType: "LEAVE_ON" } as const;

/**
 * India IS 4707 golden cases (part2a): Part 2 Annex A, substances that must not form part of
 * cosmetic products. Amendment No. 1 (2026) changes only Annex B, so no Annex A case is amended.
 * Bans carry no %, so there is no near-limit or PASS case from this part (lookalikes that must
 * raise nothing are in src/lib/evals/india-part2a.test.ts).
 */
export const CASES: GoldenEvalCase[] = [
  {
    id: "in-p2a-chloroform-fail",
    description: "Chloroform in a face cream is banned outright (Annex A/363)",
    input: { ...skin, ingredients: ["Aqua", "Glycerin", { name: "Chloroform", concentrationPct: 0.1 }] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/363`,
  },
  {
    id: "in-p2a-musk-ambrette-alias",
    description: "Musk Ambrette, the name printed in brackets after 4-tert-Butyl-3-methoxy-2,6-dinitrotoluene (Annex A/409)",
    input: { ...skin, productCategory: "FRAGRANCE", ingredients: ["Alcohol Denat.", "Musk Ambrette"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/409`,
  },
  {
    id: "in-p2a-methotrexate-inn",
    description: "Methotrexate (*): the INN asterisk is a marker, not part of the name (Annex A/6)",
    input: { ...skin, ingredients: ["Water", "Methotrexate"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/6`,
  },
  {
    id: "in-p2a-lobeline-group",
    description: "\"Lobeline (*) and its salts\" bans the base substance by name (Annex A/217)",
    input: { ...skin, ingredients: ["Water", "Lobeline"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/217`,
  },
  {
    id: "in-p2a-curarine-combined",
    description: "\"Curare and curarine\" covers each name on its own (Annex A/108)",
    input: { ...skin, ingredients: ["Water", "Curarine"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/108`,
  },
  {
    id: "in-p2a-glycidyl-methacrylate-synonym",
    description: "Glycidyl methacrylate, the synonym after \";\" in 2,3-Epoxypropyl methacrylate (Annex A/1596)",
    input: { ...skin, productCategory: "NAIL_PRODUCT", ingredients: ["Butyl Acetate", "Glycidyl Methacrylate"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/1596`,
  },
  {
    id: "in-p2a-amphetamine-example",
    description: "Amphetamine, the example named in the sympathicomimetic amines class (Annex A/21)",
    input: { ...skin, ingredients: ["Water", "Amphetamine"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/21`,
  },
  {
    id: "in-p2a-belladonna-plant",
    description: "Atropa belladonna L. and its preparations: an extract of the plant is banned (Annex A/44)",
    input: { ...skin, ingredients: ["Water", "Atropa Belladonna Extract"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/44`,
  },
  {
    id: "in-p2a-croton-oil-part",
    description: "Croton tiglium L. (oil): the seed oil is banned (Annex A/106)",
    input: { ...skin, ingredients: ["Water", "Croton Tiglium Seed Oil"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/106`,
  },
  {
    id: "in-p2a-antimony-compound",
    description: "Antimony and its compounds: antimony trioxide in a lipstick (Annex A/40)",
    input: { ...skin, productCategory: "LIP_PRODUCT", ingredients: ["Ricinus Communis Seed Oil", "Antimony Trioxide"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/40`,
  },
  {
    id: "in-p2a-sodium-perborate-inci",
    description: "The INCI label name Sodium Perborate (CosIng, CAS 11138-47-9) matches Annex A/1403: FAIL in a powder hair dye (decision in-is4707-p2a-q-perborate, 2026-12-20)",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "HAIR_DYE_OXIDATIVE", productType: "RINSE_OFF", ingredients: ["Sodium Perborate"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/1403`,
  },
  {
    id: "in-p2a-perborate-expired-exception",
    description: "Sodium perborate in a powder hair dye: footnote 6 allowed it only until August 2025 (Annex A/1403)",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "HAIR_DYE_OXIDATIVE", productType: "RINSE_OFF", ingredients: ["Perboric acid, sodium salt, monohydrate"] },
    expectedStatus: "FAIL",
    expectedCitation: `${A}/1403`,
  },
  {
    id: "in-p2a-methylcoumarin-fragrance",
    description: "7-Methylcoumarin is banned \"when used as a fragrance ingredient\": WARN with the entry (Annex A/439)",
    input: { ...skin, productCategory: "FRAGRANCE", ingredients: ["Alcohol Denat.", "7-Methylcoumarin"] },
    expectedStatus: "WARN",
    expectedCitation: `${A}/439`,
  },
  {
    id: "in-p2a-disperse-orange-hair-dye",
    description: "Disperse Orange 3 is banned \"when used as a substance in hair dye products\": WARN (Annex A/1254)",
    input: { productName: "India test", market: "IN_CDSCO", productCategory: "HAIR_DYE_NON_OXIDATIVE", productType: "RINSE_OFF", ingredients: ["Water", "Disperse Orange 3"] },
    expectedStatus: "WARN",
    expectedCitation: `${A}/1254`,
  },
  {
    id: "in-p2a-safrole-exception",
    description: "Safrole is banned except at normal content from natural essences up to 100 ppm: WARN (Annex A/357)",
    input: { ...skin, ingredients: ["Water", "Safrole"] },
    expectedStatus: "WARN",
    expectedCitation: `${A}/357`,
  },
  {
    id: "in-p2a-human-origin-footnote",
    description: "Products of human origin may be permitted case by case (footnote 2): WARN (Annex A/410)",
    input: { ...skin, ingredients: ["Water", "Human Placenta Extract"] },
    expectedStatus: "WARN",
    expectedCitation: `${A}/410`,
  },
];
