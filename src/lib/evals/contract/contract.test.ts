import { existsSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { CURATED_ALIAS_FILES, loadAllRuleCards, RegulatoryRuleCardSchema } from "@/lib/rag/ingest";
import { CONTRACTS, SEED_CARD_IDS } from "./index";
import { cardStatesLimit, norm, SourceIndex } from "./source-text";
import type { GapCheck, RuleFileEntry } from "./types";

/**
 * The rule contract (2026-12-18): every rule file of every market is checked the same way.
 * STRUCTURE always applies. QUOTES / LIMIT_IN_QUOTE / NAMES_IN_SOURCE apply unless the file lists
 * the check as a gap in its market file; a listed gap must still be real.
 */

type Card = ReturnType<typeof RegulatoryRuleCardSchema.parse>;
const FORBIDDEN = [/BSB Edge/i, /[\w.+-]+@[\w-]+\.(?:com|net|org|in|co)\b/i];
const SHOW = 25;

const indexes = new Map<string, SourceIndex>();
/** dropSpans applies to the name check only: quotes are copied verbatim, annotations included. */
function sourceIndex(e: RuleFileEntry, forNames = false): SourceIndex {
  const spans = forNames ? e.dropSpans : undefined;
  const key = JSON.stringify([e.sources, e.dropLines?.source, spans?.source]);
  let ix = indexes.get(key);
  if (!ix) indexes.set(key, (ix = new SourceIndex(e.sources, e.dropLines, spans)));
  return ix;
}

function readCards(file: string): { raw: string; cards: Card[] } {
  const raw = readFileSync(file, "utf8");
  return { raw, cards: (JSON.parse(raw) as unknown[]).map((c) => RegulatoryRuleCardSchema.parse(c)) };
}

function structure(e: RuleFileEntry, raw: string, cards: Card[]): string[] {
  const out: string[] = [];
  for (const re of FORBIDDEN) if (re.test(raw)) out.push(`file contains forbidden text ${re}`);
  for (const f of e.nameForms ?? []) if (f.why.trim().length < 20) out.push(`name form ${f.from} needs a real "why"`);
  if (e.limitUnitHeader && e.limitUnitHeader.why.trim().length < 20) out.push(`limitUnitHeader needs a real "why"`);
  for (const c of cards) {
    if (!c.markets.every((m) => e.markets.includes(m))) out.push(`${c.id}: market ${c.markets} not in ${e.markets}`);
    if (!e.citationPrefixes.some((p) => c.citation.startsWith(p))) out.push(`${c.id}: citation "${c.citation}"`);
    for (const l of c.limits) {
      if (!(l.maxPct > 0 && l.maxPct <= 100)) out.push(`${c.id}: maxPct ${l.maxPct}`);
      if (l.otherwise && l.whenCategory) out.push(`${c.id}: a limit is both "otherwise" and category-specific`);
      if (l.otherwise && !c.limits.some((x) => x.whenCategory || x.appliesTo))
        out.push(`${c.id}: "otherwise" limit with no category or product-type limit beside it`);
    }
  }
  return out;
}

function gapCheck(check: GapCheck, e: RuleFileEntry, cards: Card[]): string[] {
  const ix = sourceIndex(e, check === "NAMES_IN_SOURCE");
  const out: string[] = [];
  for (const c of cards) {
    if (check === "QUOTES") {
      if (c.sourceQuotes.length === 0) out.push(`${c.id}: no sourceQuotes`);
      for (const q of c.sourceQuotes) if (!ix.has(norm(q))) out.push(`${c.id}: quote not in source: ${q.slice(0, 80)}`);
    } else if (check === "LIMIT_IN_QUOTE") {
      // 100% means "no cap" (e.g. Korea: restricted in leave-on only), never a printed number.
      for (const l of c.limits.filter((x) => x.maxPct < 100))
        if (!cardStatesLimit(c.sourceQuotes, l.maxPct, e.limitUnitHeader)) out.push(`${c.id}: limit ${l.maxPct}% not stated in its quotes`);
    } else {
      // Claim cards may be paraphrased claim wording; their claimPatterns do the matching.
      if (c.kind === "CLAIM") continue;
      for (const n of [c.target, ...c.aliases]) {
        const forms = [n, ...(e.nameForms ?? []).filter((f) => f.from.test(n)).map((f) => n.replace(f.from, f.to))];
        if (!forms.some((f) => ix.has(norm(f)))) out.push(`${c.id}: name not in source: ${n}`);
      }
    }
  }
  return out;
}

const report = (v: string[]) => (v.length > SHOW ? [...v.slice(0, SHOW), `… and ${v.length - SHOW} more`] : v);

describe("Rule contract: coverage", () => {
  const entries = CONTRACTS.flatMap((m) => m.entries);

  it("every loaded rule card comes from a registered rule file (or is a seed card)", () => {
    const registered = new Set(entries.flatMap((e) => readCards(e.file).cards.map((c) => c.id)));
    const loose = loadAllRuleCards().map((c) => c.id).filter((id) => !registered.has(id) && !SEED_CARD_IDS.includes(id));
    expect(report(loose)).toEqual([]);
  });

  it("every registered rule file is loaded by the pipeline", () => {
    const loaded = new Set(loadAllRuleCards().map((c) => c.id));
    const notLoaded = entries.filter((e) => readCards(e.file).cards.some((c) => !loaded.has(c.id))).map((e) => e.file);
    expect(notLoaded).toEqual([]);
  });

  it("card ids are unique across every market", () => {
    const seen = new Set<string>();
    const dup = entries.flatMap((e) => readCards(e.file).cards.map((c) => c.id)).filter((id) => seen.has(id) || !seen.add(id));
    expect(report(dup)).toEqual([]);
  });

  it("every curated-names file is registered and says how its names were verified", () => {
    const files = CONTRACTS.flatMap((m) => m.curatedAliasFiles);
    expect(files.length).toBe(CURATED_ALIAS_FILES.length);
    for (const f of files) {
      const json = JSON.parse(readFileSync(f, "utf8")) as Record<string, unknown>;
      expect(typeof json._about === "string" && json._about.length > 20, `${f} needs an _about saying how names were verified`).toBe(true);
    }
  });
});

for (const m of CONTRACTS) {
  describe(`Rule contract: ${m.market}`, () => {
    for (const e of m.entries) {
      const present = existsSync(e.file);
      it(`${e.file}: structure`, () => {
        expect(present, "rule file missing").toBe(true);
        const { raw, cards } = readCards(e.file);
        expect(report(structure(e, raw, cards))).toEqual([]);
      });
      for (const check of ["QUOTES", "LIMIT_IN_QUOTE", "NAMES_IN_SOURCE"] as GapCheck[]) {
        const needsSource = check !== "LIMIT_IN_QUOTE";
        it(`${e.file}: ${check}${e.gaps.includes(check) ? " (open gap)" : ""}`, ({ skip }) => {
          if (needsSource && sourceIndex(e).size === 0) skip(`saved sources not on this machine: ${e.sources}`);
          const v = gapCheck(check, e, readCards(e.file).cards);
          if (e.gaps.includes(check)) {
            expect(v.length, `${check} now passes: remove it from gaps in markets/*.ts`).toBeGreaterThan(0);
          } else {
            expect(report(v)).toEqual([]);
          }
        }, 120_000);
      }
    }
  });
}

describe("Rule contract: engine findings", () => {
  it("a product-type limit replaces the 'other products' limit (Korea benzalkonium: 0.1% rinse-off, 0.05% other)", async () => {
    const { evaluateCompliance } = await import("@/lib/ai/evaluate");
    const run = (productType: "RINSE_OFF" | "LEAVE_ON") =>
      evaluateCompliance(
        {
          productName: "Shampoo",
          market: "KR_MFDS",
          productType,
          productCategory: "HAIR_CARE",
          ingredients: [{ name: "Benzalkonium Chloride", concentrationPct: 0.06 }],
          claims: [],
        },
        { allowPlannedMarkets: true },
      );
    const status = (v: Awaited<ReturnType<typeof run>>) =>
      v.findings.find((f) => f.citation.includes("Korea MFDS Safety Standards Annex 2"))?.severity;
    expect(status(await run("RINSE_OFF"))).not.toBe("CRITICAL");
    expect(status(await run("LEAVE_ON"))).toBe("CRITICAL");
  });
});
