import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { EU_ANNEX_CASES } from "@/lib/evals/eu.cases";
import { runEvals } from "@/lib/evals/run";

const SOURCE = "data/sources/eu/reg-1223-2009-consolidated-2026-05-18.xhtml";

describe("EU Annexes II–VI: golden cases", () => {
  it("passes every EU annex case with the exact citation", async () => {
    const summary = await runEvals(EU_ANNEX_CASES);
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });
});

describe("EU Annexes II–VI: provenance and lookalikes", () => {
  const euCards = async () => {
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    return loadAllRuleCards().filter((c) => c.markets.includes("EU_1223") && c.citation.startsWith("EU 1223/2009 Annex"));
  };

  it("every card quotes the saved consolidated text (18 May 2026)", async () => {
    const { readFileSync } = await import("node:fs");
    // Tags are stripped from the source only: a quote may itself contain "<" and ">".
    const norm = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
    const flat = (t: string) =>
      t
        .replace(/<[^>]+>/g, " ")
        .replace(/&amp;/g, "&")
        .replace(/&lt;/g, "<")
        .replace(/&gt;/g, ">")
        .replace(/&quot;/g, '"')
        .replace(/&#39;|&apos;/g, "'")
        .replace(/&nbsp;/g, " ")
        .replace(/&#x([0-9a-f]+);/gi, (_, h: string) => String.fromCodePoint(parseInt(h, 16)))
        .replace(/&#(\d+);/g, (_, d: string) => String.fromCodePoint(Number(d)))
        .replace(/[▼►◄]\s*(?:[MCAB]\d*\b)?/g, " ")
        .normalize("NFKC")
        .replace(/\s+/g, "");
    const source = flat(readFileSync(SOURCE, "utf8"));
    const cards = await euCards();
    const byAnnex = (a: string) => cards.filter((c) => c.citation.startsWith(`EU 1223/2009 Annex ${a}/`)).length;
    expect([byAnnex("II"), byAnnex("III"), byAnnex("IV"), byAnnex("V"), byAnnex("VI")]).toEqual([1732, 372, 154, 55, 33]);
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = cards.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(norm(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });

  const check = (name: string, extra: Record<string, unknown> = {}) =>
    evaluateCompliance({
      productName: "Lookalike",
      market: "EU_1223",
      productCategory: "SKIN_CARE",
      productType: "LEAVE_ON",
      ingredients: [{ name, concentrationPct: 1 }],
      ...extra,
    } as never);

  it.each(["Water", "Glycerin", "Niacinamide", "Dimethicone", "Squalane", "Tocopherol", "Panthenol", "Mica", "Sodium Hyaluronate"])(
    "%s in a leave-on cream raises no warning or failure",
    async (name) => {
      expect((await check(name)).findings.filter((f) => f.severity !== "INFO")).toEqual([]);
    },
  );

  it("an unlisted colour index number is not failed in a hair dye (Article 14(1)(c) exemption)", async () => {
    const v = await check("CI 12055", { productCategory: "HAIR_DYE_NON_OXIDATIVE", productType: "RINSE_OFF" });
    expect(v.findings.map((f) => f.citation)).not.toContain("EU 1223/2009 Annex IV (not listed)");
  });

  it("zinc oxide's 25% UV-filter cap binds in sunscreens only (also colorant CI 77947)", async () => {
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const zno = loadAllRuleCards().find((c) => c.id === "eu-vi-30");
    expect(zno?.limits).toEqual([{ maxPct: 25, whenCategory: "SUNSCREEN" }]);
  });

  it("Piroctone Olamine matches its preservative entry (V/35) by INCI name", async () => {
    const v = await check("Piroctone Olamine", { productType: "RINSE_OFF", productCategory: "HAIR_CARE" });
    expect(v.findings.map((f) => f.citation)).toContain("EU 1223/2009 Annex V/35");
  });
});
