/**
 * Decisions helper for Claude, after the user says "done" on the decisions page.
 *
 *   npm run decisions:status              what is decided, rejected (with reasons), waiting, stale
 *   npm run decisions:applied -- <id> "<note>"
 *                                         record that the rules now match an "approved as" decision
 */
import { MARKETS, type MarketId } from "@/lib/markets/registry";
import { WARN_REASON_LABELS } from "@/lib/schemas/compliance";
import {
  appendEvents,
  computeStatuses,
  loadDecisions,
  markApplied,
  type ItemStatus,
} from "@/lib/decisions/store";

function name(s: ItemStatus): string {
  return `${s.item.id} — ${MARKETS[s.item.market as MarketId].name}: ${s.item.subject}`;
}

function verdict(v?: { verdict: string; warnReason?: keyof typeof WARN_REASON_LABELS }): string {
  if (!v) return "";
  return v.warnReason ? `${v.verdict} (${WARN_REASON_LABELS[v.warnReason]})` : v.verdict;
}

function last(s: ItemStatus) {
  return s.events[s.events.length - 1];
}

function status(): void {
  const statuses = computeStatuses(loadDecisions());
  const group = (state: ItemStatus["state"]) => statuses.filter((s) => s.state === state);
  const review = group("NEEDS_REVIEW");
  const stale = group("STALE");
  const waiting = group("WAITING_FOR_CLAUDE");
  const rejected = group("REJECTED").filter((s) => s.resolution === "OPEN");
  const approved = group("APPROVED");

  console.log(
    `Decisions: ${review.length} need review, ${stale.length} stale, ${waiting.length} waiting for Claude, ` +
      `${rejected.length} rejected (open), ${approved.length} approved.\n`
  );
  if (waiting.length) {
    console.log("WAITING FOR CLAUDE (approved with a different verdict: rebuild the rules, then mark applied):");
    for (const s of waiting) console.log(`  ${name(s)}\n    → ${verdict(s.decided)}; reason: ${last(s)?.reason}`);
    console.log();
  }
  if (rejected.length) {
    console.log("REJECTED (propose a fix as a new item with `replaces`):");
    for (const s of rejected) console.log(`  ${name(s)}\n    reason: ${last(s)?.reason}${s.replacedBy ? ` (fix pending: ${s.replacedBy})` : ""}`);
    console.log();
  }
  if (stale.length) {
    console.log("STALE (changed since decided; back in Needs review):");
    for (const s of stale) console.log(`  ${name(s)} ${JSON.stringify(s.changes)}`);
    console.log();
  }
  if (approved.length) {
    console.log("APPROVED (add to docs/DECISIONS.md if not there yet):");
    for (const s of approved) {
      const e = [...s.events].reverse().find((x) => x.action === "approved" || x.action === "approved_as");
      console.log(`  ${name(s)} → ${verdict(s.decided)} on ${e?.at.slice(0, 10)}${e?.reason ? `; note: ${e.reason}` : ""}`);
    }
    console.log();
  }
  if (review.length) {
    console.log("NEEDS REVIEW:");
    for (const s of review) console.log(`  ${name(s)} (suggested ${verdict(s.item.suggestion)})`);
    console.log();
  }
  const open = [...review, ...stale, ...waiting, ...rejected];
  const live = open.filter((s) => MARKETS[s.item.market as MarketId].status === "ACTIVE");
  const liveRules = new Set(live.flatMap((s) => s.item.cardIds)).size;
  console.log(
    `Users see WARN "Not yet verified" on ${liveRules} rules in live markets` +
      (live.length ? ` (${live.map((s) => s.item.id).join(", ")}): decide these first.\n` : ".\n")
  );
  console.log("Markets not live yet: open questions (a market also needs its rule lists finished to go live):");
  for (const m of Object.values(MARKETS).filter((x) => x.status === "PLANNED")) {
    const n = open.filter((s) => s.item.market === m.id).length;
    console.log(`  ${m.name}: ${n === 0 ? "none open" : `${n} open`}`);
  }
}

function applied(id: string | undefined, note: string | undefined): void {
  if (!id || !note) throw new Error('Usage: decisions:applied -- <item id> "<what was changed>"');
  const s = computeStatuses(loadDecisions()).find((x) => x.item.id === id);
  if (!s) throw new Error(`No decision item "${id}"`);
  appendEvents([markApplied(s, note)]);
  console.log(`Recorded: ${name(s)} applied.`);
}

const [command, ...args] = process.argv.slice(2);
if (command === "status") status();
else if (command === "applied") applied(args[0], args.slice(1).join(" "));
else {
  console.error("Usage: status | applied <item id> <note>");
  process.exit(1);
}
