import type { RegulatoryRuleCard } from "@/lib/rag/ingest";

/**
 * Wording that means a capped ingredient has rules besides its maximum % that the checker
 * cannot verify from an ingredient list: label warnings, "not in sprays", purity limits,
 * "not for children under 3" and similar. Used by the 70% near-limit rule: below 70% of the
 * cap such an ingredient is not a plain PASS (decisions item near-limit-conditions).
 */
const CONDITION_MARKERS: RegExp[] = [
  // ASEAN annex columns and China STSC columns, as written into the card text.
  /Label warnings?:/i,
  /Other limitations?:/i,
  /Other limits:/i,
  // Taiwan: 限制規定 (conditions), 亞硝胺 (nitrosamine limit), 應注意 (must take care), 應刊載 / 警語 (label wording).
  /限制規定|亞硝胺|應注意|應刊載|警語/,
  // National overlays (Indonesia, Laos) written in English.
  /\bLabel:/,
  /Not to be used/i,
];

/** Korea: segments after ";" that only restate the field of use or the colorant-lake note. */
const KOREA_FIELD_ONLY = /^\s*(기타\s?제품에(는)?\s?사용금지|its lakes|sodium, potassium)/;

export function hasExtraConditions(card: RegulatoryRuleCard): boolean {
  if (CONDITION_MARKERS.some((re) => re.test(card.text))) return true;
  if (card.markets.includes("KR_MFDS")) {
    const body = card.text.split(" (Korea")[0] ?? "";
    return body
      .split(";")
      .slice(1)
      .some((segment) => segment.trim().length > 0 && !KOREA_FIELD_ONLY.test(segment));
  }
  return false;
}
