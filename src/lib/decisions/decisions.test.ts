import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { MARKETS } from "@/lib/markets/registry";
import { DecisionRequestSchema, type DecisionBatch, type DecisionItem } from "./schema";
import {
  appendEvents,
  buildReviewOverlay,
  cardsByIdMap,
  computeStatuses,
  decide,
  DecisionError,
  loadDecisions,
  markApplied,
  type ItemStatus,
} from "./store";

// ---------- the real decision files ----------

describe("Decisions: the saved questions and log", () => {
  const data = loadDecisions();
  const cards = cardsByIdMap();
  const statuses = computeStatuses(data, cards);

  it("every question names rules that exist", () => {
    const missing = data.batches.flatMap((b) => b.items.flatMap((i) => i.cardIds.filter((id) => !cards.has(id))));
    expect(missing).toEqual([]);
  });

  it("every quote under 'What the law says' is in one of the question's rules", () => {
    const unsourced = data.batches.flatMap((b) =>
      b.items.flatMap((i) =>
        i.lawSays
          .filter((q) =>
            !i.cardIds.some((id) => {
              const c = cards.get(id)!;
              return c.text.includes(q.quote) || c.sourceQuotes.some((s) => s.includes(q.quote));
            })
          )
          .map((q) => `${i.id}: ${q.quote.slice(0, 40)}`)
      )
    );
    expect(unsourced).toEqual([]);
  });

  it("every logged decision belongs to a question that still exists", () => {
    const ids = new Set(statuses.map((s) => s.item.id));
    expect(data.events.filter((e) => !ids.has(e.itemId)).map((e) => e.itemId)).toEqual([]);
  });

  it("launch gate: every ACTIVE market has a launch time, and nothing raised before it is still open", () => {
    const open = (s: ItemStatus) =>
      s.state !== "APPROVED" && !(s.state === "REJECTED" && s.resolution !== "OPEN");
    for (const m of Object.values(MARKETS).filter((x) => x.status === "ACTIVE")) {
      expect(m.launchedAt, `${m.id} needs launchedAt`).toBeTruthy();
      const blocking = statuses.filter(
        (s) => s.item.market === m.id && open(s) && Date.parse(s.item.createdAt) < Date.parse(m.launchedAt!)
      );
      expect(blocking.map((s) => s.item.id), `${m.id} went live with undecided questions`).toEqual([]);
    }
  });
});

// ---------- how decisions move between tabs (temporary folder) ----------

const NOW = "2026-12-18T20:00:00.000Z";
const tmpDirs: string[] = [];
afterEach(() => tmpDirs.splice(0).forEach((d) => fs.rmSync(d, { recursive: true, force: true })));

function item(id: string, extra: Partial<DecisionItem> = {}): DecisionItem {
  return {
    id,
    market: "TW_TFDA",
    subject: `Subject ${id}`,
    question: "Should this fail?",
    lawSays: [{ quote: "q", citation: "Taiwan TFDA Prohibited List/6" }],
    suggestion: { verdict: "FAIL", because: "b", userMessage: "u" },
    ifApproved: "i",
    example: { product: "p", result: "FAIL" },
    cardIds: ["tw-prohibited-6"],
    scope: "WHOLE_RULE",
    createdAt: NOW,
    ...extra,
  };
}

function folder(items: DecisionItem[]): string {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "decisions-"));
  tmpDirs.push(dir);
  fs.mkdirSync(path.join(dir, "items"));
  const batch: DecisionBatch = { batch: "test", title: "Test batch", items };
  fs.writeFileSync(path.join(dir, "items", "test.json"), JSON.stringify(batch));
  return dir;
}

const cards = cardsByIdMap();
function state(dir: string, cardMap = cards) {
  return computeStatuses(loadDecisions(dir), cardMap);
}
function one(dir: string, id = "a", cardMap = cards): ItemStatus {
  return state(dir, cardMap).find((s) => s.item.id === id)!;
}
function act(dir: string, request: unknown) {
  appendEvents(decide(DecisionRequestSchema.parse(request), state(dir)), dir);
}

