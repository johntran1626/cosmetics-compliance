import { existsSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { loadAllRuleCards } from "@/lib/rag/ingest";
import { runEvals } from "@/lib/evals/run";
import { CASES } from "@/lib/evals/india/part2b.cases";

/**
 * IS 4707 (Part 2) : 2025, Annex B (substances allowed only with the restrictions and conditions
 * laid down) and its Amendment No. 1 (2026), built by scripts/ingest_india_is4707_part2b.py. The
 * PDFs are copyrighted and git-ignored: provenance tests skip without them.
 */
const PDF = "data/sources/india/bis/is4707-part2-2025.pdf";
const AMD = "data/sources/india/bis/is4707-part2-2025-amd1.pdf";
const B = "India IS 4707 Part 2 Annex B";
// Lines of the per-page download stamp (notice + downloader's details); written so this file never holds it.
const STAMP_LINE = new RegExp(["BSB", "Edge"].join("\\s*") + "|@|\\d{1,3}(?:\\.\\d{1,3}){3}");
const WATERMARK = new RegExp(["BSB", "Edge"].join("\\s*") + "|provided\\s+by\\s+BIS", "i");
const EMAIL = /[\w.+-]+@[\w-]+\.[\w.]+/;
// An IP address; ring locants like "[4.1.0]" in a chemical name are not one.
const IP = /(?<![[\d.])\b\d{1,3}(\.\d{1,3}){3}\b(?![\d\]])/;

// The PDF text has stray control characters (\x03) between words: drop them with the spaces.
const flat = (t: string) => t.normalize("NFKC").replace(/[\s\x00-\x1f]+/g, "");
const pdfText = (pdf: string) =>
  execFileSync("pdftotext", ["-raw", pdf, "-"])
    .toString("utf8")
    // Split as Python's splitlines() does in the ingest script: a page break (\f) starts a line.
    .split(/[\n\r\f\v\x1c-\x1e\x85\u2028\u2029]/)
    .filter((l) => !STAMP_LINE.test(l))
    .join("\n");
const annexB = () => loadAllRuleCards().filter((c) => c.id.startsWith("in-is4707-p2b-"));

// Sl No 1-313 (no plain 8, 10 or 15) plus 8a-8c, 10a-10b, 15a and 99a; Amd. 1 deletes 303 and 304.
const SL = [
  ...Array.from({ length: 313 }, (_, i) => String(i + 1)).filter((n) => !["8", "10", "15", "303", "304"].includes(n)),
  "8a", "8b", "8c", "10a", "10b", "15a", "99a",
];
const AMENDED = [...Array.from({ length: 24 }, (_, i) => String(66 + i)), "300", "301"];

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
const annexBCitations = async (name: string, extra: Record<string, unknown> = {}) =>
  (await check(name, extra)).findings.map((f) => f.citation).filter((c) => c.startsWith(`${B}/`));

describe("India IS 4707 Part 2 Annex B (restricted): provenance", () => {
  it.skipIf(!existsSync(PDF) || !existsSync(AMD))("every card quotes the 2025 text or Amendment No. 1 (download stamp removed)", () => {
    const source = flat(pdfText(PDF)) + flat(pdfText(AMD));
    expect(WATERMARK.test(source)).toBe(false);
    const missing = annexB().flatMap((c) =>
      c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`),
    );
    expect(missing).toEqual([]);
  });

  it.skipIf(!existsSync(AMD))("Amendment No. 1 substitutes Sl No 66-89, corrects 300-301 and deletes 303-304", () => {
    const amd = pdfText(AMD);
    expect(amd).toMatch(/Annex B, Sl No\. 66 to Sl No\.89/);
    expect(amd).toMatch(/Sl No 303\] — ‘Delete’/);
    expect(amd).toMatch(/Sl No 304\] —‘Delete’/);
  });

  it("one RESTRICTED card per entry, with exact citations and dates", () => {
    const cards = annexB();
    expect(cards).toHaveLength(315);
    const cite = (n: string) => `${B}/${n}${AMENDED.includes(n) ? " (Amd. 1)" : ""}`;
    expect(new Set(cards.map((c) => c.citation))).toEqual(new Set(SL.map(cite)));
    expect(cards.every((c) => c.id === `in-is4707-p2b-${c.citation.split("/")[1]?.split(" ")[0]}`)).toBe(true);
    expect(cards.every((c) => c.ruleStatus === "RESTRICTED" && c.markets.join() === "IN_CDSCO")).toBe(true);
    for (const c of cards) {
      expect(c.effectiveDate, c.id).toBe(c.citation.endsWith("(Amd. 1)") ? "2026-10-01" : "2025-08-01");
    }
  });

  it("no card is without quotes, and none carries the download stamp or personal details", () => {
    const cards = annexB();
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const leaked = cards.filter((c) =>
      [c.text, c.target, ...c.sourceQuotes, ...c.aliases].some((s) => WATERMARK.test(s) || EMAIL.test(s) || IP.test(s)),
    );
    expect(leaked.map((c) => c.id)).toEqual([]);
  });

  it("column (5) goes after 'Other limitations:' and column (6) after 'Label warnings:'", () => {
    const ammonia = annexB().find((c) => c.id === "in-is4707-p2b-4")!;
    expect(ammonia.text).toMatch(/Label warnings: Above 2 percent: contains ammonia/);
    const tagetes = annexB().find((c) => c.id === "in-is4707-p2b-300")!;
    expect(tagetes.text).toMatch(/Other limitations: .*\(Sl No 301\)/);
  });
});

describe("India IS 4707 Part 2 Annex B (restricted): golden cases and lookalikes", () => {
  it("passes every non-pending Annex B golden case with the exact citation", async () => {
    const summary = await runEvals(CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("common safe ingredients raise nothing from Annex B", async () => {
    for (const name of [
      "Water", "Aqua", "Glycerin", "Niacinamide", "Phenoxyethanol", "Sodium Hyaluronate", "Tocopherol",
      "Ethanol", "Alcohol", "Benzene", "Phenol", "Sodium", "Sulphate", "Extract", "Turpentine Oil Free",
    ]) {
      expect(await annexBCitations(name), name).toEqual([]);
    }
  });

  it("entries deleted by Amendment No. 1 (menthol, camphor) raise nothing from Annex B", async () => {
    for (const name of ["Menthol", "l-Menthol", "Camphor"]) {
      expect(await annexBCitations(name, { productCategory: "ORAL_HYGIENE", productType: "RINSE_OFF" }), name).toEqual([]);
    }
  });

  it("lookalike names hit their own entry, not a neighbour", async () => {
    // Hydroquinone (13, artificial nails) is not its methyl ether, Mequinol (92).
    expect(await annexBCitations("Hydroquinone")).toEqual([`${B}/13`]);
    expect(await annexBCitations("p-Hydroxyanisol")).toEqual([`${B}/92`]);
    // Toluene (180) is not Toluene-2,5-diamine (10a).
    expect(await annexBCitations("Toluene-2,5-Diamine", { productCategory: "HAIR_DYE_OXIDATIVE" })).toEqual([`${B}/10a`]);
    // 2-(2-Ethoxyethoxy)ethanol (297) does not make "ethanol" a name of that entry.
    expect(await annexBCitations("Ethoxydiglycol")).toEqual([`${B}/297`]);
    // Limonene, printed in entries 85 (d-), 162 (l-) and 163 (dl-), hits those three only.
    expect((await annexBCitations("Limonene")).sort()).toEqual([`${B}/162`, `${B}/163`, `${B}/85 (Amd. 1)`].sort());
  });

  it("a hair-dye substance that is also a Part 1 colourant WARNs outside hair dyes; others FAIL", async () => {
    const acidRed33 = await check("Acid Red 33", { productCategory: "LIP_PRODUCT" });
    expect(acidRed33.findings.filter((f) => f.citation === `${B}/189`).map((f) => f.warnReason)).toEqual(["CONDITIONS_OF_USE"]);
    const hcBlue2 = await check("HC Blue No 2", { productCategory: "LIP_PRODUCT" });
    expect(hcBlue2.findings.find((f) => f.citation === `${B}/194`)?.severity).toBe("CRITICAL");
  });
});
