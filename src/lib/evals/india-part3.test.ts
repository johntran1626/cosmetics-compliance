import { existsSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { loadAllRuleCards } from "@/lib/rag/ingest";
import { runEvals } from "@/lib/evals/run";
import { CASES } from "@/lib/evals/india/part3.cases";

/** IS 4707 (Part 3) : 2025, preservatives. Copyrighted, git-ignored: provenance tests skip without it. */
const PDF = "data/sources/india/bis/is4707-part3-2025.pdf";
const P3 = "India IS 4707 Part 3";
// The per-page download watermark (notice line + downloader's details); written so this file never holds it.
const WATERMARK = new RegExp(["BSB", "Edge"].join("\\s+") + "|provided\\s+by\\s+BIS", "i");
const DETAILS = /[\w.+-]+@[\w-]+\.[\w.]+|\b\d{1,3}(\.\d{1,3}){3}\b/;

const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
const part3Cards = () => loadAllRuleCards().filter((c) => c.id.startsWith("in-is4707-p3-"));

const check = (name: string, extra: Record<string, unknown> = {}) =>
  evaluateCompliance(
    {
      productName: "Lookalike",
      market: "IN_CDSCO",
      productType: "LEAVE_ON",
      productCategory: "SKIN_CARE",
      ingredients: [{ name, concentrationPct: 1 }],
      ...extra,
    },
    { allowPlannedMarkets: true },
  );

describe("India IS 4707 Part 3 (preservatives): provenance", () => {
  it.skipIf(!existsSync(PDF))("every card quotes the PDF text (watermark lines removed)", () => {
    const text = execFileSync("pdftotext", ["-raw", PDF, "-"]).toString("utf8");
    const source = flat(
      text
        .split("\n")
        .filter((l) => !WATERMARK.test(l) && !DETAILS.test(l))
        .join("\n"),
    );
    const missing = part3Cards().flatMap((c) =>
      c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`),
    );
    expect(missing).toEqual([]);
  });

  it("54 entries (i-liii and the unnumbered salicylic acid row) give 64 cards, all RESTRICTED", () => {
    const cards = part3Cards();
    expect(cards).toHaveLength(64);
    expect(new Set(cards.map((c) => c.citation)).size).toBe(54);
    expect(cards.every((c) => c.ruleStatus === "RESTRICTED" && c.markets.join() === "IN_CDSCO")).toBe(true);
    expect(cards.every((c) => c.citation.startsWith(`${P3}/`))).toBe(true);
    expect(cards.every((c) => c.effectiveDate === "2025-08-01")).toBe(true);
  });

  it("no card is without quotes, and none carries the download watermark or personal details", () => {
    const cards = part3Cards();
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const leaked = cards.filter((c) =>
      [c.text, ...c.sourceQuotes, ...c.aliases].some((s) => WATERMARK.test(s) || DETAILS.test(s)),
    );
    expect(leaked.map((c) => c.id)).toEqual([]);
  });
});

describe("India IS 4707 Part 3 (preservatives): golden cases and lookalikes", () => {
  it("passes every non-pending Part 3 golden case with the exact citation", async () => {
    const summary = await runEvals(CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("common safe ingredients raise nothing from Part 3", async () => {
    for (const name of ["Water", "Aqua", "Glycerin", "Benzyl Benzoate", "Ethylhexylglycerin", "Caprylyl Glycol"]) {
      const v = await check(name);
      expect(v.findings.filter((f) => f.citation.startsWith(P3)), name).toEqual([]);
    }
  });

  it("lookalike names hit their own entry, not a neighbour", async () => {
    const citationsFor = async (name: string) =>
      (await check(name)).findings.filter((f) => f.citation.startsWith(P3)).map((f) => f.citation);
    // Sodium benzoate is entry i (with benzoic acid), not ii (the other salts and esters).
    expect(await citationsFor("Sodium Benzoate")).toEqual([`${P3}/i`]);
    expect(await citationsFor("Potassium Benzoate")).toEqual([`${P3}/ii`]);
    // MIT alone is entry l; the MCI/MIT mixture is xxxiv.
    expect(await citationsFor("Methylisothiazolinone")).toEqual([`${P3}/l`]);
    expect(await citationsFor("Methylchloroisothiazolinone")).toEqual([`${P3}/xxxiv`]);
    // Phenoxyethanol (xxvi) is not phenoxyisopropanol (xxxvi); methyl- and propylparaben are ix a and b.
    expect(await citationsFor("Phenoxyethanol")).toEqual([`${P3}/xxvi`]);
    expect(await citationsFor("Methylparaben")).toEqual([`${P3}/ix`]);
    const propyl = (await check("Propylparaben")).findings.find((f) => f.citation === `${P3}/ix`);
    expect(propyl?.message).toMatch(/butyl- and propylparaben/);
  });

  it("starred (*) names in entry xxxvii WARN, unstarred ones keep the 0.1% cap", async () => {
    // Only this part's finding: Part 2 may also restrict these names for non-preservative use.
    const severity = async (name: string) =>
      (await check(name, { ingredients: [{ name, concentrationPct: 0.5 }] })).findings
        .filter((f) => f.citation === `${P3}/xxxvii`)
        .map((f) => f.severity);
    expect(await severity("Cetrimonium Chloride")).toEqual(["WARNING"]);
    expect(await severity("Cetrimonium Bromide")).toEqual(["CRITICAL"]);
  });
});
