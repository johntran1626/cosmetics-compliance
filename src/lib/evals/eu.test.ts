import { afterEach, describe, expect, it, vi } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { EU_ANNEX_CASES } from "@/lib/evals/eu.cases";
import { runEvals } from "@/lib/evals/run";

const SOURCE = "data/sources/eu/reg-1223-2009-consolidated-2026-05-18.xhtml";
// The previous consolidated version: wording still in force until a rewritten entry's new date.
const PREVIOUS = "data/sources/eu/reg-1223-2009-consolidated-2026-05-01.xhtml";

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

  it("every card quotes the saved consolidated text (18 May 2026; 1 May 2026 for wording in force until a later date)", async () => {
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
    const previous = flat(readFileSync(PREVIOUS, "utf8"));
    const cards = await euCards();
    const byAnnex = (a: string) => cards.filter((c) => c.citation.startsWith(`EU 1223/2009 Annex ${a}/`)).length;
    expect([byAnnex("II"), byAnnex("III"), byAnnex("IV"), byAnnex("V"), byAnnex("VI")]).toEqual([1733, 375, 154, 55, 34]);
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = cards.flatMap((c) =>
      c.sourceQuotes.filter((q) => !(c.supersededOn ? previous : source).includes(norm(q))).map((q) => `${c.id}: ${q}`),
    );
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

// Regulation (EU) 2026/909 entries footnoted "From 1 January 2027 ... shall not be placed on the Union market":
// new entries wait for that date; rewritten ones keep the 1 May 2026 wording until then. Dates pinned.
describe("EU entries in force from a later date", () => {
  afterEach(() => vi.useRealTimers());
  const at = async (day: string, name: string, pct = 1) => {
    vi.useFakeTimers({ toFake: ["Date"] });
    vi.setSystemTime(new Date(`${day}T12:00:00Z`));
    return evaluateCompliance({
      productName: "Dated",
      market: "EU_1223",
      productCategory: "SKIN_CARE",
      productType: "LEAVE_ON",
      ingredients: [{ name, concentrationPct: pct }],
    } as never);
  };

  it("Triphenyl Phosphate (new II/1767) is WARN 'not yet in force' before 2027-01-01 and FAIL from then", async () => {
    const before = await at("2026-12-18", "Triphenyl Phosphate");
    expect(before.status).toBe("WARN");
    expect(before.findings.find((f) => f.citation === "EU 1223/2009 Annex II/1767")?.warnReason).toBe("UPCOMING_RULE");
    expect((await at("2027-01-01", "Triphenyl Phosphate")).status).toBe("FAIL");
  });

  it("Benzyl Salicylate (rewritten III/75): the 2026 wording applies now, the new caps from 2027-01-01", async () => {
    const before = (await at("2026-12-18", "Benzyl Salicylate")).findings.map((f) => f.citation);
    expect(before).toContain("EU 1223/2009 Annex III/75");
    expect(before).toContain("EU 1223/2009 Annex III/75 (from 2027-01-01)");
    const after = (await at("2027-01-01", "Benzyl Salicylate")).findings.map((f) => f.citation);
    expect(after).not.toContain("EU 1223/2009 Annex III/75");
    expect(after).toContain("EU 1223/2009 Annex III/75 (from 2027-01-01)");
  });

  it("DHHB keeps its 10% cap on both sides of the date", async () => {
    expect((await at("2026-12-18", "Diethylamino Hydroxybenzoyl Hexyl Benzoate", 12)).status).toBe("FAIL");
    expect((await at("2027-01-01", "Diethylamino Hydroxybenzoyl Hexyl Benzoate", 12)).status).toBe("FAIL");
  });
});
