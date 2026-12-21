import { z } from "zod";
import { MARKET_IDS, MARKETS, type MarketId } from "@/lib/markets/registry";

/** Every known market id, active or planned (used by rule cards). */
export const MarketSchema = z.enum(MARKET_IDS);

/** Markets a product can be checked against: only those with verified rule data. */
export const ActiveMarketSchema = MarketSchema.refine(
  (id: MarketId) => MARKETS[id].status === "ACTIVE",
  { message: "This market has no verified rule data yet" }
);

/** Whether a product stays on the skin or is washed off; many limits depend on it. */
export const ProductTypeSchema = z.enum(["LEAVE_ON", "RINSE_OFF"]);

/**
 * What kind of product this is. Many restrictions only authorise an ingredient in
 * certain fields of use (e.g. hair dyes, oral hygiene, artificial nail systems).
 */
export const ProductCategorySchema = z.enum([
  "SKIN_CARE",
  "MAKEUP",
  "EYE_PRODUCT",
  "LIP_PRODUCT",
  "HAIR_CARE",
  "HAIR_DYE_OXIDATIVE",
  "HAIR_DYE_NON_OXIDATIVE",
  "HAIR_WAVING_STRAIGHTENING",
  "DEPILATORY",
  "NAIL_PRODUCT",
  "ARTIFICIAL_NAIL_SYSTEM",
  "ORAL_HYGIENE",
  "DEODORANT_ANTIPERSPIRANT",
  "BATH",
  "SUNSCREEN",
  "FRAGRANCE",
  "OTHER",
]);

/** Human-readable names for product categories (UI and finding messages). */
export const PRODUCT_CATEGORY_LABELS: Record<z.infer<typeof ProductCategorySchema>, string> = {
  SKIN_CARE: "Skin care",
  MAKEUP: "Makeup (face)",
  EYE_PRODUCT: "Eye products",
  LIP_PRODUCT: "Lip products",
  HAIR_CARE: "Hair care (shampoo, conditioner, styling)",
  HAIR_DYE_OXIDATIVE: "Oxidative hair dye",
  HAIR_DYE_NON_OXIDATIVE: "Non-oxidative hair dye",
  HAIR_WAVING_STRAIGHTENING: "Hair waving / straightening",
  DEPILATORY: "Depilatories",
  NAIL_PRODUCT: "Nail products",
  ARTIFICIAL_NAIL_SYSTEM: "Artificial nail systems",
  ORAL_HYGIENE: "Oral hygiene (toothpaste, mouthwash)",
  DEODORANT_ANTIPERSPIRANT: "Deodorants / antiperspirants",
  BATH: "Bath products",
  SUNSCREEN: "Sunscreen",
  FRAGRANCE: "Fragrance",
  OTHER: "Other",
};

/**
 * Overall compliance verdict for a cosmetic product submission. Users only ever see these
 * three; a rule still under review on the decisions page shows as WARN "Not yet verified".
 */
export const VerdictStatusSchema = z.enum(["PASS", "WARN", "FAIL"]);

/** Severity level for an individual compliance finding. */
export const FindingSeveritySchema = z.enum(["INFO", "WARNING", "CRITICAL"]);

/** Why a finding is a WARN. Every rule-based WARN carries one (approved 2026-12-18). */
export const WarnReasonSchema = z.enum([
  "UPCOMING_RULE",
  "SOFTENED_CLAIM",
  "BANNED_WITH_EXCEPTION",
  "NEEDS_REGISTRATION",
  "CATEGORY_MISSING",
  "CONDITIONS_OF_USE",
  "PERCENT_MISSING",
  "NEAR_LIMIT",
  "UNLISTED",
  /** The rule is still under review on the decisions page. */
  "NOT_YET_VERIFIED",
  /** The market requires a certificate (e.g. halal) and none was entered. */
  "CERT_MISSING",
  /** The certificate entered has passed its expiry date. */
  "CERT_EXPIRED",
]);

/** Plain-English labels shown next to a WARN. */
export const WARN_REASON_LABELS: Record<z.infer<typeof WarnReasonSchema>, string> = {
  UPCOMING_RULE: "Upcoming rule",
  SOFTENED_CLAIM: "Softened claim",
  BANNED_WITH_EXCEPTION: "Banned with exception",
  NEEDS_REGISTRATION: "Needs registration",
  CATEGORY_MISSING: "Product category missing",
  CONDITIONS_OF_USE: "Conditions of use",
  PERCENT_MISSING: "% missing",
  NEAR_LIMIT: "Near limit",
  UNLISTED: "Not in rule set",
  NOT_YET_VERIFIED: "Not yet verified",
  CERT_MISSING: "Certificate missing",
  CERT_EXPIRED: "Certificate expired",
};

