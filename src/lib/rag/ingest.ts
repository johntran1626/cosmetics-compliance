import { z } from "zod";
import {
  MarketSchema,
  ProductCategorySchema,
  ProductTypeSchema,
} from "@/lib/schemas/compliance";
import aseanAnnexII from "../../../data/rules/asean/annex-ii.json";
import aseanAnnexIII from "../../../data/rules/asean/annex-iii.json";
import aseanAnnexIV from "../../../data/rules/asean/annex-iv.json";
import aseanAnnexVI from "../../../data/rules/asean/annex-vi.json";
import aseanAnnexVII from "../../../data/rules/asean/annex-vii.json";
import aseanCuratedAliases from "../../../data/rules/asean/curated-aliases.json";
import aseanClaims from "../../../data/rules/asean/claims.json";
import aseanDiseaseClaims from "../../../data/rules/asean/disease-claims.json";
import euDiseaseClaims from "../../../data/rules/eu/disease-claims.json";
import turkeyDiseaseClaims from "../../../data/rules/turkey/disease-claims.json";
import saudiDiseaseClaims from "../../../data/rules/saudi/disease-claims.json";
import indiaDiseaseClaims from "../../../data/rules/india/disease-claims.json";
import indonesiaOverlay from "../../../data/rules/indonesia/overlay.json";
import aseanMemberExceptions from "../../../data/rules/asean/member-exceptions.json";
import chinaIecic from "../../../data/rules/china/iecic.json";
import chinaStscTable1 from "../../../data/rules/china/stsc-table-1.json";
import chinaStscTable2 from "../../../data/rules/china/stsc-table-2.json";
import chinaStscTables3to7 from "../../../data/rules/china/stsc-tables-3-7.json";
import chinaClaims from "../../../data/rules/china/claims.json";
import japanStandards from "../../../data/rules/japan/standards.json";
import japanTarColors from "../../../data/rules/japan/tar-colors.json";
import japanClaims from "../../../data/rules/japan/claims.json";
import koreaAnnex1 from "../../../data/rules/korea/annex-1.json";
import koreaAnnex2 from "../../../data/rules/korea/annex-2.json";
import koreaColorants from "../../../data/rules/korea/colorants.json";
import koreaClaims from "../../../data/rules/korea/claims.json";
import taiwanProhibited from "../../../data/rules/taiwan/prohibited.json";
import taiwanRestricted from "../../../data/rules/taiwan/restricted.json";
import taiwanPreservatives from "../../../data/rules/taiwan/preservatives.json";
import taiwanSunscreens from "../../../data/rules/taiwan/sunscreens.json";
import taiwanColorants from "../../../data/rules/taiwan/colorants.json";
import taiwanClaims from "../../../data/rules/taiwan/claims.json";
import euAnnexII from "../../../data/rules/eu/annex-ii.json";
import euAnnexIII from "../../../data/rules/eu/annex-iii.json";
import euAnnexIV from "../../../data/rules/eu/annex-iv.json";
import euAnnexV from "../../../data/rules/eu/annex-v.json";
import euAnnexVI from "../../../data/rules/eu/annex-vi.json";
import usProhibitedRestricted from "../../../data/rules/us/cfr-prohibited-restricted.json";
import usColorAdditives from "../../../data/rules/us/color-additives.json";
import indiaRules from "../../../data/rules/india/rules-2020.json";
import indiaIs4707Part1 from "../../../data/rules/india/is4707-part1-colourants.json";
import indiaIs4707Part2A from "../../../data/rules/india/is4707-part2-annex-a-prohibited.json";
import indiaIs4707Part2B from "../../../data/rules/india/is4707-part2-annex-b-restricted.json";
import indiaIs4707Part3 from "../../../data/rules/india/is4707-part3-preservatives.json";
import indiaIs4707Part4 from "../../../data/rules/india/is4707-part4-uv-filters.json";
import chinaCuratedAliases from "../../../data/rules/china/curated-aliases.json";
import euCuratedAliases from "../../../data/rules/eu/curated-aliases.json";
import japanCuratedAliases from "../../../data/rules/japan/curated-aliases.json";
import koreaCuratedAliases from "../../../data/rules/korea/curated-aliases.json";
import taiwanCuratedAliases from "../../../data/rules/taiwan/curated-aliases.json";
import indiaCuratedAliases from "../../../data/rules/india/curated-aliases.json";
import usCuratedAliases from "../../../data/rules/us/curated-aliases.json";
import turkeyAnnexII from "../../../data/rules/turkey/annex-ii.json";
import turkeyAnnexIII from "../../../data/rules/turkey/annex-iii.json";
import turkeyAnnexIV from "../../../data/rules/turkey/annex-iv.json";
import turkeyAnnexV from "../../../data/rules/turkey/annex-v.json";
import turkeyAnnexVI from "../../../data/rules/turkey/annex-vi.json";
import turkeyCuratedAliases from "../../../data/rules/turkey/curated-aliases.json";
import vietnamOverlay from "../../../data/rules/vietnam/overlay.json";
import vietnamCuratedAliases from "../../../data/rules/vietnam/curated-aliases.json";
import thailandOverlay from "../../../data/rules/thailand/overlay.json";
import thailandCuratedAliases from "../../../data/rules/thailand/curated-aliases.json";
import philippinesOverlay from "../../../data/rules/philippines/overlay.json";
import philippinesCuratedAliases from "../../../data/rules/philippines/curated-aliases.json";
import saudiRules from "../../../data/rules/saudi/rules.json";
import saudiCuratedAliases from "../../../data/rules/saudi/curated-aliases.json";
import uaeRules from "../../../data/rules/uae/rules.json";
import uaeCuratedAliases from "../../../data/rules/uae/curated-aliases.json";

