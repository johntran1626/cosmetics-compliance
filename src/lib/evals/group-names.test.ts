import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { groupBaseName } from "@/lib/rag/ingest";

// Group entries such as "Mercury and its compounds" (ASEAN/EU/Turkey Annex II) must also match the
// substance named first, so a formula listing plain "Mercury" is not a silent PASS.
const check = (market: string, name: string) =>
  evaluateCompliance(
    {
      productName: "Group name",
      market,
      productCategory: "SKIN_CARE",
      productType: "LEAVE_ON",
      ingredients: [{ name, concentrationPct: 0.5 }],
    } as never,
    { allowPlannedMarkets: true },
  );

describe("group entries match the substance they name", () => {
  it.each([
    ["ASEAN_ACD", "Mercury"],
    ["ASEAN_ACD", "Arsenic"],
    ["ASEAN_ACD", "Cadmium"],
    ["PH_FDA", "Mercury"],
    ["EU_1223", "Antimony"],
  ])("%s: %s is FAIL", async (market, name) => {
    expect((await check(market, name)).status).toBe("FAIL");
  });

  // EU/Turkey Annex II/221 reads "... except those special cases included in Annex V": the approved
  // reading of a ban with an exception is WARN "banned unless an exception applies".
  it.each([
    ["EU_1223", "EU 1223/2009 Annex II/221"],
    ["TR_TITCK", "Turkey Cosmetics Regulation Annex II/221"],
  ])("%s: Mercury is WARN citing %s", async (market, citation) => {
    const r = await check(market, "Mercury");
    expect(r.status).toBe("WARN");
    expect(r.findings.map((f) => f.citation)).toContain(citation);
  });

  it("derives the base name only from a clean group phrase", () => {
    expect(groupBaseName("Mercury and its compounds")).toBe("Mercury");
    expect(groupBaseName("Arsenic (ISO) and its compounds")).toBe("Arsenic");
    expect(groupBaseName("Salicylic acid and its salts")).toBe("Salicylic acid");
    expect(groupBaseName("Dinoseb, its salts and esters")).toBe("Dinoseb");
    expect(groupBaseName("Sulphonamides (sulphanilamide and its derivatives")).toBeUndefined();
    expect(groupBaseName("Glycerin")).toBeUndefined();
  });
});

// ASEAN II/A1144 prints "N,N-diethyl-m-toluamide/Diethyltoluamide (DEET)": each name on its own, and the
// CosIng INCI name, must match (curated aliases, data/rules/asean/curated-aliases.json).
describe("DEET names", () => {
  it.each(["Diethyl Toluamide", "Diethyltoluamide", "N,N-diethyl-m-toluamide", "DEET"])(
    "ASEAN: %s is FAIL",
    async (name) => {
      expect((await check("ASEAN_ACD", name)).status).toBe("FAIL");
    },
  );
});
