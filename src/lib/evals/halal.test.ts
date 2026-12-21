import { readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { activeMarkets, getMarket } from "@/lib/markets/registry";
import { ComplianceCheckInputSchema, type ComplianceCheckRequest } from "@/lib/schemas/compliance";
import { pinDate } from "./clock";

const CITATION = "Indonesia Law 33/2014 on Halal Product Assurance Art. 4";
const HALAL = { type: "HALAL" as const, issuer: "BPJPH", number: "ID-TEST-0001", validUntil: "2030-01-01" };

function check(req: Partial<ComplianceCheckRequest> & { market: ComplianceCheckRequest["market"] }) {
  return evaluateCompliance(
    ComplianceCheckInputSchema.parse({ productName: "Night Cream", ingredients: ["Aqua", "Glycerin"], ...req })
  );
}

const halalFinding = (v: Awaited<ReturnType<typeof check>>) => v.findings.find((f) => f.target === "Halal certificate");

describe("Halal certificates", () => {
  pinDate("2026-12-21");

  it("the requirement quotes the saved law: products include cosmetics (Art. 1(1)) and must be halal certified (Art. 4)", () => {
    const text = readFileSync("data/sources/indonesia/halal/uu-33-2014-jaminan-produk-halal.txt", "utf8").replace(/\s+/g, " ");
    expect(text).toContain("Produk adalah barang dan/atau jasa yang terkait dengan makanan, minuman, obat, kosmetik");
    expect(text).toContain("Produk yang masuk, beredar, dan diperdagangkan di wilayah Indonesia wajib bersertifikat halal.");
  });

  it("Indonesia, no certificate: WARN Certificate missing", async () => {
    const v = await check({ market: "ID_BPOM" });
    expect(v.status).toBe("WARN");
    expect(halalFinding(v)).toMatchObject({ severity: "WARNING", warnReason: "CERT_MISSING", citation: CITATION });
  });

  it("Indonesia, certificate entered: PASS, and the result shows the certificate", async () => {
    const v = await check({ market: "ID_BPOM", certificates: [HALAL] });
    expect(v.status).toBe("PASS");
    const f = halalFinding(v)!;
    expect(f).toMatchObject({ severity: "INFO", citation: CITATION });
    expect(f.message).toContain("BPJPH");
    expect(f.message).toContain("ID-TEST-0001");
    expect(f.message).toContain("2030-01-01");
  });

  it("Indonesia, expired certificate: WARN Certificate expired", async () => {
    const v = await check({ market: "ID_BPOM", certificates: [{ ...HALAL, validUntil: "2026-12-20" }] });
    expect(v.status).toBe("WARN");
    expect(halalFinding(v)).toMatchObject({ warnReason: "CERT_EXPIRED" });
  });

  it("Indonesia, one expired and one current certificate: PASS on the current one", async () => {
    const v = await check({
      market: "ID_BPOM",
      certificates: [{ ...HALAL, validUntil: "2025-01-01" }, { ...HALAL, number: "ID-TEST-0002" }],
    });
    expect(v.status).toBe("PASS");
    expect(halalFinding(v)!.message).toContain("ID-TEST-0002");
  });

  it("a certificate does not hide an ingredient failure", async () => {
    const v = await check({ market: "ID_BPOM", ingredients: ["Aqua", "Deoxyarbutin"], certificates: [HALAL] });
    expect(v.status).toBe("FAIL");
    expect(halalFinding(v)!.severity).toBe("INFO");
  });

  it("markets that don't require halal: no warning without one; shown for reference with one", async () => {
    for (const market of ["MY_NPRA", "SA_SFDA", "EU_1223"] as const) {
      expect(halalFinding(await check({ market }))).toBeUndefined();
      const v = await check({ market, certificates: [HALAL] });
      expect(v.status).toBe("PASS");
      expect(halalFinding(v)!.message).toContain("does not require one");
    }
  });

  it("only Indonesia requires halal today (others are a decision, not a default)", () => {
    expect(activeMarkets().filter((m) => m.requiredCertificates?.length).map((m) => m.id)).toEqual(["ID_BPOM"]);
    expect(getMarket("ID_BPOM").notCovered.some((l) => l.startsWith("Halal:"))).toBe(true);
  });

  it("the API rejects a malformed expiry date", () => {
    const r = ComplianceCheckInputSchema.safeParse({
      productName: "X",
      market: "ID_BPOM",
      ingredients: ["Aqua"],
      certificates: [{ type: "HALAL", issuer: "BPJPH", validUntil: "01/01/2030" }],
    });
    expect(r.success).toBe(false);
  });
});
