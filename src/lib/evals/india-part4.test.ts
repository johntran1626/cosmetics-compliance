import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { loadAllRuleCards } from "@/lib/rag/ingest";
import { runEvals } from "@/lib/evals/run";
import { CASES } from "@/lib/evals/india/part4.cases";

const PDF = "data/sources/india/bis/is4707-part4-2022.pdf";
const CITE = "India IS 4707 Part 4";
const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
const cards = () => loadAllRuleCards().filter((c) => c.markets.includes("IN_CDSCO") && c.id.startsWith("in-is4707-p4-"));

/** pdftotext of the standard with the per-download watermark lines removed. */
async function sourceText(): Promise<string> {
  const { execFileSync } = await import("node:child_process");
  const raw = execFileSync("pdftotext", ["-raw", PDF, "-"]).toString("utf8");
  return flat(
    raw
      .split("\n")
      .filter((l) => !l.includes("BSB Edge"))
      .map((l) => l.replace(/^.*?\(\S+@\S+\)\s*(?:\d{1,3}\.){3}\d{1,3}\.?/, ""))
      .join("\n"),
  );
}

describe("India IS 4707 Part 4 (UV filters): provenance", () => {
  it("29 entries (i-xxix) become 30 cards: xix is split into Benzophenone-4 and its salt", () => {
    const all = cards();
    expect(all).toHaveLength(30);
    expect(new Set(all.map((c) => c.citation)).size).toBe(29);
    expect(all.every((c) => c.citation.startsWith(`${CITE}/`) && c.ruleStatus === "RESTRICTED")).toBe(true);
    expect(all.every((c) => c.effectiveDate === "2022-12-01" && c.lastVerified === "2026-12-18")).toBe(true);
  });

  it("every card has source quotes and no watermark text", () => {
    const all = cards();
    expect(all.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const leaky = all.filter((c) => /BSB Edge|@|\b(?:\d{1,3}\.){3}\d{1,3}\b/.test(JSON.stringify(c)));
    expect(leaky.map((c) => c.id)).toEqual([]);
  });

  it.skipIf(!existsSync(PDF))("every source quote is in the standard's text", async () => {
    const source = await sourceText();
    const missing = cards().flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });
});

describe("India IS 4707 Part 4 (UV filters): golden cases and lookalikes", () => {
  it("passes every non-pending Part 4 case with the exact citation", async () => {
    const summary = await runEvals(CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  const part4Hits = async (name: string, category: "SUNSCREEN" | "SKIN_CARE" = "SKIN_CARE") => {
    const v = await evaluateCompliance(
      { productName: "Lookalike", market: "IN_CDSCO", productCategory: category, productType: "LEAVE_ON", ingredients: [{ name, concentrationPct: 1 }] } as never,
      { allowPlannedMarkets: true },
    );
    return v.findings.filter((f) => f.citation.startsWith(`${CITE}/`)).map((f) => f.citation);
  };

  it("common ingredients and near-miss names raise nothing from Part 4", async () => {
    for (const name of ["Water", "Aqua", "Glycerin", "Camphor", "Salicylic Acid", "Benzophenone-1", "Benzophenone-2", "Zinc Stearate", "Titanium", "PABA", "Benzoic Acid"]) {
      expect(await part4Hits(name), name).toEqual([]);
    }
  });

  it("each name matches only its own entry", async () => {
    expect(await part4Hits("Benzophenone-3")).toEqual([`${CITE}/iii`]);
    expect(await part4Hits("Benzophenone-4")).toEqual([`${CITE}/xix`]);
    expect(await part4Hits("Ethylhexyl Salicylate")).toEqual([`${CITE}/xvii`]);
    expect(await part4Hits("Ethylhexyl Methoxycinnamate")).toEqual([`${CITE}/x`]);
    expect(await part4Hits("Benzylidene Camphor Sulfonic Acid")).toEqual([`${CITE}/vii`]);
  });

  it("titanium dioxide at a pigment level in skin care is never a Part 4 FAIL", async () => {
    const v = await evaluateCompliance(
      { productName: "Tinted cream", market: "IN_CDSCO", productCategory: "SKIN_CARE", productType: "LEAVE_ON", ingredients: [{ name: "Titanium Dioxide", concentrationPct: 30 }] } as never,
      { allowPlannedMarkets: true },
    );
    expect(v.findings.filter((f) => f.citation.startsWith(`${CITE}/`) && f.severity === "CRITICAL")).toEqual([]);
  });
});
