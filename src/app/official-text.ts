import type { ComplianceFinding } from "@/lib/schemas/compliance";

/**
 * The official rule behind a finding, without the checker's own sentences around it: the quoted
 * entry when the finding has one ("Official entry: ..."), otherwise the rule card's text with the
 * engine's explanations (limits, product types, start dates, review notes) removed. Undefined
 * when the finding is only the checker's own note (rules still being verified, certificates).
 */
export function officialText(f: ComplianceFinding): string | undefined {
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
