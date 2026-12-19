/**
 * The rule contract: what every rule file of every market must satisfy (approved 2026-12-18).
 * Each market lists its rule files in src/lib/evals/contract/markets/<market>.ts.
 */

/**
 * Checks a market may still be working towards. STRUCTURE is never optional.
 * - QUOTES: every card has at least one sourceQuote, and each quote is in the market's saved sources.
 * - LIMIT_IN_QUOTE: every limit's maxPct appears, with its unit, in one of the card's own quotes
 *   (a 100% limit means "no cap" and is exempt).
 * - NAMES_IN_SOURCE: the target and every inline alias appear in the saved sources. Names that
 *   don't (derived or curated names) belong in the market's curated-aliases.json instead.
 */
export type GapCheck = "QUOTES" | "LIMIT_IN_QUOTE" | "NAMES_IN_SOURCE";

export interface RuleFileEntry {
  /** Rule file, relative to the repo root, e.g. "data/rules/eu/annex-ii.json". */
  file: string;
  /** Market ids a card may carry (every card's markets must be among these), e.g. ["EU_1223"]. */
  markets: string[];
  /** Saved source files or folders (relative to the repo root) the quotes and names come from. */
  sources: string[];
  /** Every card's citation starts with one of these. */
  citationPrefixes: string[];
  /**
   * Checks this file does not meet yet. A gap must be real: once the file passes a check, the
   * test fails until the gap is removed from this list.
   */
  gaps: GapCheck[];
  /**
   * Documented ways a name is printed differently in the source. A name passes NAMES_IN_SOURCE if
   * any rewrite of it is in the source. Each rule must say why (reviewed before merge), e.g.
   * { from: /^ci ?(\d{5})$/i, to: "$1", why: "Annex IV prints the CI number in its own column" }.
   */
  nameForms?: NameForm[];
  /**
   * For tables that print the unit only in the column heading (bare numbers in the cells): a card
   * whose quotes include this heading (verbatim) may state its limit as a bare number in another
   * quote, e.g. Japan "100g中の最大配合量(g)" or India Part 4 "Maximum Authorized Concentration, Percent".
   */
  limitUnitHeader?: { quote: string; why: string };
  /** Lines of the source to drop before matching (e.g. a page watermark). */
  dropLines?: RegExp;
  /**
   * Annotations printed inside entry names, removed from the source before matching names (not
   * quotes, which keep them) (e.g. India Annex A: "Dinoseb (CAS No. 88-85-7), its salts and esters"). Global regex.
   */
  dropSpans?: RegExp;
}

export interface MarketContract {
  market: string;
  entries: RuleFileEntry[];
  /** Curated label-name files for this market (names only, each must say how it was verified). */
  curatedAliasFiles: string[];
}

export interface NameForm {
  from: RegExp;
  to: string;
  why: string;
}
