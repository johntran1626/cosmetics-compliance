import { describe, expect, it } from "vitest";
import { evaluateFromRules } from "@/lib/ai/evaluate";
import { retrieveRelevantRuleCards } from "@/lib/rag/retrieve";
import { ComplianceCheckInputSchema, type Market } from "@/lib/schemas/compliance";

/**
 * Disease and treatment claims (decision batch "disease-claims", raised 2026-12-21). Checked here
 * without the review overlay, i.e. as the cards would act once approved.
 */
const CARDS: Record<string, string> = {
  ASEAN_ACD: "asean-disease-claim",
  ID_BPOM: "asean-disease-claim",
  EU_1223: "eu-disease-claim",
  TR_TITCK: "tr-disease-claim",
  SA_SFDA: "sa-disease-claim",
  IN_CDSCO: "in-disease-claim",
};

function verdict(market: Market, claim: string) {
  const input = ComplianceCheckInputSchema.parse({
    productName: "Lotion",
    market,
    ingredients: ["Aqua"],
    claims: [claim],
    certificates: [{ type: "HALAL", issuer: "test" }],
  });
  const retrieved = retrieveRelevantRuleCards(input);
  return { v: evaluateFromRules(input, retrieved), ids: retrieved.map((r) => r.card.id) };
}

const DISEASE_CLAIMS = [
  "Cures eczema",
  "Treats psoriasis",
  "Prevents skin infections",
  "Heals cold sores",
  "Relieves dermatitis",
  "Anti-eczema cream",
  "Antifungal foot cream",
  "Gets rid of warts",
];

const LOOKALIKES = [
  "Soothes eczema-prone skin",
  "Gentle for skin prone to rosacea",
  "Dermatologist tested",
  "Suitable for sensitive skin",
  "Moisturizes dry skin",
  "Treats dry, damaged hair",
  "Prevents moisture loss",
  "Fights the signs of aging",
  "Clears up blemishes",
  "Antibacterial hand wash",
];

describe("Disease and treatment claims", () => {
  for (const [market, id] of Object.entries(CARDS) as [Market, string][]) {
    it(`${market}: disease claims match ${id}`, () => {
      for (const claim of DISEASE_CLAIMS) expect(verdict(market, claim).ids, claim).toContain(id);
    });

    it(`${market}: lookalikes do not match ${id}`, () => {
      for (const claim of LOOKALIKES) expect(verdict(market, claim).ids, claim).not.toContain(id);
    });
  }

  it("ASEAN softened wording WARNs; EU, Turkey, Saudi Arabia and India do not soften", () => {
    expect(verdict("ASEAN_ACD", "Helps relieve eczema").v.status).toBe("WARN");
    for (const m of ["EU_1223", "TR_TITCK", "SA_SFDA", "IN_CDSCO"] as const) {
      expect(verdict(m, "Helps relieve eczema").v.status, m).toBe("FAIL");
    }
  });

  it("markets with their own claim lists are untouched (China, Japan, Korea, Taiwan, US)", () => {
    for (const m of ["CN_NMPA", "JP_MHLW", "KR_MFDS", "TW_TFDA", "US_FDA"] as const) {
      expect(verdict(m, "Cures eczema").ids.some((i) => i.endsWith("-disease-claim"))).toBe(false);
    }
  });
});
