import { createHash } from "node:crypto";
import fs from "node:fs";
import path from "node:path";
import { loadAllRuleCards, type RegulatoryRuleCard } from "@/lib/rag/ingest";
import type { WarnReason } from "@/lib/schemas/compliance";
import {
  DecisionBatchSchema,
  DecisionEventSchema,
  type DecidedVerdict,
  type DecisionBatch,
  type DecisionEvent,
  type DecisionItem,
  type DecisionRequest,
  type SuggestedVerdict,
} from "./schema";

/** data/decisions: items/<batch>.json (questions) and log.jsonl (decisions, append-only). */
export const DECISIONS_DIR = path.join(process.cwd(), "data", "decisions");

export interface DecisionsData {
  batches: DecisionBatch[];
  events: DecisionEvent[];
}

export class DecisionError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "DecisionError";
  }
}

export function loadDecisions(dir: string = DECISIONS_DIR): DecisionsData {
  const itemsDir = path.join(dir, "items");
  const files = fs.existsSync(itemsDir)
    ? fs.readdirSync(itemsDir).filter((f) => f.endsWith(".json")).sort()
    : [];
  const batches = files.map((f) => {
    const parsed = DecisionBatchSchema.safeParse(JSON.parse(fs.readFileSync(path.join(itemsDir, f), "utf8")));
    if (!parsed.success) throw new DecisionError(`${f}: ${parsed.error.issues.map((i) => i.message).join("; ")}`);
    return parsed.data;
  });
  const ids = batches.flatMap((b) => b.items.map((i) => i.id));
  const dupes = ids.filter((id, n) => ids.indexOf(id) !== n);
  if (dupes.length > 0) throw new DecisionError(`Duplicate decision item ids: ${dupes.join(", ")}`);

  const logPath = path.join(dir, "log.jsonl");
  const events = fs.existsSync(logPath)
    ? fs
        .readFileSync(logPath, "utf8")
        .split("\n")
        .filter((line) => line.trim())
        .map((line, n) => {
          const parsed = DecisionEventSchema.safeParse(JSON.parse(line));
          if (!parsed.success) throw new DecisionError(`log.jsonl line ${n + 1} is not a valid decision`);
          return parsed.data;
        })
    : [];
  return { batches, events };
}

export function appendEvents(events: DecisionEvent[], dir: string = DECISIONS_DIR): void {
  if (events.length === 0) return;
  fs.mkdirSync(dir, { recursive: true });
  fs.appendFileSync(path.join(dir, "log.jsonl"), events.map((e) => JSON.stringify(e)).join("\n") + "\n");
}

// ---------- fingerprints: an approval covers exactly the question and rules it was made on ----------

function stable(value: unknown): string {
  if (Array.isArray(value)) return `[${value.map(stable).join(",")}]`;
  if (value && typeof value === "object") {
    return `{${Object.keys(value)
      .sort()
      .filter((k) => (value as Record<string, unknown>)[k] !== undefined)
      .map((k) => `${JSON.stringify(k)}:${stable((value as Record<string, unknown>)[k])}`)
      .join(",")}}`;
  }
  return JSON.stringify(value);
}

function hash(text: string): string {
  return createHash("sha256").update(text).digest("hex").slice(0, 16);
}

export interface Fingerprint {
  fingerprint: string;
  itemHash: string;
  cardHashes: Record<string, string>;
}

export function fingerprintOf(item: DecisionItem, cardsById: Map<string, RegulatoryRuleCard>): Fingerprint {
  const itemHash = hash(stable(item));
  const cardHashes: Record<string, string> = {};
  for (const id of [...item.cardIds].sort()) {
    const card = cardsById.get(id);
    cardHashes[id] = card ? hash(stable(card)) : "missing";
  }
  return { fingerprint: hash(itemHash + stable(cardHashes)), itemHash, cardHashes };
}

// ---------- status of each question ----------

export type ItemState = "NEEDS_REVIEW" | "STALE" | "WAITING_FOR_CLAUDE" | "APPROVED" | "REJECTED";
export type RejectedResolution = "OPEN" | "REPLACED" | "DROPPED";

export interface StaleChanges {
  question: boolean;
  cardsChanged: string[];
  cardsAdded: string[];
  cardsRemoved: string[];
}

