/**
 * Rule contract report: per rule file, how many cards fail QUOTES / LIMIT_IN_QUOTE / NAMES_IN_SOURCE,
 * with examples. Run: npm run contract:report [-- <path fragment> [examples]]
 */
import { readFileSync } from "node:fs";
import { RegulatoryRuleCardSchema } from "@/lib/rag/ingest";
import { CONTRACTS } from "@/lib/evals/contract/index";
import { cardStatesLimit, norm, SourceIndex } from "@/lib/evals/contract/source-text";
const ixs = new Map<string, SourceIndex>();
const only = process.argv[2] ?? "";
const show = Number(process.argv[3] ?? 3);
for (const m of CONTRACTS) for (const e of m.entries.filter((x) => x.file.includes(only))) {
  const get = (spans?: RegExp) => {
    const key = JSON.stringify([e.sources, e.dropLines?.source, spans?.source]);
    const x = ixs.get(key) ?? new SourceIndex(e.sources, e.dropLines, spans); ixs.set(key, x); return x;
  };
  const ix = get(), nameIx = get(e.dropSpans); // dropSpans: names only

  const cards = (JSON.parse(readFileSync(e.file, "utf8")) as unknown[]).map((c) => RegulatoryRuleCardSchema.parse(c));
  const q: string[] = [], l: string[] = [], n: string[] = [];
  for (const c of cards) {
    if (!c.sourceQuotes.length) q.push(`${c.id}: none`);
    for (const s of c.sourceQuotes) if (!ix.has(norm(s))) q.push(`${c.id}: ${s.slice(0, 70)}`);
    for (const x of c.limits.filter((y) => y.maxPct < 100)) if (!cardStatesLimit(c.sourceQuotes, x.maxPct, e.limitUnitHeader)) l.push(`${c.id}: ${x.maxPct} | ${c.sourceQuotes.join(" / ").slice(0, 90)}`);
    if (c.kind !== "CLAIM")
      for (const a of [c.target, ...c.aliases]) {
        const forms = [a, ...(e.nameForms ?? []).filter((f) => f.from.test(a)).map((f) => a.replace(f.from, f.to))];
        if (!forms.some((f) => nameIx.has(norm(f)))) n.push(`${c.id}: ${a}`);
      }
  }
  console.log(`\n## ${e.file} cards=${cards.length} src=${ix.size} QUOTES=${q.length} LIMIT=${l.length} NAMES=${n.length}`);
  for (const [k, v] of [["Q", q], ["L", l], ["N", n]] as const) v.slice(0, show).forEach((x) => console.log(`  ${k} ${x}`));
}
