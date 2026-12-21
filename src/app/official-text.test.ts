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

describe("Claim rows show the law's own words", () => {
  it("a disease claim shows the verbatim guideline text, not the checker's summary", () => {
    const f = findings({ market: "ID_BPOM", ingredients: ["Aqua"], claims: ["Cures eczema"], certificates: [{ type: "HALAL", issuer: "BPJPH" }] }).find((x) => x.target === "Cures eczema")!;
    expect(officialText(f)).toBe('"The product should not be presented as treating or preventing disease in human beings" … "it is not an exhaustive list"');
  });

  it("every claim quote shown is one of the card's saved source quotes", () => {
    const f = findings({ market: "EU_1223", ingredients: ["Aqua"], claims: ["Treats psoriasis"] }).find((x) => x.target === "Treats psoriasis")!;
    expect(officialText(f)).toContain('"text, names, trade marks, pictures and figurative or other signs shall not be used');
    expect(officialText(f)).not.toContain("A claim to treat");
  });
});

describe("Quotes split at PDF line breaks", () => {
  it("Japanese fragments of one sentence are joined; separate quotes stay apart", () => {
    const f = findings({ market: "JP_MHLW", ingredients: ["Aqua"], claims: ["Cures eczema"] }).find((x) => x.target === "Cures eczema")!;
    const t = officialText(f)!;
    expect(t).toContain("平成23年７月21日");
    expect(t).toContain("範囲をこえてはならない。\" … \"よる効能効果");
  });
});
