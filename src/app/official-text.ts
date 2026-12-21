import type { ComplianceFinding } from "@/lib/schemas/compliance";

/**
 * The official rule behind a finding, without the checker's own sentences around it: a claim
 * rule's verbatim source quotes; otherwise the quoted
 * entry when the finding has one ("Official entry: ..."), otherwise the rule card's text with the
 * engine's explanations (limits, product types, start dates, review notes) removed. Undefined
 * when the finding is only the checker's own note (rules still being verified, certificates).
 */
export function officialText(f: ComplianceFinding): string | undefined {
  if (f.officialQuotes?.length) return joinQuotes(f.officialQuotes);
  if (f.warnReason === "NOT_YET_VERIFIED" || f.target.endsWith(" certificate")) return undefined;
  const entry = /Official entry: "([\s\S]+?)"\./.exec(f.message);
  if (entry) return entry[1];
  const text = f.message
    .replace(/^From \d{4}-\d{2}-\d{2}: /, "")
    .replace(/^.+? is (?:a [a-z ]+? )?(?:allowed|restricted) in [^.]*\.\s+(?=\S)/, "")
    .replace(
      /\s*(Confirm whether[^.]*\.|Concentration not provided;[^.]*\.|Not yet in force;[^.]*\.|\d+(?:\.\d+)?% (?:is|exceeds)[^.]*(?:\([^)]*\))?[^.]*\.(?: Check them\.)?|Only (?:allowed|authorised) in[^.]*\.|Not permitted in[^.]*\.|This wording is softened[\s\S]*$|Selling with this[\s\S]*$)/g,
      ""
    )
    .replace(/\s*•\s*\.$/, ".")
    .replace(/\s*•\s*/g, "; ")
    .replace(/:\s*;\s*/g, ": ")
    .trim();
  return text || undefined;
}

const CJK = "\\u3000-\\u30ff\\u3400-\\u9fff\\uac00-\\ud7af\\uff00-\\uffef";
/** Quotes cut at PDF line breaks mid-sentence (Japanese, Chinese) are joined back together. */
const CONTINUES = new RegExp(`[${CJK}0-9]$`);
const STARTS_CJK = new RegExp(`^[${CJK}]`);

function joinQuotes(quotes: string[]): string {
  const parts: string[] = [];
  for (const q of quotes) {
    const last = parts.length - 1;
    if (last >= 0 && CONTINUES.test(parts[last]!) && !/[。．」）]$/.test(parts[last]!) && STARTS_CJK.test(q)) {
      parts[last] += q;
    } else {
      parts.push(q);
    }
  }
  return parts.map((q) => `"${q}"`).join(" … ");
}