/** Whether a rule applies to an INCI ingredient or a marketing claim. */
export const RuleKindSchema = z.enum(["INGREDIENT", "CLAIM"]);

/**
 * Regulatory standing of the target ingredient or claim.
 * RECLASSIFIES: allowed only if the product is registered in another category
 * (e.g. quasi-drug in Japan, special cosmetic in China, functional cosmetic in Korea).
 */
export const RuleStatusSchema = z.enum([
  "BANNED",
  "RESTRICTED",
  "ALLOWED",
  "RECLASSIFIES",
]);

/** A maximum concentration, optionally only for one product type. */
export const ConcentrationLimitSchema = z.object({
  appliesTo: ProductTypeSchema.optional(),
  /** The limit only applies in this product category (e.g. a UV-filter limit in sunscreens). */
  whenCategory: ProductCategorySchema.optional(),
  maxPct: z.number().min(0).max(100),
  /**
   * "Other products" limit: applies only when no category- or product-type-specific limit of the
   * same card matches (e.g. Korea: resorcinol 2.0% in oxidative hair dyes, 0.1% in other products).
   */
  otherwise: z.boolean().optional(),
});

/** A single self-contained regulatory Rule Card with sticky-note metadata. */
export const RegulatoryRuleCardSchema = z
  .object({
    id: z.string().trim().min(1),
    markets: z.array(MarketSchema).min(1),
    kind: RuleKindSchema,
    target: z.string().trim().min(1),
    /** Other names for the same ingredient or claim (synonyms, local-language names). */
    aliases: z.array(z.string().trim().min(1)).default([]),
    ruleStatus: RuleStatusSchema,
    limits: z.array(ConcentrationLimitSchema).default([]),
    /** Product categories the ingredient is authorised in; empty means not limited by category. */
    fields: z.array(ProductCategorySchema).default([]),
    /** Product categories the ingredient is expressly not allowed in (e.g. colorants barred from eye products). */
    excludedFields: z.array(ProductCategorySchema).default([]),
    /** Product types the ingredient is allowed in, when limited without a % (e.g. rinse-off only). */
    productTypes: z.array(ProductTypeSchema).default([]),
    /**
     * Claim cards only: case-insensitive regular expressions that identify the claim. When
     * present they are the only way the card matches (no word-overlap guessing).
     */
    claimPatterns: z
      .array(
        z.string().refine((p) => {
          try {
            new RegExp(p, "iu");
            return true;
          } catch {
            return false;
          }
        }, "invalid regular expression")
      )
      .default([]),
    /**
     * Ingredient cards only: regexes tested against the normalized ingredient name, for
     * entries that cover a whole genus or species (any part, extract or oil), e.g.
     * "(^|\\()aconitum\\b". Exact names still go in target/aliases.
     */
    namePatterns: z
      .array(
        z.string().refine((p) => {
          try {
            new RegExp(p, "iu");
            return true;
          } catch {
            return false;
          }
        }, "invalid regular expression")
      )
      .default([]),
    /**
     * Ids of inherited cards this card replaces for its own markets, e.g. an Indonesian rule
     * replacing the ASEAN ban it carves out. Other markets still get the inherited card.
     */
    overrides: z.array(z.string().trim().min(1)).default([]),
    /** Verbatim fragments of the official source text, checked by a provenance test. */
    sourceQuotes: z.array(z.string().trim().min(1)).default([]),
    reclassifiesAs: z.string().trim().min(1).optional(),
    /**
     * Claim cards only: softened wording ("helps", "may") does not lower FAIL to WARN. For
     * markets whose rule covers the effect however it is phrased (China: "not a cosmetic").
     */
    noSoftening: z.boolean().default(false),
    /**
     * The full official entry when a ban depends on a condition (e.g. "X, when used as
     * a fragrance ingredient"). Matching such a card gives WARN, not FAIL, until the
     * condition can be checked automatically.
     */
    condition: z.string().trim().min(1).optional(),
    citation: z.string().trim().min(1),
    text: z.string().trim().min(1),
    /** Provenance, so stale or unsourced cards can be found. */
    sourceUrl: z.string().url().optional(),
    effectiveDate: z.string().date().optional(),
    /**
     * The date a published revision replaces this card. From then on the card is no longer
     * retrieved; the replacing card (whose effectiveDate is the same day) applies instead.
     */
    supersededOn: z.string().date().optional(),
    lastVerified: z.string().date().optional(),
  })
  .refine((c) => c.ruleStatus !== "RECLASSIFIES" || c.reclassifiesAs, {
    message: "RECLASSIFIES cards must say what the product becomes",
  });

