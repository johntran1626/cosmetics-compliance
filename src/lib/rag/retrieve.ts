import {
  loadAllRuleCards,
  normalizeTarget,
  type RegulatoryRuleCard,
} from "@/lib/rag/ingest";
import { marketLineage } from "@/lib/markets/registry";
import type { ComplianceCheckInput, Ingredient } from "@/lib/schemas/compliance";

export interface RetrievedRule {
  card: RegulatoryRuleCard;
  matchedQuery: string;
  /** The submitted ingredient (with concentration) when the card is an ingredient rule. */
  ingredient?: Ingredient;
  score: number;
}

/** Tokenize normalized text into words for claim keyword matching (any script). */
function tokenize(text: string): string[] {
  return normalizeTarget(text)
    .split(/[^\p{L}\p{N}]+/u)
    .filter(Boolean);
}

/**
 * Ingredients match only on the exact normalized name or an alias, or on a card's own
 * anchored namePatterns (genus/species entries). Loose partial matches are unsafe at
 * scale: "Salicylic Acid" must never match a card for another acid.
 */
function ingredientMatches(name: string, card: RegulatoryRuleCard): boolean {
  const normalized = normalizeTarget(name);
  if (normalized === card.target || card.aliases.includes(normalized)) return true;
  // Genus/species entries (e.g. banned plants): anchored patterns written per card.
  return card.namePatterns.some((p) => new RegExp(p, "iu").test(normalized));
}

/** Below this, a word-overlap claim match is too weak to act on ("removes makeup" vs "removes scars"). */
const MIN_CLAIM_SCORE = 0.5;

/**
 * Claims are free text. Cards with claimPatterns match only on those patterns; older cards
 * match on containment or strong word overlap.
 */
function scoreClaim(claim: string, card: RegulatoryRuleCard): number {
  const normalizedClaim = normalizeTarget(claim);
  if (card.claimPatterns.length > 0) {
    return card.claimPatterns.some((p) => new RegExp(p, "iu").test(normalizedClaim)) ? 1.0 : 0;
  }
  let best = 0;
  for (const target of [card.target, ...card.aliases]) {
    if (normalizedClaim === target) return 1.0;
    if (normalizedClaim.includes(target) || target.includes(normalizedClaim)) {
      best = Math.max(best, 0.85);
      continue;
    }
    const claimTokens = new Set(tokenize(claim));
    const targetTokens = tokenize(target);
    if (targetTokens.length === 0) continue;
    const overlap = targetTokens.filter((t) => claimTokens.has(t)).length;
    if (overlap > 0) best = Math.max(best, (overlap / targetTokens.length) * 0.6);
  }
  return best;
}

/**
 * Retrieve the Rule Cards relevant to the submitted product: cards for its market
 * or any regional base it inherits from, matched against its ingredients and claims.
 */
export function retrieveRelevantRuleCards(
  input: ComplianceCheckInput,
  cards: RegulatoryRuleCard[] = loadAllRuleCards()
): RetrievedRule[] {
  // Metadata pre-filter: only rules for this market or its parents.
  const lineage = new Set(marketLineage(input.market));
  const inLineage = cards.filter((card) =>
    card.markets.some((m) => lineage.has(m))
  );
  // A national card replaces the inherited cards it names (e.g. an Indonesian exception to an ASEAN ban).
  const overridden = new Set(inLineage.flatMap((card) => card.overrides));
  // A card replaced by a revision that is now in force no longer applies.
  const today = new Date().toISOString().slice(0, 10);
  const marketCards = inLineage.filter(
    (card) => !overridden.has(card.id) && !(card.supersededOn && card.supersededOn <= today)
  );

  const results = new Map<string, RetrievedRule>();

  for (const card of marketCards) {
    if (card.kind === "INGREDIENT") {
      for (const ingredient of input.ingredients) {
        if (!ingredientMatches(ingredient.name, card)) continue;
        results.set(`${card.id}::${normalizeTarget(ingredient.name)}`, {
          card,
          matchedQuery: ingredient.name,
          ingredient,
          score: 1.0,
        });
      }
    } else {
      for (const claim of input.claims) {
        const score = scoreClaim(claim, card);
        if (score < MIN_CLAIM_SCORE) continue;
        const existing = results.get(card.id);
        if (!existing || score > existing.score) {
          results.set(card.id, { card, matchedQuery: claim, score });
        }
      }
    }
  }

  return Array.from(results.values()).sort((a, b) => b.score - a.score);
}
