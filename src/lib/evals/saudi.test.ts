import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { runEvals } from "@/lib/evals/run";
import { SAUDI_CASES } from "@/lib/evals/saudi.cases";
import { MARKETS } from "@/lib/markets/registry";

const saudiCards = async () => {
  const { loadAllRuleCards } = await import("@/lib/rag/ingest");
  return loadAllRuleCards().filter((c) => c.markets.includes("SA_SFDA"));
};

describe("Saudi Arabia SFDA ingredient lists: golden cases", () => {
  it("is ACTIVE (switched on 2026-12-20 with no open questions)", () => {
    expect(MARKETS.SA_SFDA.status).toBe("ACTIVE");
  });

  it("passes every Saudi case with the exact citation", async () => {
    const summary = await runEvals(SAUDI_CASES);
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });
});

describe("Saudi Arabia SFDA ingredient lists: cards", () => {
  it("has the expected number of cards per list (SFDA lists as published 18 Dec 2026)", async () => {
    const cards = await saudiCards();
    const count = (list: string) => cards.filter((c) => c.citation.startsWith(`Saudi Arabia SFDA ${list}/`)).length;
    expect([
      count("Prohibited Ingredients List"),
      count("Restricted Substances List"),
      count("Allowed Colorants List"),
      count("Allowed Preservatives List"),
      count("Allowed UV Filters List"),
    ]).toEqual([1720, 364, 154, 53, 34]);
  });

  it("every card cites its list entry at the end of its text, with source and dates", async () => {
    // Annex/list cards only: the disease-claim card cites the regulation's articles (disease-claims.test.ts).
    const bad = (await saudiCards()).filter(
      (c) =>
        c.kind === "INGREDIENT" &&
        (!c.text.endsWith(`${c.citation}.`) ||
        c.effectiveDate !== "2026-12-18" ||
        c.lastVerified !== "2026-12-18" ||
        !c.sourceUrl?.startsWith("https://oldsfda.sfda.gov.sa/file/") ||
        c.sourceQuotes.length === 0),
    );
    expect(bad.map((c) => c.id)).toEqual([]);
  });

  const check = (name: string, extra: Record<string, unknown> = {}) =>
    evaluateCompliance(
      {
        productName: "Lookalike",
        market: "SA_SFDA",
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

  // EU bans added after SFDA's last update (EU Annex II 1753-1767, 2026) and the EU's II/1752 (SFDA uses
  // number 1752 for its own entry on Haram animal substances).
  it.each(["Triphenyl Phosphate", "Acetone Oxime", "Pyraclostrobin"])("%s has no Saudi rule (EU-only ban)", async (name) => {
    expect((await check(name)).findings).toEqual([]);
  });

  it("a colour index number not on SFDA's allowed list WARNs (decided 2026-12-20), never FAILs", async () => {
    const v = await check("CI 12100", { productCategory: "LIP_PRODUCT" });
    expect(v.status).toBe("WARN");
    expect(v.findings).toMatchObject([{ warnReason: "UNLISTED", citation: "Saudi Arabia SFDA Allowed Colorants List (not listed)" }]);
  });

  it("4-methylbenzylidene camphor shows both SFDA entries: the 2025 ban and the old UV-filter entry", async () => {
    const v = await check("4-Methylbenzylidene Camphor", { productCategory: "SUNSCREEN" });
    expect(v.status).toBe("FAIL");
    expect(v.findings.map((f) => f.citation).sort()).toEqual([
      "Saudi Arabia SFDA Allowed UV Filters List/18",
      "Saudi Arabia SFDA Prohibited Ingredients List/1730",
    ]);
  });

  it("the Haram-animal ban (1752) is a card but matches no ingredient name", async () => {
    const cards = await saudiCards();
    expect(cards.find((c) => c.id === "sa-prohibited-1752")?.ruleStatus).toBe("BANNED");
    expect((await check("Collagen")).findings).toEqual([]);
  });
});
