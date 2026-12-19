import { existsSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { runEvals } from "@/lib/evals/run";
import { CASES } from "@/lib/evals/india/part1.cases";

const PDF = "data/sources/india/bis/is4707-part1-2020.pdf";
const AMD = "data/sources/india/bis/is4707-part1-2020-amd1.pdf";

const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");

/** pdftotext -raw text with the per-page download watermark removed (same cleaning as the ingest script). */
async function sourceText(files: string[]): Promise<string> {
  const { execFileSync } = await import("node:child_process");
  return files
    .map((f) =>
      flat(
        execFileSync("pdftotext", ["-raw", f, "-"])
          .toString("utf8")
          .split("\n")
          .filter((line) => !line.includes("BSB Edge"))
          .map((line) =>
            line.replace(/^.*?\([^()\s]*@[^()\s]*\)\s*/, "").replace(/(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}\.?/g, "")
          )
          .join("\n")
      )
    )
    .join(" ");
}

async function part1Cards() {
  const { loadAllRuleCards } = await import("@/lib/rag/ingest");
  return loadAllRuleCards().filter((c) => c.id.startsWith("in-is4707-p1-"));
}

describe("India IS 4707 Part 1 (colourants): provenance and lookalikes", () => {
  it("has one card per Sl No.: 1-154, and 155-179 from Amendment No. 1 (no 177 printed)", async () => {
    const cards = await part1Cards();
    expect(cards).toHaveLength(178);
    expect(cards.every((c) => c.markets.length === 1 && c.markets[0] === "IN_CDSCO")).toBe(true);
    const amended = cards.filter((c) => c.citation.endsWith("(Amd. 1)"));
    expect(amended).toHaveLength(24);
    expect(amended.every((c) => c.effectiveDate === "2023-02-01")).toBe(true);
    expect(cards.filter((c) => !c.citation.endsWith("(Amd. 1)")).every((c) => c.effectiveDate === "2020-07-01")).toBe(true);
    expect(cards.some((c) => c.citation === "India IS 4707 Part 1/177 (Amd. 1)")).toBe(false);
  });

  it("every card has quotes, and no card carries the download watermark", async () => {
    const cards = await part1Cards();
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const leaked = cards.filter((c) =>
      [c.text, ...c.sourceQuotes, ...c.aliases].some((t) => /BSB Edge|@|(?:\d{1,3}\.){3}\d{1,3}/.test(t))
    );
    expect(leaked.map((c) => c.id)).toEqual([]);
  });

  it.skipIf(!existsSync(PDF) || !existsSync(AMD))("every quote is in the standard or its amendment (PDF text)", async () => {
    const source = await sourceText([PDF, AMD]);
    const cards = await part1Cards();
    const missing = cards.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });

  it("golden cases pass", async () => {
    const summary = await runEvals(CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  const check = (name: string, productCategory = "SKIN_CARE", productType = "LEAVE_ON") =>
    evaluateCompliance(
      { productName: "Lookalike", market: "IN_CDSCO", productCategory, productType, ingredients: [{ name, concentrationPct: 1 }] } as never,
      { allowPlannedMarkets: true }
    );
  const part1Citations = async (name: string) =>
    (await check(name)).findings.map((f) => f.citation).filter((c) => c.startsWith("India IS 4707 Part 1/"));

  it("common non-colourant ingredients raise nothing from Part 1", async () => {
    for (const name of ["Water", "Aqua", "Glycerin", "Dimethicone", "Stearic Acid", "Iron", "Zinc", "Red 40", "Lead"]) {
      expect(await part1Citations(name), name).toEqual([]);
    }
  });

  it("a CI number matches only its own entry (and its salts), never a neighbour", async () => {
    expect(await part1Citations("CI 77891")).toEqual(["India IS 4707 Part 1/144"]);
    expect(await part1Citations("CI 15850:2")).toEqual(["India IS 4707 Part 1/27"]);
    expect(await part1Citations("CI 77268:1")).toEqual(["India IS 4707 Part 1/129"]);
    // Not listed: CI 77268 without the ":1", CI 77890, and a six-digit number.
    expect(await part1Citations("CI 77268")).toEqual([]);
    expect(await part1Citations("CI 77890")).toEqual([]);
    expect(await part1Citations("CI 778910")).toEqual([]);
  });
});