export interface ItemStatus {
  item: DecisionItem;
  batch: { batch: string; title: string };
  state: ItemState;
  /** What was decided (approved / approved as / applied). */
  decided?: { verdict: SuggestedVerdict; warnReason?: WarnReason; asSuggested: boolean };
  /** Every event for this item, oldest first. */
  events: DecisionEvent[];
  resolution?: RejectedResolution;
  replacedBy?: string;
  changes?: StaleChanges;
  current: Fingerprint;
}

function diff(ref: DecisionEvent, now: Fingerprint): StaleChanges {
  const before = ref.cardHashes;
  const after = now.cardHashes;
  return {
    question: ref.itemHash !== now.itemHash,
    cardsChanged: Object.keys(after).filter((id) => id in before && before[id] !== after[id]),
    cardsAdded: Object.keys(after).filter((id) => !(id in before)),
    cardsRemoved: Object.keys(before).filter((id) => !(id in after)),
  };
}

export function cardsByIdMap(): Map<string, RegulatoryRuleCard> {
  return new Map(loadAllRuleCards().map((c) => [c.id, c]));
}

export function computeStatuses(
  data: DecisionsData,
  cardsById: Map<string, RegulatoryRuleCard> = cardsByIdMap()
): ItemStatus[] {
  const statuses = data.batches.flatMap((b) =>
    b.items.map((item): ItemStatus => {
      const events = data.events.filter((e) => e.itemId === item.id);
      const current = fingerprintOf(item, cardsById);
      let state: ItemState = "NEEDS_REVIEW";
      let decided: ItemStatus["decided"];
      let ref: DecisionEvent | undefined;
      for (const e of events) {
        if (e.action === "approved") {
          state = "APPROVED";
          decided = { verdict: item.suggestion.verdict, warnReason: item.suggestion.warnReason, asSuggested: true };
          ref = e;
        } else if (e.action === "approved_as" && e.verdict) {
          state = "WAITING_FOR_CLAUDE";
          decided = { verdict: e.verdict, warnReason: e.warnReason, asSuggested: false };
          ref = undefined;
        } else if (e.action === "applied" && (state === "WAITING_FOR_CLAUDE" || state === "APPROVED")) {
          // Also an approved suggestion that needed a rebuild: the rebuilt rules become what was approved.
          state = "APPROVED";
          ref = e;
        } else if (e.action === "rejected") {
          state = "REJECTED";
          decided = undefined;
          ref = e;
        } else if (e.action === "reopened") {
          state = "NEEDS_REVIEW";
          decided = undefined;
          ref = undefined;
        }
      }
      const status: ItemStatus = { item, batch: { batch: b.batch, title: b.title }, state, decided, events, current };
      if ((state === "APPROVED" || state === "REJECTED") && ref && ref.fingerprint !== current.fingerprint) {
        status.changes = diff(ref, current);
        if (state === "APPROVED") status.state = "STALE";
      }
      return status;
    })
  );

  for (const s of statuses.filter((x) => x.state === "REJECTED")) {
    const fixes = statuses.filter((x) => x.item.replaces === s.item.id);
    const approvedFix = fixes.find((x) => x.state === "APPROVED");
    if (approvedFix) {
      s.resolution = approvedFix.decided?.verdict === "NOT_CHECKED" ? "DROPPED" : "REPLACED";
      s.replacedBy = approvedFix.item.id;
    } else if (s.changes) {
      // The law changed since the rejection: worth a second look.
      s.state = "STALE";
    } else {
      s.resolution = "OPEN";
      s.replacedBy = fixes[0]?.item.id;
    }
  }
  return statuses;
}

// ---------- recording a decision ----------

const DECIDABLE: ItemState[] = ["NEEDS_REVIEW", "STALE"];
const REOPENABLE: ItemState[] = ["APPROVED", "WAITING_FOR_CLAUDE", "REJECTED"];

function event(
  s: ItemStatus,
  action: DecisionEvent["action"],
  by: DecisionEvent["by"],
  now: Date,
  extra: { verdict?: DecidedVerdict; warnReason?: WarnReason; reason?: string } = {}
): DecisionEvent {
  return {
    at: now.toISOString(),
    itemId: s.item.id,
    action,
    by,
    ...extra,
    fingerprint: s.current.fingerprint,
    itemHash: s.current.itemHash,
    cardHashes: s.current.cardHashes,
  };
}

