import { describe, expect, it } from "vitest";
import { evaluateFromRules } from "@/lib/ai/evaluate";
import { retrieveRelevantRuleCards } from "@/lib/rag/retrieve";
import { ComplianceCheckInputSchema, type ComplianceCheckRequest } from "@/lib/schemas/compliance";
import { officialText } from "./official-text";

function findings(req: Omit<ComplianceCheckRequest, "productName">) {
  const input = ComplianceCheckInputSchema.parse({ productName: "X", ...req });
  return evaluateFromRules(input, retrieveRelevantRuleCards(input)).findings;
}

describe("Official rule shown under each result", () => {
  const hq = findings({ market: "ID_BPOM", ingredients: ["Hydroquinone"], certificates: [{ type: "HALAL", issuer: "BPJPH" }] });

  it("a conditional ban shows only the official entry", () => {
    const f = hq.find((x) => x.warnReason === "BANNED_WITH_EXCEPTION")!;
    expect(officialText(f)).toBe("1,4-Dihydroxybenzene (Hydroquinone), with the exception of entry 14 in Annex III");
  });

  it("a restriction shows its conditions without the checker's intro or bullet marks", () => {
    const f = hq.find((x) => x.citation.endsWith("Annex III/14"))!;
    const t = officialText(f)!;
    expect(t.startsWith("Field of application: Artificial nail systems.")).toBe(true);
    expect(t).not.toContain("•");
    expect(t).not.toContain("is restricted in");
  });

  it("drops the checker's own sentences about %, product types and confirmation", () => {
    const over = findings({ market: "EU_1223", productType: "LEAVE_ON", ingredients: [{ name: "Phenoxyethanol", concentrationPct: 1.5 }] })[0]!;
    expect(officialText(over)).not.toMatch(/exceeds|strictest/);
    const missing = findings({ market: "EU_1223", ingredients: ["Phenoxyethanol"] })[0]!;
    expect(officialText(missing)).not.toMatch(/Concentration not provided/);
  });

  it("certificates and rules still being verified have no official text, only a source", () => {
    const cert = findings({ market: "ID_BPOM", ingredients: ["Aqua"] }).find((x) => x.target === "Halal certificate")!;
    expect(officialText(cert)).toBeUndefined();
  });
});

describe("Plain intro sentences the checker adds are dropped", () => {
  it("a preservative over its limit shows only the limit wording", () => {
    const f = findings({ market: "ID_BPOM", ingredients: [{ name: "Phenoxyethanol", concentrationPct: 1.5 }], certificates: [{ type: "HALAL", issuer: "BPJPH" }] }).find((x) => x.target === "Phenoxyethanol")!;
    expect(officialText(f)).toBe("Maximum authorized concentration: 1.0%.");
  });
});
