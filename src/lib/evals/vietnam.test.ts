import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { runEvals } from "@/lib/evals/run";
import { VIETNAM_CASES } from "@/lib/evals/vietnam.cases";
import { MARKETS } from "@/lib/markets/registry";

const nationalCards = async () => {
  const { loadAllRuleCards } = await import("@/lib/rag/ingest");
  // Cards written for Vietnam alone (member-exception cards list every ASEAN member).
  return loadAllRuleCards().filter((c) => c.markets.length === 1 && c.markets[0] === "VN_DAV");
};

describe("Vietnam (VN_DAV): golden cases", () => {
  it("is ACTIVE as an ASEAN member", () => {
    expect(MARKETS.VN_DAV.status).toBe("ACTIVE");
    expect(MARKETS.VN_DAV.parent).toBe("ASEAN_ACD");
  });

  it("passes every Vietnam case with the exact citation", async () => {
    const summary = await runEvals(VIETNAM_CASES);
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("has no national overlay cards (Circular 06/2011/TT-BYT Art. 13-14: ASEAN annexes apply as updated)", async () => {
    expect((await nationalCards()).map((c) => c.id)).toEqual([]);
  });

  it("gives the same verdict as plain ASEAN for every case", async () => {
    const differences: string[] = [];
    for (const c of VIETNAM_CASES) {
      const vn = await evaluateCompliance(c.input, { allowPlannedMarkets: true });
      const asean = await evaluateCompliance({ ...c.input, market: "ASEAN_ACD" }, { allowPlannedMarkets: true });
      const key = (v: typeof vn) => [v.status, ...v.findings.map((f) => `${f.severity} ${f.citation}`).sort()].join(" | ");
      if (key(vn) !== key(asean)) differences.push(`${c.id}: VN ${key(vn)} vs ASEAN ${key(asean)}`);
    }
    expect(differences).toEqual([]);
  });
});

describe("Vietnam (VN_DAV): lookalikes", () => {
  const check = (name: string) =>
    evaluateCompliance({
      productName: "Lookalike",
      market: "VN_DAV",
      productCategory: "SKIN_CARE",
      productType: "LEAVE_ON",
      ingredients: [{ name, concentrationPct: 1 }],
    } as never);

  it.each(["Water", "Glycerin", "Niacinamide", "Dimethicone", "Squalane", "Tocopherol", "Barium Sulfate"])(
    "%s in a leave-on cream raises no warning or failure",
    async (name) => {
      expect((await check(name)).findings.filter((f) => f.severity !== "INFO")).toEqual([]);
    },
  );
});
