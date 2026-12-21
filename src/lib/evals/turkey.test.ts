import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { runEvals } from "@/lib/evals/run";
import { TURKEY_CASES } from "@/lib/evals/turkey.cases";
import { MARKETS } from "@/lib/markets/registry";

const turkeyCards = async () => {
  const { loadAllRuleCards } = await import("@/lib/rag/ingest");
  return loadAllRuleCards().filter((c) => c.markets.includes("TR_TITCK"));
};

describe("Turkey Cosmetic Products Regulation: golden cases", () => {
  it("is ACTIVE (switched on 2026-12-20 with no open questions)", () => {
    expect(MARKETS.TR_TITCK.status).toBe("ACTIVE");
  });

  it("passes every Turkey case with the exact citation", async () => {
    const summary = await runEvals(TURKEY_CASES);
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });
});

describe("Turkey Cosmetic Products Regulation: cards", () => {
  it("has the expected number of cards per annex (RG 8/5/2023 as amended 5/3/2024)", async () => {
    const cards = await turkeyCards();
    const count = (annex: string) => cards.filter((c) => c.citation.startsWith(`Turkey Cosmetics Regulation Annex ${annex}/`)).length;
    expect([count("II"), count("III"), count("IV"), count("V"), count("VI")]).toEqual([1686, 360, 154, 54, 34]);
  });

  it("every card cites its annex entry at the end of its text, with source and dates", async () => {
    // Annex/list cards only: the disease-claim card cites the regulation's articles (disease-claims.test.ts).
    const bad = (await turkeyCards()).filter(
      (c) =>
        c.kind === "INGREDIENT" &&
        (!c.text.endsWith(`${c.citation}.`) ||
        c.effectiveDate !== "2024-03-05" ||
        c.lastVerified !== "2026-12-18" ||
        !c.sourceUrl?.startsWith("https://www.mevzuat.gov.tr/") ||
        c.sourceQuotes.length === 0),
    );
    expect(bad.map((c) => c.id)).toEqual([]);
  });

  const check = (name: string, extra: Record<string, unknown> = {}) =>
    evaluateCompliance(
      {
        productName: "Lookalike",
        market: "TR_TITCK",
        productCategory: "SKIN_CARE",
        productType: "LEAVE_ON",
        ingredients: [{ name, concentrationPct: 1 }],
        ...extra,
      } as never,
      { allowPlannedMarkets: true },
    );

  it.each(["Water", "Aqua", "Glycerin", "Niacinamide", "Dimethicone", "Squalane", "Tocopherol", "Butylene Glycol"])(
    "%s in a leave-on cream raises no warning or failure",
    async (name) => {
      expect((await check(name)).findings.filter((f) => f.severity !== "INFO")).toEqual([]);
    },
  );

  // EU restrictions added after Turkey's 2024 update (EU 2024/996, Annex III/376-378): not in Turkey's text.
  it.each(["Retinol", "Alpha-Arbutin", "Kojic Acid"])("%s has no Turkish rule (EU-only restriction)", async (name) => {
    expect((await check(name)).findings).toEqual([]);
  });

  it("matches Turkish and English names of the same entry to the same card", async () => {
    const citations = async (name: string) => (await check(name)).findings.map((f) => f.citation);
    expect(await citations("Kloroform")).toEqual(["Turkey Cosmetics Regulation Annex II/366"]);
    expect(await citations("Chloroform")).toEqual(["Turkey Cosmetics Regulation Annex II/366"]);
    expect(await citations("Diklorometan")).toEqual(["Turkey Cosmetics Regulation Annex II/1389"]);
  });

  it("silver zinc zeolite is a plain ban in Turkey (the EU added its exception later)", async () => {
    const v = await check("Silver Zinc Zeolite");
    expect(v.status).toBe("FAIL");
    expect(v.findings.map((f) => f.citation)).toContain("Turkey Cosmetics Regulation Annex II/1597");
  });

  it("an unlisted colour index number is allowed in hair dyes (Article 17(2))", async () => {
    const v = await check("CI 12100", { productCategory: "HAIR_DYE_OXIDATIVE", productType: "RINSE_OFF" });
    expect(v.findings.filter((f) => f.severity !== "INFO")).toEqual([]);
  });
});