export type RuleKind = z.infer<typeof RuleKindSchema>;
export type RuleStatus = z.infer<typeof RuleStatusSchema>;
export type ConcentrationLimit = z.infer<typeof ConcentrationLimitSchema>;
export type RegulatoryRuleCard = z.infer<typeof RegulatoryRuleCardSchema>;
/** Raw card shape before defaults are applied (how cards are written in data files). */
export type RawRuleCard = z.input<typeof RegulatoryRuleCardSchema>;

/** Normalize ingredient or claim text so lookups ignore casing and extra spaces. */
export function normalizeTarget(value: string): string {
  return value.normalize("NFKC").trim().toLowerCase().replace(/\s+/g, " ");
}

/** Validate and normalize any batch of raw regulatory rule cards before indexing. */
/**
 * The substance a group entry names first: "Mercury and its compounds" -> "Mercury",
 * "Arsenic (ISO) and its compounds" -> "Arsenic", "Dinoseb, its salts and esters" -> "Dinoseb".
 * Undefined unless the name is such a group phrase with balanced brackets.
 */
export function groupBaseName(name: string): string | undefined {
  const m = name.match(/^(.+?)(?:\s*\((?:INN|INNM|ISO)\))?(?:,|\s+and)\s+its\s+(?:compounds|salts|esters|derivatives|isomers)\b/i);
  if (!m) return undefined;
  const base = (m[1] ?? "").trim();
  const balanced = (open: string, close: string) => base.split(open).length === base.split(close).length;
  if (base.length < 3 || !balanced("(", ")") || !balanced("[", "]") || /[;:]/.test(base)) return undefined;
  return base;
}

export function ingestRuleCards(rawCards: unknown[]): RegulatoryRuleCard[] {
  return rawCards.map((raw) => {
    const card = RegulatoryRuleCardSchema.parse(raw);
    const names = [card.target, ...card.aliases];
    // A group entry also matches the substance it names (the base name is printed in the entry itself).
    const bases =
      card.kind === "INGREDIENT"
        ? names.map(groupBaseName).filter((b): b is string => !!b && !names.some((n) => n.toLowerCase() === b.toLowerCase()))
        : [];
    return {
      ...card,
      target: normalizeTarget(card.target),
      aliases: [...new Set([...card.aliases, ...bases])].map(normalizeTarget),
    };
  });
}

/** Curated seed cards (originally the 5-card "One Thin Slice"; the EU ones now come from the full annexes). */
const RAW_SEED_CARDS: RawRuleCard[] = [
  // EU seed cards (hydroquinone II/1339, salicylic acid III/98) replaced 2026-12-18 by data/rules/eu (full annexes).
  // fda-titanium-dioxide-limit replaced 2026-12-18 by us-73-2575 (data/rules/us, same citation 21 CFR 73.2575).
  {
    id: "fda-cures-eczema-claim",
    markets: ["US_FDA"],
    kind: "CLAIM",
    target: "cures eczema",
    ruleStatus: "BANNED",
    citation: "FD&C Act § 201(g)(1)",
    text: "Claims to treat, cure, or prevent disease (such as 'cures eczema') classify a cosmetic as an unapproved new drug.",
  },
  {
    id: "global-glycerin-allowed",
    markets: ["US_FDA", "EU_1223"],
    kind: "INGREDIENT",
    target: "Glycerin",
    ruleStatus: "ALLOWED",
    citation: "CIR Safety Assessment / CosIng",
    text: "Glycerin is a widely permitted humectant with no concentration ban in US or EU cosmetics.",
  },
];

