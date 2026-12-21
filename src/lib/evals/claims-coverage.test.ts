import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { activeMarkets } from "@/lib/markets/registry";
import { ComplianceCheckInputSchema } from "@/lib/schemas/compliance";

/**
 * A claim must never pass silently: in every live market, a disease claim either
 * gets a finding or the verdict says which claims are not checked there.
 */
describe("claims coverage", () => {
  for (const market of activeMarkets()) {
    it(`${market.id}: the verdict says how far claims are checked`, () => {
      expect(market.notCovered.some((line) => /claim/i.test(line))).toBe(true);
    });

    it(`${market.id}: "Cures eczema" is flagged or claims are listed as not checked`, async () => {
      const input = ComplianceCheckInputSchema.parse({
        productName: "Claims probe",
        market: market.id,
        ingredients: ["Aqua"],
        claims: ["Cures eczema"],
      });
      const verdict = await evaluateCompliance(input);
      const flagged = verdict.findings.some((f) => f.severity !== "INFO" && f.target.toLowerCase().includes("eczema"));
      const disclosed = verdict.notCovered.some((line) => /claim/i.test(line));
      expect(flagged || disclosed, JSON.stringify(verdict.findings.map((f) => f.citation))).toBe(true);
    });
  }
});
