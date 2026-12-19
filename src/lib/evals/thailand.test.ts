import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { runEvals } from "@/lib/evals/run";
import { THAILAND_CASES } from "@/lib/evals/thailand.cases";
import { MARKETS } from "@/lib/markets/registry";

const overlayCards = async () => {
  const { loadAllRuleCards } = await import("@/lib/rag/ingest");
  return loadAllRuleCards().filter((c) => c.markets.includes("TH_FDA"));
};

describe("Thailand (TH_FDA): golden cases", () => {
  it("is ACTIVE as an ASEAN member", () => {
    expect(MARKETS.TH_FDA.status).toBe("ACTIVE");
    expect(MARKETS.TH_FDA.parent).toBe("ASEAN_ACD");
  });

  it("passes every Thailand case with the exact citation", async () => {
    const summary = await runEvals(THAILAND_CASES);
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("has exactly the five national overlay cards", async () => {
    expect((await overlayCards()).map((c) => c.id).sort()).toEqual([
      "th-char-2562-2-microbeads",
      "th-restricted-2561-10",
      "th-restricted-2561-154",
      "th-sunscreen-2562-16",
      "th-sunscreen-2562-2",
    ]);
  });

  it("differs from plain ASEAN where a Thai rule applies, and only there", async () => {
    const differs: string[] = [];
    for (const c of THAILAND_CASES) {
      const thai = await evaluateCompliance(c.input, { allowPlannedMarkets: true });
      const asean = await evaluateCompliance({ ...c.input, market: "ASEAN_ACD" }, { allowPlannedMarkets: true });
      const key = (v: typeof thai) => [v.status, ...v.findings.map((f) => `${f.severity} ${f.citation}`).sort()].join(" | ");
      if (key(thai) !== key(asean)) differs.push(c.id);
    }
    expect(differs.sort()).toEqual(THAILAND_CASES.filter((c) => c.expectedCitation.startsWith("Thailand ")).map((c) => c.id).sort());
  });

  it("every overlay card cites its entry at the end of its text, with source and dates", async () => {
    const bad = (await overlayCards()).filter(
      (c) =>
        !c.text.endsWith(`${c.citation}.`) ||
        c.lastVerified !== "2026-12-18" ||
        !c.effectiveDate ||
        !c.sourceUrl?.startsWith("https://cosmetic.fda.moph.go.th/") ||
        c.sourceQuotes.length === 0,
    );
    expect(bad.map((c) => c.id)).toEqual([]);
  });
});

describe("Thailand (TH_FDA): lookalikes", () => {
  const check = (name: string, extra: Record<string, unknown> = {}) =>
    evaluateCompliance({
      productName: "Lookalike",
      market: "TH_FDA",
      productCategory: "SKIN_CARE",
      productType: "LEAVE_ON",
      ingredients: [{ name, concentrationPct: 1 }],
      ...extra,
    } as never);

  it.each(["Water", "Glycerin", "Niacinamide", "Dimethicone", "Squalane", "Tocopherol"])(
    "%s in a leave-on cream raises no warning or failure",
    async (name) => {
      expect((await check(name)).findings.filter((f) => f.severity !== "INFO")).toEqual([]);
    },
  );

  it.each([
    ["Thioglycolic Acid", "/154"],
    ["Camphor", "/16"],
    ["Benzylidene Camphor Sulfonic Acid", "/16"],
    ["Ethylhexyl Salicylate", "Annex/2"],
    ["Polyethylene", "Clause/1"],
  ])("%s does not match the Thai card ending %s", async (name, suffix) => {
    const thai = (await check(name)).findings.filter((f) => f.citation.startsWith("Thailand ") && f.citation.endsWith(suffix));
    expect(thai).toEqual([]);
  });
});
