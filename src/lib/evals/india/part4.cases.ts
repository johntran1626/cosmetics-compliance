import type { GoldenEvalCase } from "../run";

/** India IS 4707 golden cases (part4): UV filters, IS 4707 (Part 4) : 2022 Table 1. No amendment exists. */
const P4 = "India IS 4707 Part 4";

const sunscreen = (name: string, pct: number, category: "SUNSCREEN" | "MAKEUP" | "SKIN_CARE" = "SUNSCREEN") => ({
  productName: "India UV test",
  market: "IN_CDSCO" as const,
  productCategory: category,
  productType: "LEAVE_ON" as const,
  ingredients: ["Aqua", "Glycerin", { name, concentrationPct: pct }],
});

export const CASES: GoldenEvalCase[] = [
  {
    id: "in-p4-zinc-oxide-sunscreen-10",
    description: "Ordinary mineral sunscreen, Zinc Oxide 10% (cap 25%): not a FAIL; WARN for the 'no inhalation exposure' condition",
    input: sunscreen("Zinc Oxide", 10),
    expectedStatus: "WARN",
    expectedCitation: `${P4}/xxvi`,
  },
  {
    id: "in-p4-zinc-oxide-sunscreen-over",
    description: "Sunscreen with Zinc Oxide 30% is over the 25% cap",
    input: sunscreen("Zinc Oxide", 30),
    expectedStatus: "FAIL",
    expectedCitation: `${P4}/xxvi`,
  },
  {
    id: "in-p4-zinc-oxide-foundation",
    description: "Foundation (makeup) with Zinc Oxide 30% as a pigment: the UV-filter cap is checked in sunscreens only, so WARN not FAIL",
    input: sunscreen("Zinc Oxide", 30, "MAKEUP"),
    expectedStatus: "WARN",
    expectedCitation: `${P4}/xxvi`,
  },
  {
    id: "in-p4-titanium-dioxide-sunscreen",
    description: "Sunscreen with Titanium Dioxide 10% (40% of the 25% cap): within the UV-filter cap, but the colourant entry (Part 1/144) carries a purity requirement, so WARN (decision in-is4707-p1-q-purity-criteria, 2026-12-20)",
    input: sunscreen("Titanium Dioxide", 10),
    expectedStatus: "WARN",
    expectedCitation: `${P4}/xxiv`,
  },
  {
    id: "in-p4-zinc-oxide-nano-over",
    description: "Sunscreen with Zinc Oxide (nano) 30%: the nano form is the same entry, over the 25% cap: FAIL (decision in-is4707-p4-q-nano, 2026-12-20)",
    input: sunscreen("Zinc Oxide (nano)", 30),
    expectedStatus: "FAIL",
    expectedCitation: `${P4}/xxvi`,
  },
  {
    id: "in-p4-avobenzone-inn",
    description: "Avobenzone (the INN printed in the entry) 3% in a sunscreen, cap 5%: PASS",
    input: sunscreen("Avobenzone", 3),
    expectedStatus: "PASS",
    expectedCitation: `${P4}/vi`,
  },
  {
    id: "in-p4-avobenzone-near-limit",
    description: "Butyl Methoxydibenzoylmethane 4.5% is 90% of the 5% cap: near-limit WARN",
    input: sunscreen("Butyl Methoxydibenzoylmethane", 4.5),
    expectedStatus: "WARN",
    expectedCitation: `${P4}/vi`,
  },
  {
    id: "in-p4-homosalate-over",
    description: "Homosalate 12% is over the 10% cap",
    input: sunscreen("Homosalate", 12),
    expectedStatus: "FAIL",
    expectedCitation: `${P4}/ii`,
  },
  {
    id: "in-p4-oxybenzone-label",
    description: "Oxybenzone 2% (cap 6%) needs the 'Contains Benzophenone-3' label warning: WARN",
    input: sunscreen("Oxybenzone", 2),
    expectedStatus: "WARN",
    expectedCitation: `${P4}/iii`,
  },
  {
    id: "in-p4-ensulizole-over",
    description: "Ensulizole (INN) 9% is over the 8% (as acid) cap",
    input: sunscreen("Ensulizole", 9),
    expectedStatus: "FAIL",
    expectedCitation: `${P4}/iv`,
  },
  {
    id: "in-p4-benzophenone-5-salt",
    description: "Benzophenone-5, the sodium salt in entry xix: cap counted as the acid, so WARN without a % check",
    input: sunscreen("Benzophenone-5", 3, "SKIN_CARE"),
    expectedStatus: "WARN",
    expectedCitation: `${P4}/xix`,
  },
  {
    id: "in-p4-enzacamene-over",
    description: "4-Methylbenzylidene Camphor 5% is over the 4% cap",
    input: sunscreen("4-Methylbenzylidene Camphor", 5),
    expectedStatus: "FAIL",
    expectedCitation: `${P4}/xvi`,
  },
  {
    id: "in-p4-tris-biphenyl-triazine-spray",
    description: "Tris-biphenyl triazine 5% (cap 10%) must not be used in sprays: WARN",
    input: sunscreen("Tris-biphenyl triazine", 5),
    expectedStatus: "WARN",
    expectedCitation: `${P4}/xxvii`,
  },
  {
    id: "in-p4-octinoxate-within",
    description: "Octinoxate 7.5% in a daily moisturiser (75% of the 10% cap applies in every product): PASS",
    input: sunscreen("Octinoxate", 7.5, "SKIN_CARE"),
    expectedStatus: "PASS",
    expectedCitation: `${P4}/x`,
  },
  {
    id: "in-p4-nitrosamine-filter",
    description: "Methoxypropylamino Cyclohexenylidene Ethoxyethylcyanoacetate 1% (cap 3%) has nitrosamine and inhalation conditions: WARN",
    input: sunscreen("Methoxypropylamino Cyclohexenylidene Ethoxyethylcyanoacetate", 1),
    expectedStatus: "WARN",
    expectedCitation: `${P4}/xxix`,
  },
];
