import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { runEvals } from "@/lib/evals/run";
import { PHILIPPINES_CASES } from "@/lib/evals/philippines.cases";
import { MARKETS } from "@/lib/markets/registry";

const overlayCards = async () => {
  const { loadAllRuleCards } = await import("@/lib/rag/ingest");
  return loadAllRuleCards().filter((c) => c.markets.includes("PH_FDA"));
};

describe("Philippines (PH_FDA): golden cases", () => {
  it("is ACTIVE as an ASEAN member", () => {
    expect(MARKETS.PH_FDA.status).toBe("ACTIVE");
    expect(MARKETS.PH_FDA.parent).toBe("ASEAN_ACD");
  });

  it("passes every Philippines case with the exact citation", async () => {
    const summary = await runEvals(PHILIPPINES_CASES);
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("has no national overlay cards (FDA Circular 2026-0001: ACD standards apply as adopted)", async () => {
    expect((await overlayCards()).map((c) => c.id)).toEqual([]);
  });

  it("gives the same verdict as plain ASEAN for every case", async () => {
    const differences: string[] = [];
    for (const c of PHILIPPINES_CASES) {
      const ph = await evaluateCompliance(c.input, { allowPlannedMarkets: true });
      const asean = await evaluateCompliance({ ...c.input, market: "ASEAN_ACD" }, { allowPlannedMarkets: true });
      const key = (v: typeof ph) => [v.status, ...v.findings.map((f) => `${f.severity} ${f.citation}`).sort()].join(" | ");
      if (key(ph) !== key(asean)) differences.push(`${c.id}: PH ${key(ph)} vs ASEAN ${key(asean)}`);
    }
    expect(differences).toEqual([]);
  });
});

describe("Philippines (PH_FDA): lookalikes", () => {
  const check = (name: string) =>
    evaluateCompliance({
      productName: "Lookalike",
      market: "PH_FDA",
      productCategory: "SKIN_CARE",
      productType: "LEAVE_ON",
      ingredients: [{ name, concentrationPct: 1 }],
    } as never);

  it.each(["Water", "Glycerin", "Niacinamide", "Dimethicone", "Squalane", "Tocopherol"])(
    "%s in a leave-on cream raises no warning or failure",
    async (name) => {
      expect((await check(name)).findings.filter((f) => f.severity !== "INFO")).toEqual([]);
    },
  );
});