describe("Decisions: states", () => {
  it("a new question needs review; approving it applies the suggestion", () => {
    const dir = folder([item("a")]);
    expect(one(dir).state).toBe("NEEDS_REVIEW");
    act(dir, { action: "approve", itemId: "a" });
    expect(one(dir).state).toBe("APPROVED");
    expect(one(dir).decided).toMatchObject({ verdict: "FAIL", asSuggested: true });
  });

  it("an approval goes stale when a rule it covers changes, and says which rule", () => {
    const dir = folder([item("a")]);
    act(dir, { action: "approve", itemId: "a" });
    const changed = new Map(cards);
    changed.set("tw-prohibited-6", { ...cards.get("tw-prohibited-6")!, text: "Reworded by an amendment." });
    const s = one(dir, "a", changed);
    expect(s.state).toBe("STALE");
    expect(s.changes?.cardsChanged).toEqual(["tw-prohibited-6"]);
  });

  it("approve-as waits for Claude to rebuild the rules, then counts as approved", () => {
    const dir = folder([item("a")]);
    act(dir, { action: "approve_as", itemId: "a", verdict: "WARN", warnReason: "BANNED_WITH_EXCEPTION", reason: "Has a carve-out" });
    expect(one(dir).state).toBe("WAITING_FOR_CLAUDE");
    expect(one(dir).decided).toMatchObject({ verdict: "WARN", asSuggested: false });
    appendEvents([markApplied(one(dir), "rebuilt the card")], dir);
    expect(one(dir).state).toBe("APPROVED");
  });

  it("a rejection stays open until its fix is approved, then shows Replaced or Dropped", () => {
    const dir = folder([item("a"), item("b", { replaces: "a" }), item("c"), item("d", { replaces: "c", suggestion: { verdict: "NOT_CHECKED", because: "b", userMessage: "u" } })]);
    act(dir, { action: "reject", itemId: "a", reason: "Wrong reading" });
    act(dir, { action: "reject", itemId: "c", reason: "Don't cover this" });
    expect(one(dir, "a")).toMatchObject({ state: "REJECTED", resolution: "OPEN", replacedBy: "b" });
    act(dir, { action: "approve", itemId: "b" });
    act(dir, { action: "approve", itemId: "d" });
    expect(one(dir, "a")).toMatchObject({ state: "REJECTED", resolution: "REPLACED", replacedBy: "b" });
    expect(one(dir, "c")).toMatchObject({ state: "REJECTED", resolution: "DROPPED" });
  });

  it("reopening sends a decision back to Needs review and keeps the history", () => {
    const dir = folder([item("a")]);
    act(dir, { action: "approve", itemId: "a" });
    act(dir, { action: "reopen", itemId: "a", reason: "Second thoughts" });
    expect(one(dir).state).toBe("NEEDS_REVIEW");
    expect(one(dir).events.map((e) => e.action)).toEqual(["approved", "reopened"]);
  });

  it("refuses actions that don't fit the state, and reasons are required", () => {
    const dir = folder([item("a")]);
    expect(() => act(dir, { action: "reopen", itemId: "a", reason: "x" })).toThrow(DecisionError);
    expect(DecisionRequestSchema.safeParse({ action: "reject", itemId: "a", reason: " " }).success).toBe(false);
    expect(DecisionRequestSchema.safeParse({ action: "approve_as", itemId: "a", verdict: "FAIL", reason: "" }).success).toBe(false);
    expect(DecisionRequestSchema.safeParse({ action: "approve_as", itemId: "a", verdict: "WARN", reason: "x" }).success).toBe(false);
  });

  it("approve-all logs one approval per open question in the batch", () => {
    const dir = folder([item("a"), item("b")]);
    act(dir, { action: "approve_batch", batch: "test", note: "all fine" });
    expect(state(dir).map((s) => s.state)).toEqual(["APPROVED", "APPROVED"]);
    expect(loadDecisions(dir).events).toHaveLength(2);
    expect(() => act(dir, { action: "approve_batch", batch: "test" })).toThrow(DecisionError);
  });
});

