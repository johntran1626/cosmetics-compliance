import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";

// A label lists one INCI name per ingredient. Entries that print several names in one cell ("Sorbic acid,
// calcium sorbate, sodium sorbate, potassium sorbate"), an INN after "/" ("...propane-1,3-dione/Avobenzone"),
// or a British spelling must still be found by each single name (2026-12-18). Before, these were silent PASSes.
const citationsFor = async (market: string, name: string) =>
  (
    await evaluateCompliance(
      {
        productName: "Label name",
        market,
        productCategory: "SKIN_CARE",
        productType: "LEAVE_ON",
        ingredients: [{ name, concentrationPct: 0.1 }],
      } as never,
      { allowPlannedMarkets: true },
    )
  ).findings.map((f) => f.citation);

describe("single label names find their entry", () => {
  it.each([
    ["EU_1223", "Potassium Sorbate", "EU 1223/2009 Annex V/4"],
    ["EU_1223", "Sorbic Acid", "EU 1223/2009 Annex V/4"],
    ["EU_1223", "Sodium Dehydroacetate", "EU 1223/2009 Annex V/13"],
    ["EU_1223", "Sodium Formate", "EU 1223/2009 Annex V/14"],
    ["EU_1223", "Sodium Propionate", "EU 1223/2009 Annex V/2"],
    ["EU_1223", "TEA-Salicylate", "EU 1223/2009 Annex V/3"],
    ["EU_1223", "Sodium Metabisulfite", "EU 1223/2009 Annex V/9"],
    ["EU_1223", "Benzalkonium Chloride", "EU 1223/2009 Annex V/54"],
    ["EU_1223", "Methylchloroisothiazolinone", "EU 1223/2009 Annex V/39"],
    ["EU_1223", "Avobenzone", "EU 1223/2009 Annex VI/8"],
    ["EU_1223", "Oxybenzone", "EU 1223/2009 Annex VI/4"],
    ["EU_1223", "Octinoxate", "EU 1223/2009 Annex VI/12"],
    ["EU_1223", "Quaternium-15", "EU 1223/2009 Annex II/1385"],
    ["EU_1223", "Phytonadione", "EU 1223/2009 Annex II/1371"],
    ["EU_1223", "Deoxyarbutin", "EU 1223/2009 Annex II/1657"],
    ["EU_1223", "p-Phenylenediamine Sulfate", "EU 1223/2009 Annex III/8a"],
    ["EU_1223", "Sodium Picramate", "EU 1223/2009 Annex III/280"],
    ["ASEAN_ACD", "Hydrogen Peroxide", "ASEAN Cosmetic Directive Annex III/12"],
    ["ASEAN_ACD", "Quaternium-15", "ASEAN Cosmetic Directive Annex II/1386"],
  ])("%s: %s cites %s", async (market, name, citation) => {
    expect(await citationsFor(market, name)).toContain(citation);
  });
});
