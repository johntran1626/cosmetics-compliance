import { describe, expect, it } from "vitest";
import { evaluateFromRules } from "@/lib/ai/evaluate";
import { retrieveRelevantRuleCards } from "@/lib/rag/retrieve";
import { ComplianceCheckInputSchema } from "@/lib/schemas/compliance";

/** China Table 1 entries that printed only a Chinese target now match their printed English name (2026-12-21). */
const CASES: [string, string][] = [
  ["Atropine", "cn-stsc-1-310"],
  ["Nonylphenol", "cn-stsc-1-982"],
  ["Hydrazine", "cn-stsc-1-795"],
  ["Malachite green oxalate", "cn-stsc-1-880"],
  ["Toluidines", "cn-stsc-1-1216"],
];

describe("China: English names printed in Table 1 entries", () => {
  for (const [name, id] of CASES) {
    it(`${name} matches ${id}`, () => {
      const input = ComplianceCheckInputSchema.parse({ productName: "X", market: "CN_NMPA", ingredients: [name] });
      const retrieved = retrieveRelevantRuleCards(input);
      expect(retrieved.map((r) => r.card.id)).toContain(id);
      expect(evaluateFromRules(input, retrieved).status).not.toBe("PASS");
    });
  }
});