// ---------- what users of the checker see ----------

describe("Decisions: the checker shows unconfirmed rules as NEEDS REVIEW", () => {
  const taiwan = (ingredients: { name: string; concentrationPct?: number }[]) => ({
    productName: "Test",
    market: "TW_TFDA" as const,
    productType: "LEAVE_ON" as const,
    productCategory: "SKIN_CARE" as const,
    ingredients,
  });

  it("a pending ban shows NEEDS REVIEW instead of FAIL, with the proposal", async () => {
    // Boric acid is on the prohibited list (#6) and the restricted list (#62): both under review.
    const dir = folder([item("a", { cardIds: ["tw-prohibited-6", "tw-restricted-2024-62"] })]);
    const overlay = buildReviewOverlay(state(dir));
    const v = await evaluateCompliance(taiwan([{ name: "Boric Acid" }, { name: "Glycerin" }]), { reviewOverlay: overlay });
    expect(v.status).toBe("NEEDS_REVIEW");
    const f = v.findings.find((x) => x.citation === "Taiwan TFDA Prohibited List/6")!;
    expect(f.severity).toBe("REVIEW");
    expect(f.message).toContain("proposed: FAIL");
  });

  it("once approved, the rule applies normally", async () => {
    const dir = folder([item("a")]);
    act(dir, { action: "approve", itemId: "a" });
    const v = await evaluateCompliance(taiwan([{ name: "Boric Acid" }]), { reviewOverlay: buildReviewOverlay(state(dir)) });
    expect(v.status).toBe("FAIL");
  });

  it("a confirmed FAIL elsewhere in the product still makes it FAIL", async () => {
    const dir = folder([item("a", { cardIds: ["tw-restricted-2024-15"] })]);
    const v = await evaluateCompliance(taiwan([{ name: "Boric Acid" }, { name: "Camphor", concentrationPct: 1 }]), {
      reviewOverlay: buildReviewOverlay(state(dir)),
    });
    expect(v.status).toBe("FAIL");
    expect(v.findings.find((x) => x.target === "Camphor")?.severity).toBe("REVIEW");
  });

  it("a rejected rule says it is being reworked and doesn't repeat the rejected reading", async () => {
    const dir = folder([item("a")]);
    act(dir, { action: "reject", itemId: "a", reason: "no" });
    const v = await evaluateCompliance(taiwan([{ name: "Boric Acid" }]), { reviewOverlay: buildReviewOverlay(state(dir)) });
    const f = v.findings.find((x) => x.target === "Boric Acid")!;
    expect(f.severity).toBe("REVIEW");
    expect(f.message).toContain("being reworked");
    expect(f.message).not.toContain("proposed");
  });

  it("near-limit-conditions scope: only the below-70% 'other rules' finding waits for review", async () => {
    const dir = folder([item("a", { cardIds: ["tw-restricted-2024-15"], scope: "CONDITIONS_BELOW_NEAR_LIMIT", suggestion: { verdict: "WARN", warnReason: "CONDITIONS_OF_USE", because: "b", userMessage: "u" } })]);
    const overlay = buildReviewOverlay(state(dir));
    const camphor = async (pct: number) =>
      (await evaluateCompliance(taiwan([{ name: "Camphor", concentrationPct: pct }]), { reviewOverlay: overlay })).findings.find(
        (f) => f.target === "Camphor"
      )!;
    expect((await camphor(1)).severity).toBe("REVIEW"); // 33% of the 3% cap, has a label warning
    expect(await camphor(2.5)).toMatchObject({ severity: "WARNING", warnReason: "NEAR_LIMIT" }); // 83%
    expect((await camphor(4)).severity).toBe("CRITICAL"); // over the cap
    const confirmed = await evaluateCompliance(taiwan([{ name: "Camphor", concentrationPct: 1 }]));
    expect(confirmed.findings.find((f) => f.target === "Camphor")).toMatchObject({ warnReason: "CONDITIONS_OF_USE" });
  });
});