/** A concentration at or above this share of its limit is "near the limit" (WARN). 80% since 2026-12-18 (was 70%). */
export const NEAR_LIMIT_SHARE = 0.8;

/** One ingredient with an optional concentration (percent w/w). */
export const IngredientSchema = z.object({
  name: z.string().trim().min(1),
  concentrationPct: z.number().min(0).max(100).optional(),
});

/** Accepts "Glycerin" or { name: "Glycerin", concentrationPct: 5 }. */
const IngredientInputSchema = z.union([
  z
    .string()
    .trim()
    .min(1)
    .transform((name) => ({ name })),
  IngredientSchema,
]);

/** Kinds of certificate a user can enter. Only halal for now. */
export const CertificateTypeSchema = z.enum(["HALAL"]);

export const CERTIFICATE_TYPE_LABELS: Record<z.infer<typeof CertificateTypeSchema>, string> = {
  HALAL: "Halal",
};

/** A certificate the product holds, as the user enters it. The checker does not verify it with the issuer. */
export const CertificateSchema = z.object({
  type: CertificateTypeSchema,
  issuer: z.string().trim().min(1),
  number: z.string().trim().min(1).optional(),
  /** Expiry date, YYYY-MM-DD. */
  validUntil: z
    .string()
    .regex(/^\d{4}-\d{2}-\d{2}$/, "Use YYYY-MM-DD")
    .optional(),
});

/** Input contract: what a user or API caller submits for a compliance check. */
export const ComplianceCheckInputSchema = z.object({
  productName: z.string().trim().min(1),
  market: ActiveMarketSchema,
  productType: ProductTypeSchema.optional(),
  productCategory: ProductCategorySchema.optional(),
  ingredients: z.array(IngredientInputSchema).min(1),
  claims: z.array(z.string().trim().min(1)).default([]),
  certificates: z.array(CertificateSchema).optional(),
});

/** Same input with any known market; for evals of markets that aren't live yet. */
export const ComplianceCheckAnyMarketSchema = ComplianceCheckInputSchema.extend({
  market: MarketSchema,
});

/** Single compliance issue or note tied to a specific ingredient or claim. */
export const ComplianceFindingSchema = z.object({
  severity: FindingSeveritySchema,
  /** Set on WARN findings: which kind of warning it is. */
  warnReason: WarnReasonSchema.optional(),
  target: z.string().trim().min(1),
  message: z.string().trim().min(1),
  citation: z.string().trim().min(1),
  /** Claim rules: the official source's own words, verbatim (the card's sourceQuotes). */
  officialQuotes: z.array(z.string().trim().min(1)).optional(),
});

/** Output contract: the structured JSON verdict the evaluator must return. */
export const ComplianceVerdictSchema = z.object({
  status: VerdictStatusSchema,
  summary: z.string().trim().min(1),
  findings: z.array(ComplianceFindingSchema),
  /** Market requirements this checker does not evaluate. */
  notCovered: z.array(z.string()).default([]),
});

export type Market = MarketId;
export type ProductType = z.infer<typeof ProductTypeSchema>;
export type ProductCategory = z.infer<typeof ProductCategorySchema>;
export type Ingredient = z.infer<typeof IngredientSchema>;
export type VerdictStatus = z.infer<typeof VerdictStatusSchema>;
export type FindingSeverity = z.infer<typeof FindingSeveritySchema>;
export type WarnReason = z.infer<typeof WarnReasonSchema>;
export type ComplianceCheckInput = z.infer<typeof ComplianceCheckInputSchema>;
export type Certificate = z.infer<typeof CertificateSchema>;
export type CertificateType = z.infer<typeof CertificateTypeSchema>;
/** What callers may send: ingredients as strings or objects, claims optional. */
export type ComplianceCheckRequest = z.input<typeof ComplianceCheckInputSchema>;
export type ComplianceFinding = z.infer<typeof ComplianceFindingSchema>;
export type ComplianceVerdict = z.infer<typeof ComplianceVerdictSchema>;
