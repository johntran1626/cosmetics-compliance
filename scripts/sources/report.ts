/**
 * Source freshness report: for each market's rule files, which saved sources they come from, when the
 * cards were last checked against them, and which dated changes are coming up or have already passed.
 * Offline: it reads the rule files and saved sources only and fetches nothing.
 * Run: npm run sources:report [-- <days stale, default 90> <days ahead, default 60>]
 *
 * CHECK flags:
 * - stale: the oldest lastVerified is older than <days stale>: compare the source with the official page.
 * - switches soon: cards start (effectiveDate) or stop (supersededOn) within <days ahead>: confirm the
 *   dates still hold (a delay or a new amendment would change them).
 * - superseded: cards whose supersededOn date has passed are no longer used; rebuild without them once
 *   the source drops them.
 */
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";
import { RegulatoryRuleCardSchema } from "@/lib/rag/ingest";
import { CONTRACTS } from "@/lib/evals/contract/index";
import { MARKETS, type MarketId } from "@/lib/markets/registry";

const staleDays = Number(process.argv[2] ?? 90);
const aheadDays = Number(process.argv[3] ?? 60);
const today = new Date().toISOString().slice(0, 10);
const addDays = (iso: string, d: number) => new Date(Date.parse(`${iso}T00:00:00Z`) + d * 86_400_000).toISOString().slice(0, 10);
const daysSince = (iso: string) => Math.round((Date.parse(`${today}T00:00:00Z`) - Date.parse(`${iso}T00:00:00Z`)) / 86_400_000);
const soon = addDays(today, aheadDays);

function listFiles(p: string): string[] {
  if (!existsSync(p)) return [];
  if (statSync(p).isFile()) return [p];
  return readdirSync(p).flatMap((f) => listFiles(path.join(p, f)));
}

/** A source's date: the one in its name ("...-2026-05-18.xhtml", a version or download date), else the file's local date. */
function dated(file: string): string {
  const named = path.basename(file).match(/(20\d\d-\d\d-\d\d)/)?.[1];
  if (named) return `dated ${named}`;
  const t = statSync(file).mtime;
  const local = new Date(t.getTime() - t.getTimezoneOffset() * 60_000).toISOString().slice(0, 10);
  return `file date ${local}`;
}
const cardsN = (n: number) => `${n} card${n === 1 ? "" : "s"}`;

const range = (xs: string[]) => {
  const s = [...new Set(xs)].sort();
  return s.length === 0 ? "-" : s.length === 1 ? s[0] : `${s[0]} .. ${s[s.length - 1]}`;
};

const flagged: string[] = [];
console.log(`# Source freshness report (${today}; stale after ${staleDays} days; switches within ${aheadDays} days)\n`);
for (const m of CONTRACTS) {
  const market = MARKETS[m.market as MarketId];
  console.log(`## ${m.market} (${market?.status ?? "?"})`);
  const sources = [...new Set(m.entries.flatMap((e) => e.sources))].flatMap(listFiles).sort();
  for (const f of sources) console.log(`- source ${f} (${dated(f)})`);
  for (const e of m.entries) {
    if (!existsSync(e.file)) {
      console.log(`- ${e.file}: missing`);
      continue;
    }
    const cards = (JSON.parse(readFileSync(e.file, "utf8")) as unknown[]).map((c) => RegulatoryRuleCardSchema.parse(c));
    const verified = cards.map((c) => c.lastVerified).filter((x): x is string => !!x);
    const oldest = verified.sort()[0];
    const upcoming = cards.filter((c) => c.effectiveDate && c.effectiveDate > today);
    const ending = cards.filter((c) => c.supersededOn && c.supersededOn > today);
    const ended = cards.filter((c) => c.supersededOn && c.supersededOn <= today);
    const flags: string[] = [];
    if (!oldest) {
      if (cards.length > 0) flags.push("no lastVerified");
    } else if (daysSince(oldest) > staleDays) flags.push(`stale (verified ${daysSince(oldest)} days ago)`);
    const switching = [...upcoming.map((c) => c.effectiveDate!), ...ending.map((c) => c.supersededOn!)].filter((d) => d <= soon);
    if (switching.length) flags.push(`switches soon (${range(switching)}: ${cardsN(switching.length)})`);
    if (ended.length) flags.push(`superseded (${cardsN(ended.length)} no longer used)`);
    console.log(
      `- ${e.file}: ${cardsN(cards.length)}; in force from ${range(cards.filter((c) => !upcoming.includes(c)).map((c) => c.effectiveDate ?? "-"))}; ` +
        `last verified ${range(verified)}` +
        (upcoming.length ? `; ${upcoming.length} start later (${range(upcoming.map((c) => c.effectiveDate!))})` : "") +
        (ending.length ? `; ${ending.length} end on ${range(ending.map((c) => c.supersededOn!))}` : "") +
        (flags.length ? `\n  CHECK: ${flags.join("; ")}` : ""),
    );
    if (flags.length) flagged.push(`${m.market} ${e.file}: ${flags.join("; ")}`);
  }
  console.log("");
}
console.log(`## To check (${flagged.length})\n`);
for (const f of flagged) console.log(`- ${f}`);
