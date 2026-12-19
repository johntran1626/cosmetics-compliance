import type { GoldenEvalCase } from "./run";

/**
 * Thailand (TH_FDA): national overlay on the ASEAN Cosmetic Directive. Thailand transposes the ACD
 * annexes into Ministry of Public Health notifications under the Cosmetic Act B.E. 2558; the
 * differences that change a verdict are in data/rules/thailand/review.md. Written before the cards
 * (2026-12-18); every expectation comes from the Thai notification text (or, where Thailand follows
 * ASEAN, from the ASEAN annex entry).
 *
 * The two sunscreen cases (4-MBC, homosalate) follow the Thai list as built; that choice is on the
 * decisions page (th-q-sunscreens-asean-ahead). runEvals runs without the review overlay.
 */
const TH_RESTRICTED = "Thailand MoPH Notification on Restricted Substances B.E. 2561 Annex";
const TH_SUNSCREEN = "Thailand MoPH Notification on Sunscreen Agents B.E. 2562 Annex";
const TH_MICROBEADS = "Thailand MoPH Notification on Prohibited Cosmetic Characteristics (No. 2) B.E. 2562 Clause/1";
const II = "ASEAN Cosmetic Directive Annex II";
const III = "ASEAN Cosmetic Directive Annex III";
const VI = "ASEAN Cosmetic Directive Annex VI";

const th = (
  id: string,
  description: string,
  ingredients: GoldenEvalCase["input"]["ingredients"],
  expectedStatus: GoldenEvalCase["expectedStatus"],
  expectedCitation: string,
  extra: Partial<GoldenEvalCase["input"]> = {},
): GoldenEvalCase => ({
  id,
  description,
  input: { productName: "Thailand test", market: "TH_FDA", ingredients, ...extra } as GoldenEvalCase["input"],
  expectedStatus,
  expectedCitation,
});

const SKIN = { productCategory: "SKIN_CARE", productType: "LEAVE_ON" } as const;
const SCRUB = { productCategory: "SKIN_CARE", productType: "RINSE_OFF" } as const;
const ORAL = { productCategory: "ORAL_HYGIENE", productType: "RINSE_OFF" } as const;
const HAIR_DYE = { productCategory: "HAIR_DYE_OXIDATIVE", productType: "RINSE_OFF" } as const;
const SUN = { productCategory: "SUNSCREEN", productType: "LEAVE_ON" } as const;

export const THAILAND_CASES: GoldenEvalCase[] = [
  // Thailand differs from plain ASEAN
  th("th-microbeads-scrub", "Plastic microbeads are banned in Thai rinse-off products (characteristics notification No. 2, 2019): WARN with the condition; ASEAN has no such rule", ["Aqua", "Microbeads"], "WARN", TH_MICROBEADS, SCRUB),
  th("th-glycolic-35-skin", "Glycolic acid 35% in a skin product exceeds Thailand's 30% physician-only cap (No. 154); ASEAN has no upper cap for medical-practitioner use", [{ name: "Glycolic Acid", concentrationPct: 35 }], "FAIL", `${TH_RESTRICTED}/154`, SKIN),
  th("th-glycolic-8-skin", "Glycolic acid 8% is within the caps but has conditions (10% home use, pH): WARN", [{ name: "Glycolic Acid", concentrationPct: 8 }], "WARN", `${TH_RESTRICTED}/154`, SKIN),
  th("th-lactic-no-pct", "Lactic acid with no % in a skin product: WARN to check the % (No. 154)", ["Lactic Acid"], "WARN", `${TH_RESTRICTED}/154`, SKIN),
  th("th-h2o2-whitening-10", "Hydrogen peroxide 10% in an oral product exceeds Thailand's 6% tooth-whitening cap (No. 10); ASEAN allows up to 35% for dentists", [{ name: "Hydrogen Peroxide", concentrationPct: 10 }], "FAIL", `${TH_RESTRICTED}/10`, ORAL),
  th("th-carbamide-peroxide-whitening-5", "Carbamide peroxide at 5% H2O2 in an oral product is close to the 6% cap: WARN", [{ name: "Carbamide Peroxide", concentrationPct: 5 }], "WARN", `${TH_RESTRICTED}/10`, ORAL),
  th("th-h2o2-hair-15", "Hydrogen peroxide 15% in an oxidative hair dye exceeds the 12% hair-product cap (No. 10)", [{ name: "Hydrogen Peroxide", concentrationPct: 15 }], "FAIL", `${TH_RESTRICTED}/10`, HAIR_DYE),
  th("th-4mbc-3pct", "4-Methylbenzylidene camphor 3% is within the Thai 4% sunscreen limit (No. 16), with a note that ASEAN has banned it: WARN (ASEAN alone would FAIL)", [{ name: "4-Methylbenzylidene Camphor", concentrationPct: 3 }], "WARN", `${TH_SUNSCREEN}/16`, SUN),
  th("th-4mbc-5pct", "4-Methylbenzylidene camphor 5% exceeds the Thai 4% limit (No. 16)", [{ name: "4-Methylbenzylidene Camphor", concentrationPct: 5 }], "FAIL", `${TH_SUNSCREEN}/16`, SUN),
  th("th-homosalate-9pct", "Homosalate 9% is within the Thai 10% limit (No. 2) but above ASEAN's 7.34%: WARN (near the Thai limit)", [{ name: "Homosalate", concentrationPct: 9 }], "WARN", `${TH_SUNSCREEN}/2`, SUN),
  th("th-homosalate-12pct", "Homosalate 12% exceeds the Thai 10% limit (No. 2)", [{ name: "Homosalate", concentrationPct: 12 }], "FAIL", `${TH_SUNSCREEN}/2`, SUN),
  // Thailand follows plain ASEAN
  th("th-miconazole-banned", "Miconazole nitrate: ASEAN Annex II/1724 applies (not yet in Thailand's national list; the ASEAN ban is kept)", ["Miconazole Nitrate"], "FAIL", `${II}/1724`, SKIN),
  th("th-deet-banned", "DEET is banned (ASEAN Annex II/A1144; also Thai prohibited list No. 1612)", ["DEET"], "FAIL", `${II}/A1144`, SKIN),
  th("th-hydroquinone-skin", "Hydroquinone in a skin cream fails: Annex III/14 allows it only in artificial nail systems (Thai list No. 12 the same)", ["Hydroquinone"], "FAIL", `${III}/14`, SKIN),
  th("th-phenoxyethanol-within", "Phenoxyethanol 0.5% is within the 1% cap (ASEAN VI/29; Thai preservative list No. 27 the same)", [{ name: "Phenoxyethanol", concentrationPct: 0.5 }], "PASS", `${VI}/29`, SKIN),
  th("th-phenoxyethanol-over", "Phenoxyethanol 1.2% exceeds the 1% cap (ASEAN VI/29)", [{ name: "Phenoxyethanol", concentrationPct: 1.2 }], "FAIL", `${VI}/29`, SKIN),
];
