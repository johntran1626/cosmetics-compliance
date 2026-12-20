import type { GoldenEvalCase } from "./run";

/**
 * Turkey: Kozmetik Ürünler Yönetmeliği (RG 8/5/2023, No. 32184 Mükerrer) Annexes II-VI, as amended
 * by RG 5/3/2024 No. 32480 (consolidated annex file 7.5.40405-Ek.docx on mevzuat.gov.tr).
 * Written before the cards (2026-12-18); every expectation comes from the Turkish annex text.
 * Turkey went ACTIVE on 2026-12-20.
 */
const II = "Turkey Cosmetics Regulation Annex II";
const III = "Turkey Cosmetics Regulation Annex III";
const IV = "Turkey Cosmetics Regulation Annex IV";
const V = "Turkey Cosmetics Regulation Annex V";
const VI = "Turkey Cosmetics Regulation Annex VI";

const tr = (
  id: string,
  description: string,
  ingredients: GoldenEvalCase["input"]["ingredients"],
  expectedStatus: GoldenEvalCase["expectedStatus"],
  expectedCitation: string,
  extra: Partial<GoldenEvalCase["input"]> = {},
): GoldenEvalCase => ({
  id,
  description,
  input: { productName: "Turkey test", market: "TR_TITCK", ingredients, ...extra } as GoldenEvalCase["input"],
  expectedStatus,
  expectedCitation,
});

const SKIN = { productCategory: "SKIN_CARE", productType: "LEAVE_ON" } as const;
const EYE = { productCategory: "EYE_PRODUCT", productType: "LEAVE_ON" } as const;
const SUN = { productCategory: "SUNSCREEN", productType: "LEAVE_ON" } as const;
const NAILS = { productCategory: "ARTIFICIAL_NAIL_SYSTEM", productType: "LEAVE_ON" } as const;
const LIP = { productCategory: "LIP_PRODUCT", productType: "LEAVE_ON" } as const;

export const TURKEY_CASES: GoldenEvalCase[] = [
  // Annex II (prohibited)
  tr("tr-chloroform", "Chloroform is Annex II/366 (printed 'Kloroform'; English name by CAS bridge to the EU)", ["Aqua", "Chloroform"], "FAIL", `${II}/366`, SKIN),
  tr("tr-methylene-chloride", "The synonym methylene chloride matches Annex II/1389 ('Diklorometan; metilen klorür')", ["Methylene Chloride"], "FAIL", `${II}/1389`, SKIN),
  tr("tr-hydroquinone-skin", "Hydroquinone is banned except under Annex III/14 (artificial nails only): FAIL in a skin cream", ["Aqua", "Hydroquinone"], "FAIL", `${II}/1339`, SKIN),
  tr("tr-hidrokinon-turkish-name", "The Turkish name 'Hidrokinon' matches Annex III/14, allowed in artificial nail systems only: FAIL in a skin cream", ["Hidrokinon"], "FAIL", `${III}/14`, SKIN),
  tr("tr-costus-fragrance", "Costus root oil is banned only 'koku bileşeni olarak' (as a fragrance ingredient): WARN", ["Costus Root Oil"], "WARN", `${II}/1133`, SKIN),
  // Annex III (restricted)
  tr("tr-salicylic-acid-no-pct", "Salicylic acid with no % and no product type: WARN", ["Aqua", "Salicylic Acid"], "WARN", `${III}/98`),
  tr("tr-boric-acid", "Boric acid is restricted in Turkey (Annex III/1a; the EU has moved it to Annex II): WARN with conditions", ["Boric Acid"], "WARN", `${III}/1a`, SKIN),
  tr("tr-tpo-nails", "Trimethylbenzoyl diphenylphosphine oxide is still restricted to artificial nail systems in Turkey (III/311; banned in the EU since 2025): WARN", ["Trimethylbenzoyl Diphenylphosphine Oxide"], "WARN", `${III}/311`, NAILS),
  // Annex IV (colorants)
  tr("tr-ultramarines-mascara", "CI 77007 (ultramarines) has no condition in any column: PASS in mascara", ["CI 77007"], "PASS", `${IV}/120`, EYE),
  tr("tr-iron-oxide-purity", "CI 77491 carries a purity condition ('E 172(*)', column i): WARN, as in the EU", ["CI 77491"], "WARN", `${IV}/135`, EYE),
  tr("tr-ci-10316-eye", "CI 10316 'Göz ürünlerinde kullanılmamalıdır' (not in eye products): FAIL in mascara", ["CI 10316"], "FAIL", `${IV}/3`, EYE),
  tr("tr-ci-10006-leave-on", "CI 10006 is for 'Durulanan ürünler' (rinse-off products) only: FAIL in a leave-on cream", ["CI 10006"], "FAIL", `${IV}/1`, SKIN),
  tr("tr-ci-42045-lipstick", "CI 42045 prints only 'uygulanan ürünlerde kullanılmamalıdır'; read as 'not on mucous membranes' (decision tr-q-iv-59-mucous-wording, 2026-12-20): FAIL in a lipstick", ["CI 42045"], "FAIL", `${IV}/59`, LIP),
  tr("tr-ci-42045-skin", "CI 42045 outside lip, eye and oral products keeps its condition: WARN in a skin cream", ["CI 42045"], "WARN", `${IV}/59`, SKIN),
  tr("tr-ci-unlisted", "A colour index number not in Annex IV is not allowed (Article 17(1)(c)): FAIL", ["CI 12100"], "FAIL", `${IV} (not listed)`, SKIN),
  // Annex V (preservatives)
  tr("tr-phenoxyethanol-within", "Phenoxyethanol 0.5% is half of the 1% cap: PASS", [{ name: "Phenoxyethanol", concentrationPct: 0.5 }], "PASS", `${V}/29`, SKIN),
  tr("tr-phenoxyethanol-near", "Phenoxyethanol 0.9% is at least 80% of the 1% cap: WARN (near limit)", [{ name: "Phenoxyethanol", concentrationPct: 0.9 }], "WARN", `${V}/29`, SKIN),
  tr("tr-phenoxyethanol-over", "Phenoxyethanol 1.2% exceeds the 1% cap: FAIL", [{ name: "Phenoxyethanol", concentrationPct: 1.2 }], "FAIL", `${V}/29`, SKIN),
  // Annex VI (UV filters)
  tr("tr-4mbc-within", "4-Methylbenzylidene camphor is still an allowed UV filter in Turkey (VI/18, 4%; banned in the EU since 2025): 3% PASS", [{ name: "4-Methylbenzylidene Camphor", concentrationPct: 3 }], "PASS", `${VI}/18`, SUN),
  tr("tr-4mbc-over", "4-Methylbenzylidene camphor 5% exceeds the 4% cap: FAIL", [{ name: "4-Methylbenzylidene Camphor", concentrationPct: 5 }], "FAIL", `${VI}/18`, SUN),
  tr("tr-zinc-oxide-sunscreen-over", "Zinc oxide 30% in a sunscreen exceeds the 25% UV-filter cap: FAIL", [{ name: "Zinc Oxide", concentrationPct: 30 }], "FAIL", `${VI}/30`, SUN),
];
