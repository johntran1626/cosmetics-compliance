import { describe, expect, it } from "vitest";
import { readFileSync, readdirSync } from "node:fs";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { US_CFR_CASES } from "@/lib/evals/us.cases";
import { runEvals } from "@/lib/evals/run";

const SOURCES = "data/sources/us";

describe("US 21 CFR: golden cases", () => {
  it("passes every US case with the exact citation", async () => {
    const summary = await runEvals(US_CFR_CASES);
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });
});

describe("US 21 CFR: provenance and lookalikes", () => {
  const usCards = async () => {
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    return loadAllRuleCards().filter((c) => c.markets.includes("US_FDA") && c.citation.startsWith("21 CFR"));
  };

  it("every card quotes the saved eCFR XML (version 2026-12-17)", async () => {
    const norm = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
    const flat = (t: string) =>
      norm(
        t
          .replace(/<[^>]+>/g, " ")
          .replace(/&amp;/g, "&")
          .replace(/&lt;/g, "<")
          .replace(/&gt;/g, ">")
          .replace(/&quot;/g, '"')
          .replace(/&#39;|&apos;/g, "'")
          .replace(/&#x([0-9a-f]+);/gi, (_, h: string) => String.fromCodePoint(parseInt(h, 16)))
          .replace(/&#(\d+);/g, (_, d: string) => String.fromCodePoint(Number(d))),
      );
    const source = readdirSync(SOURCES)
      .filter((f) => f.endsWith(".xml"))
      .map((f) => flat(readFileSync(`${SOURCES}/${f}`, "utf8")))
      .join("\n");
    const cards = await usCards();
    expect(cards.length).toBe(78);
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = cards.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(norm(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });

  const check = (name: string, extra: Record<string, unknown> = {}) =>
    evaluateCompliance({
      productName: "Lookalike",
      market: "US_FDA",
      productCategory: "SKIN_CARE",
      productType: "LEAVE_ON",
      ingredients: [{ name, concentrationPct: 1 }],
      ...extra,
    } as never);

  it.each(["Water", "Glycerin", "Niacinamide", "Dimethicone", "Squalane", "Tocopherol", "Mica", "Red Clover Extract", "Silver Citrate"])(
    "%s in a leave-on cream raises no warning or failure",
    async (name) => {
      expect((await check(name)).findings.filter((f) => f.severity !== "INFO")).toEqual([]);
    },
  );

  it.each([
    ["Red 4", "21 CFR 74.2304"],
    ["Red 40", "21 CFR 74.2340"],
    ["D&C Violet No. 2", "21 CFR 74.2602"],
    ["Ext. D&C Violet No. 2", "21 CFR 74.2602a"],
    ["FD&C Yellow No. 5 Aluminum Lake", "21 CFR 74.2705"],
    ["D&C Yellow No. 5 Aluminum Lake", "21 CFR 74.2705"],
  ])("%s matches only its own listing (%s)", async (name, citation) => {
    const citations = (await check(name)).findings.map((f) => f.citation);
    expect(citations).toEqual([citation]);
  });
});

// CI numbers (2026-12-18): the CFR prints none, so each US color card's CI names come from an official list that
// prints the CI number and the card's name in the same entry (scripts/ingest_us_cfr.py CI_NUMBERS).
describe("US color additives: CI numbers", () => {
  const curated = JSON.parse(readFileSync("data/rules/us/curated-aliases.json", "utf8")) as Record<string, unknown>;
  const norm = (s: string) => s.normalize("NFKC").replace(/No\./g, "No. ").replace(/Aluminium/g, "Aluminum").replace(/\s+/g, " ").trim().toLowerCase();
  const ciOf = (s: string) => s.match(/^CI ?(\d{5}(?::\d)?)$/)?.[1];

  it("every CI name is printed with one of the card's names in a Taiwan, EU or ASEAN colorant entry", () => {
    type Card = { id: string; target: string; aliases?: string[] };
    const read = (f: string) => JSON.parse(readFileSync(f, "utf8")) as Card[];
    const lists = ["data/rules/taiwan/colorants.json", "data/rules/eu/annex-iv.json", "data/rules/asean/annex-iv.json"].flatMap(read);
    const us = read("data/rules/us/color-additives.json");
    const bad: string[] = [];
    let checked = 0;
    for (const card of us) {
      const own = (curated[card.id] as string[] | undefined) ?? [];
      const names = [card.target, ...(card.aliases ?? []), ...own.filter((n) => !ciOf(n))].map(norm);
      for (const ci of own.map(ciOf).filter((c): c is string => !!c)) {
        checked++;
        const ok = lists.some((e) => {
          const all = [e.target, ...(e.aliases ?? [])];
          return all.some((n) => ciOf(n) === ci) && all.some((n) => names.includes(norm(n)));
        });
        if (!ok) bad.push(`${card.id}: CI ${ci}`);
      }
    }
    expect(checked).toBeGreaterThan(60);
    expect(bad).toEqual([]);
  });

  const cites = async (name: string, productCategory = "MAKEUP") =>
    (
      await evaluateCompliance({
        productName: "CI label",
        market: "US_FDA",
        productCategory,
        productType: "LEAVE_ON",
        ingredients: [{ name, concentrationPct: 1 }],
      } as never)
    ).findings.map((f) => f.citation);

  it.each([
    ["CI 16035", "21 CFR 74.2340"],
    ["CI16035", "21 CFR 74.2340"],
    ["CI 77891", "21 CFR 73.2575"],
    ["CI 77491", "21 CFR 73.2250"],
    ["CI 17200", "21 CFR 74.2333"],
    ["CI 12085", "21 CFR 74.2336"],
  ])("%s matches %s", async (name, citation) => {
    expect(await cites(name)).toContain(citation);
  });

  it("CI 15850 (D&C Red No. 6 and No. 7 share it) matches both", async () => {
    expect(await cites("CI 15850")).toEqual(expect.arrayContaining(["21 CFR 74.2306", "21 CFR 74.2307"]));
  });
});