/** Turn a request from the page into log events, checking it is allowed in the item's state. */
export function decide(
  request: DecisionRequest,
  statuses: ItemStatus[],
  now: Date = new Date()
): DecisionEvent[] {
  if (request.action === "approve_batch") {
    const open = statuses.filter((s) => s.batch.batch === request.batch && DECIDABLE.includes(s.state));
    if (open.length === 0) throw new DecisionError("Nothing in this batch is waiting for review.");
    return open.map((s) =>
      event(s, "approved", "you", now, { verdict: plainVerdict(s.item.suggestion.verdict), reason: request.note || undefined })
    );
  }
  const s = statuses.find((x) => x.item.id === request.itemId);
  if (!s) throw new DecisionError(`No decision item "${request.itemId}".`);

  switch (request.action) {
    case "approve":
      requireState(s, DECIDABLE);
      return [event(s, "approved", "you", now, { verdict: plainVerdict(s.item.suggestion.verdict), reason: request.note || undefined })];
    case "approve_as":
      requireState(s, DECIDABLE);
      return [
        event(s, "approved_as", "you", now, {
          verdict: request.verdict,
          warnReason: request.verdict === "WARN" ? request.warnReason : undefined,
          reason: request.reason,
        }),
      ];
    case "reject":
      requireState(s, DECIDABLE);
      return [event(s, "rejected", "you", now, { reason: request.reason })];
    case "reopen":
      requireState(s, REOPENABLE);
      return [event(s, "reopened", "you", now, { reason: request.reason })];
  }
}

/** Claude records that the rules now match an "approved as" decision. */
/**
 * Claude rebuilt the rules for a decision: an "approve as" verdict, or an approved suggestion whose
 * rule change made the approval stale. Not for a stale rejection: that needs the user again.
 */
export function markApplied(s: ItemStatus, note: string, now: Date = new Date()): DecisionEvent {
  if (!(s.state === "STALE" && s.decided)) requireState(s, ["WAITING_FOR_CLAUDE"]);
  return event(s, "applied", "claude", now, { reason: note });
}

function plainVerdict(v: SuggestedVerdict): DecidedVerdict | undefined {
  return v === "NOT_CHECKED" ? undefined : v;
}

const STATE_WORDS: Record<ItemState, string> = {
  NEEDS_REVIEW: "still waiting for review",
  STALE: "waiting for review again",
  WAITING_FOR_CLAUDE: "approved and waiting for Claude to apply it",
  APPROVED: "already approved",
  REJECTED: "already rejected",
};

function requireState(s: ItemStatus, allowed: ItemState[]): void {
  if (!allowed.includes(s.state)) {
    throw new DecisionError(`"${s.item.subject}" (${s.item.market}) is ${STATE_WORDS[s.state]}, so that can't be done. Refresh the page.`);
  }
}

// ---------- what the checker does with unconfirmed rules ----------

export interface PendingRule {
  itemId: string;
  state: Exclude<ItemState, "APPROVED">;
  scope: DecisionItem["scope"];
  /** The verdict that will apply once confirmed (the suggestion, or the user's choice). */
  proposed: SuggestedVerdict;
}

/** Card id → the unconfirmed decision covering it. Empty map = every rule confirmed. */
export type ReviewOverlay = Map<string, PendingRule>;

export function buildReviewOverlay(statuses: ItemStatus[]): ReviewOverlay {
  const overlay: ReviewOverlay = new Map();
  const pending = statuses.filter(
    (s) => s.state !== "APPROVED" && !(s.state === "REJECTED" && s.resolution !== "OPEN")
  );
  // Rejected items first, so a pending fix for the same rules takes precedence.
  pending.sort((a, b) => Number(b.state === "REJECTED") - Number(a.state === "REJECTED"));
  for (const s of pending) {
    for (const id of s.item.cardIds) {
      overlay.set(id, {
        itemId: s.item.id,
        state: s.state as PendingRule["state"],
        scope: s.item.scope,
        proposed: s.decided?.verdict ?? s.item.suggestion.verdict,
      });
    }
  }
  return overlay;
}

/** The overlay from the files on disk, for the live checker. */
export function loadReviewOverlay(dir: string = DECISIONS_DIR): ReviewOverlay {
  return buildReviewOverlay(computeStatuses(loadDecisions(dir)));
}
