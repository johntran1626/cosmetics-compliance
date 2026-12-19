import { existsSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { loadAllRuleCards } from "@/lib/rag/ingest";
import { runEvals } from "@/lib/evals/run";
import { CASES } from "@/lib/evals/india/part2a.cases";

/**
 * IS 4707 (Part 2) : 2025, Annex A (substances that must not form part of cosmetic products),
 * built by scripts/ingest_india_is4707_part2a.py. The PDFs are copyrighted and git-ignored:
 * provenance tests skip without them.
 */
const PDF = "data/sources/india/bis/is4707-part2-2025.pdf";
const AMD = "data/sources/india/bis/is4707-part2-2025-amd1.pdf";
const A = "India IS 4707 Part 2 Annex A";
// The per-page download stamp (notice + downloader's details); written so this file never holds it.
const STAMP = new RegExp(
  "Free \\w+ provided by BIS via \\S+ \\S+ Private Limited[\\s\\S]*?\\d{1,3}(?:\\.\\d{1,3}){3}\\.?",
  "g",
);
const WATERMARK = new RegExp(["BSB", "Edge"].join("\\s*") + "|provided\\s+by\\s+BIS", "i");
const EMAIL = /[\w.+-]+@[\w-]+\.[\w.]+/;
// An IP address; "[5.2.1.0 2,6 ..." ring locants in a chemical name are not one.
const IP = /(?<![[\d.])\b\d{1,3}(\.\d{1,3}){3}\b(?![\d\]])/;

const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
const pdfText = (pdf: string) => execFileSync("pdftotext", ["-raw", pdf, "-"]).toString("utf8").replace(STAMP, "");
const annexA = () => loadAllRuleCards().filter((c) => c.id.startsWith("in-is4707-p2a-"));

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
const annexACitations = async (name: string, extra: Record<string, unknown> = {}) =>
  (await check(name, extra)).findings.map((f) => f.citation).filter((c) => c.startsWith(`${A}/`));

describe("India IS 4707 Part 2 Annex A (prohibited): provenance", () => {
  it.skipIf(!existsSync(PDF))("every card quotes the PDF text (download stamp removed)", () => {
    const source = flat(pdfText(PDF));
    expect(WATERMARK.test(source)).toBe(false);
    const missing = annexA().flatMap((c) =>
      c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`),
    );
    expect(missing).toEqual([]);
  });

  it.skipIf(!existsSync(AMD))("Amendment No. 1 changes Annex B only, so no card is amended", () => {
    const amd = pdfText(AMD);
    expect(amd).toMatch(/Annex B, Sl No\. 66 to Sl No\.89/);
    expect(amd).not.toMatch(/Annex A/i);
    expect(annexA().filter((c) => c.citation.includes("(Amd. 1)"))).toEqual([]);
  });

  it("Sl No 1-1614 give one BANNED card each", () => {
    const cards = annexA();
    expect(cards).toHaveLength(1614);
    expect(new Set(cards.map((c) => c.citation))).toEqual(new Set(Array.from({ length: 1614 }, (_, i) => `${A}/${i + 1}`)));
    expect(cards.every((c) => c.id === `in-is4707-p2a-${c.citation.split("/")[1]}`)).toBe(true);
    expect(cards.every((c) => c.ruleStatus === "BANNED" && c.markets.join() === "IN_CDSCO")).toBe(true);
    expect(cards.every((c) => c.effectiveDate === "2025-08-01")).toBe(true);
    // Entries with an exception or condition WARN; the rest FAIL.
    expect(cards.filter((c) => c.condition)).toHaveLength(531);
  });

  it("no card is without quotes, and none carries the download stamp or personal details", () => {
    const cards = annexA();
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const leaked = cards.filter((c) =>
      [c.text, c.target, c.condition ?? "", ...c.sourceQuotes, ...c.aliases].some(
        (s) => WATERMARK.test(s) || EMAIL.test(s) || IP.test(s),
      ),
    );
    expect(leaked.map((c) => c.id)).toEqual([]);
  });

  it("INN asterisks are markers, not part of names", () => {
    expect(annexA().filter((c) => [c.target, ...c.aliases].some((n) => n.includes("(*)"))).map((c) => c.id)).toEqual([]);
  });
});

describe("India IS 4707 Part 2 Annex A (prohibited): golden cases and lookalikes", () => {
  it("passes every non-pending Annex A golden case with the exact citation", async () => {
    const summary = await runEvals(CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("common safe ingredients raise nothing from Annex A", async () => {
    for (const name of [
      "Water", "Aqua", "Glycerin", "Niacinamide", "Phenoxyethanol", "Sodium Hyaluronate", "Zinc Oxide",
      "Titanium Dioxide", "Chromium Oxide Greens", "Tocopherol", "Parfum", "Lead-free", "Leadwort",
      "Human Oligopeptide-1", "Croton Tiglium Leaf Extract", "Anamirta Cocculus Leaf Extract", "Inula Helenium Extract",
    ]) {
      expect(await annexACitations(name), name).toEqual([]);
    }
  });

  it("lookalike names hit their own entry, not a neighbour", async () => {
    // 4-Benzyloxyphenol and 4-ethoxyphenol share entry 176; hydroquinone is 1312, not 176.
    expect(await annexACitations("4-Ethoxyphenol")).toEqual([`${A}/176`]);
    expect(await annexACitations("Hydroquinone")).toEqual([`${A}/1312`]);
    // Aconitine (12) is the alkaloid, not the plant (11).
    expect(await annexACitations("Aconitine")).toEqual([`${A}/12`]);
    expect(await annexACitations("Aconitum Napellus Root Extract")).toEqual([`${A}/11`]);
    // Barium salts are banned except barium sulphide (Annex B) and colourant lakes: WARN, not FAIL.
    const barium = await check("Barium Sulfate");
    expect(barium.findings.filter((f) => f.citation === `${A}/46`).map((f) => f.warnReason)).toEqual(["BANNED_WITH_EXCEPTION"]);
  });
});