/** Return the validated 5-card One-Slice dataset ready for retrieval. */
export function loadSeedRuleCards(): RegulatoryRuleCard[] {
  return ingestRuleCards(RAW_SEED_CARDS);
}

/**
 * Rule data parsed from official sources by scripts/ (one JSON file per annex).
 * Regenerate with the matching script; never edit these files by hand.
 */
const PARSED_RULE_FILES: unknown[][] = [
  aseanDiseaseClaims,
  euDiseaseClaims,
  turkeyDiseaseClaims,
  saudiDiseaseClaims,
  indiaDiseaseClaims,
  aseanAnnexII,
  aseanAnnexIII,
  aseanAnnexIV,
  aseanAnnexVI,
  aseanAnnexVII,
  aseanClaims,
  chinaIecic,
  chinaStscTable1,
  chinaStscTable2,
  chinaStscTables3to7,
  chinaClaims,
  japanStandards,
  japanTarColors,
  japanClaims,
  koreaAnnex1,
  koreaAnnex2,
  koreaColorants,
  koreaClaims,
  taiwanProhibited,
  taiwanRestricted,
  taiwanPreservatives,
  taiwanSunscreens,
  taiwanColorants,
  taiwanClaims,
  euAnnexII,
  euAnnexIII,
  euAnnexIV,
  euAnnexV,
  euAnnexVI,
  usProhibitedRestricted,
  usColorAdditives,
  indiaRules,
  indiaIs4707Part1,
  indiaIs4707Part2A,
  indiaIs4707Part2B,
  indiaIs4707Part3,
  indiaIs4707Part4,
  turkeyAnnexII,
  turkeyAnnexIII,
  turkeyAnnexIV,
  turkeyAnnexV,
  turkeyAnnexVI,
  saudiRules,
  uaeRules,
];

/**
 * Hand-written national overlays: each card quotes its official source (sourceQuotes) and
 * names the inherited cards it replaces (overrides).
 */
const OVERLAY_RULE_FILES: unknown[][] = [
  indonesiaOverlay,
  aseanMemberExceptions,
  vietnamOverlay,
  thailandOverlay,
  philippinesOverlay,
];

/** Curated label (INCI) names keyed by card id; names only, never status or limits. */
export const CURATED_ALIAS_FILES: Record<string, unknown>[] = [
  aseanCuratedAliases,
  chinaCuratedAliases,
  euCuratedAliases,
  japanCuratedAliases,
  koreaCuratedAliases,
  taiwanCuratedAliases,
  indiaCuratedAliases,
  usCuratedAliases,
  turkeyCuratedAliases,
  vietnamCuratedAliases,
  thailandCuratedAliases,
  philippinesCuratedAliases,
  saudiCuratedAliases,
  uaeCuratedAliases,
];

/** Add curated aliases to their cards. An id that matches no card is an error, not a silent no-op. */
export function applyCuratedAliases(
  cards: RegulatoryRuleCard[],
  files: Record<string, unknown>[] = CURATED_ALIAS_FILES
): RegulatoryRuleCard[] {
  const extra = new Map<string, string[]>();
  for (const file of files) {
    for (const [id, names] of Object.entries(file)) {
      if (id.startsWith("_")) continue;
      extra.set(id, [...(extra.get(id) ?? []), ...z.array(z.string().trim().min(1)).parse(names)]);
    }
  }
  const known = new Set(cards.map((c) => c.id));
  const unknown = [...extra.keys()].filter((id) => !known.has(id));
  if (unknown.length > 0) {
    throw new Error(`Curated aliases for unknown rule cards: ${unknown.join(", ")}`);
  }
  return cards.map((card) => {
    const names = extra.get(card.id);
    if (!names) return card;
    const aliases = [...new Set([...card.aliases, ...names.map(normalizeTarget)])];
    return { ...card, aliases };
  });
}

let allCardsCache: RegulatoryRuleCard[] | undefined;

/** Every rule card (seed + parsed official data + curated names), validated once and cached. */
export function loadAllRuleCards(): RegulatoryRuleCard[] {
  allCardsCache ??= applyCuratedAliases(
    ingestRuleCards([...RAW_SEED_CARDS, ...PARSED_RULE_FILES.flat(), ...OVERLAY_RULE_FILES.flat()])
  );
  const known = new Set(allCardsCache.map((c) => c.id));
  const dangling = allCardsCache.flatMap((c) => c.overrides.filter((id) => !known.has(id)));
  if (dangling.length > 0) {
    allCardsCache = undefined;
    throw new Error(`Overrides name unknown rule cards: ${dangling.join(", ")}`);
  }
  return allCardsCache;
}
