import { z } from "zod";
import { MarketSchema, WarnReasonSchema } from "@/lib/schemas/compliance";

/**
 * The decisions page (approved 2026-12-18) holds only NEEDS REVIEW questions. Each one
 * carries a suggested verdict; the user approves it, approves a different verdict, or
 * rejects it with a reason. Questions live in data/decisions/items/<batch>.json (written by
 * scripts); every decision is one line appended to data/decisions/log.jsonl (never edited).
 */

export const DecidedVerdictSchema = z.enum(["PASS", "WARN", "FAIL"]);
/** NOT_CHECKED: stop checking this and list it under "Not checked for this market". */
export const SuggestedVerdictSchema = z.enum(["PASS", "WARN", "FAIL", "NOT_CHECKED"]);

/**
 * Which findings of the item's rules are unconfirmed while it is pending.
 * WHOLE_RULE: every finding of the rules. CONDITIONS_BELOW_NEAR_LIMIT: only the
 * "within the limit, but has other conditions" finding below 80% of the cap.
 */
export const ItemScopeSchema = z.enum(["WHOLE_RULE", "CONDITIONS_BELOW_NEAR_LIMIT"]);

export const LawQuoteSchema = z.object({
  /** The official wording, in its own language. */
  quote: z.string().trim().min(1),
  /** Plain-English version when the quote isn't in English. */
  english: z.string().trim().min(1).optional(),
  citation: z.string().trim().min(1),
  url: z.string().url().optional(),
});

export const DecisionItemSchema = z
  .object({
    id: z.string().regex(/^[a-z0-9-]+$/),
    market: MarketSchema,
    /** What the question is about, e.g. "Zinc Oxide" or "Ingredients with label warnings". */
    subject: z.string().trim().min(1),
    /** The question in everyday words. */
    question: z.string().trim().min(1),
    lawSays: z.array(LawQuoteSchema).min(1),
    suggestion: z.object({
      verdict: SuggestedVerdictSchema,
      warnReason: WarnReasonSchema.optional(),
      /** Why this is the suggestion, in one or two plain sentences. */
      because: z.string().trim().min(1),
      /** The exact message users of the checker will see. */
      userMessage: z.string().trim().min(1),
    }),
    /** What changes in the checker if approved, in one line. */
    ifApproved: z.string().trim().min(1),
    /** A sample product and the result it gets if approved. */
    example: z.object({ product: z.string().trim().min(1), result: z.string().trim().min(1) }),
    /** Rule cards this question decides (folded under "Changes N rules"). */
    cardIds: z.array(z.string().min(1)).default([]),
    scope: ItemScopeSchema.default("WHOLE_RULE"),
    /** Set when this item is the fix for a rejected item. */
    replaces: z.string().optional(),
    createdAt: z.string().datetime({ offset: true }),
  })
  .refine((i) => i.suggestion.verdict !== "WARN" || i.suggestion.warnReason, {
    message: "A WARN suggestion needs a WARN reason",
  });

export const DecisionBatchSchema = z.object({
  batch: z.string().regex(/^[a-z0-9-]+$/),
  title: z.string().trim().min(1),
  items: z.array(DecisionItemSchema),
});

export const DecisionActionSchema = z.enum([
  "approved",
  "approved_as",
  "rejected",
  "reopened",
  /** Claude rebuilt the rules to match an "approved as" decision. */
  "applied",
]);

export const DecisionEventSchema = z.object({
  at: z.string().datetime({ offset: true }),
  itemId: z.string(),
  action: DecisionActionSchema,
  by: z.enum(["you", "claude"]),
  verdict: DecidedVerdictSchema.optional(),
  warnReason: WarnReasonSchema.optional(),
  reason: z.string().optional(),
  /** Hash of the question and its rules when the event was recorded. */
  fingerprint: z.string(),
  itemHash: z.string(),
  cardHashes: z.record(z.string()),
});

/** What the page sends. Reject, approve-as and reopen need a reason. */
export const DecisionRequestSchema = z
  .discriminatedUnion("action", [
  z.object({ action: z.literal("approve"), itemId: z.string(), note: z.string().trim().optional() }),
  z.object({
    action: z.literal("approve_as"),
    itemId: z.string(),
    verdict: DecidedVerdictSchema,
    warnReason: WarnReasonSchema.optional(),
    reason: z.string().trim().min(1, "Say why you chose a different verdict"),
  }),
  z.object({
    action: z.literal("reject"),
    itemId: z.string(),
    reason: z.string().trim().min(1, "A rejection needs a reason"),
  }),
  z.object({
    action: z.literal("reopen"),
    itemId: z.string(),
    reason: z.string().trim().min(1, "Say why you are reopening it"),
  }),
  z.object({ action: z.literal("approve_batch"), batch: z.string(), note: z.string().trim().optional() }),
  ])
  .refine((r) => r.action !== "approve_as" || r.verdict !== "WARN" || r.warnReason, {
    message: "Pick a WARN reason",
  });

export type DecisionItem = z.infer<typeof DecisionItemSchema>;
export type DecisionBatch = z.infer<typeof DecisionBatchSchema>;
export type DecisionEvent = z.infer<typeof DecisionEventSchema>;
export type DecisionRequest = z.infer<typeof DecisionRequestSchema>;
export type DecidedVerdict = z.infer<typeof DecidedVerdictSchema>;
export type SuggestedVerdict = z.infer<typeof SuggestedVerdictSchema>;
