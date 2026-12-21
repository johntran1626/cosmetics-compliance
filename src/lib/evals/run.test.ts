import { describe, expect, it } from "vitest";
import { ASEAN_GOLDEN_CASES, CHINA_GOLDEN_CASES, GOLDEN_CASES, JAPAN_GOLDEN_CASES, KOREA_GOLDEN_CASES, TAIWAN_GOLDEN_CASES, INDIA_GOLDEN_CASES, runEvals } from "@/lib/evals/run";
import { MARKETS, marketLineage, type MarketId } from "@/lib/markets/registry";
import { retrieveRelevantRuleCards } from "@/lib/rag/retrieve";
import { evaluateCompliance } from "@/lib/ai/evaluate";
import { pinDate, setDay } from "@/lib/evals/clock";
import {
  ComplianceCheckAnyMarketSchema,
  ComplianceCheckInputSchema,
} from "@/lib/schemas/compliance";

describe("Compliance Contract (Step C)", () => {
  it("rejects blank product names and empty ingredient lists", () => {
    const blankName = ComplianceCheckInputSchema.safeParse({
      productName: "   ",
      market: "EU_1223",
      ingredients: ["Glycerin"],
    });
    expect(blankName.success).toBe(false);

    const noIngredients = ComplianceCheckInputSchema.safeParse({
      productName: "Empty Cream",
      market: "US_FDA",
      ingredients: [],
    });
    expect(noIngredients.success).toBe(false);
  });
});

describe("Retrieval Market Isolation (Step P)", () => {
  it("only retrieves rule cards matching the target market", () => {
    const usResults = retrieveRelevantRuleCards({
      productName: "Test Cream",
      market: "US_FDA",
      ingredients: [{ name: "Hydroquinone" }],
      claims: [],
    });
    expect(usResults).toHaveLength(0);
  });
});

describe("Automated Compliance Evals (Step E)", () => {
  it("achieves 100% accuracy on the 5-case golden dataset", async () => {
    const summary = await runEvals();
    expect(summary.failed).toBe(0);
    expect(summary.passed).toBe(summary.total);
    expect(summary.accuracy).toBe(1);
  });
});

describe("ASEAN golden cases (Phase 1)", () => {
  it("passes every non-pending ASEAN case with the exact Annex citation", async () => {
    const ready = ASEAN_GOLDEN_CASES.filter((c) => !c.pending);
    const summary = await runEvals(ready);
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("pending cases document real gaps (they must still fail today)", async () => {
    const pending = ASEAN_GOLDEN_CASES.filter((c) => c.pending);
    const summary = await runEvals(pending);
    // If one starts passing, remove its `pending` flag.
    expect(summary.results.every((r) => !r.passed)).toBe(true);
  });
});

describe("China golden cases (Phase 2)", () => {
  // Some cases WARN for rules that start on 2027-01-01, 2028-01-01 and 2028-12-01: pinned to the date they were written for.
  pinDate();

  it("passes every non-pending China case with the exact citation", async () => {
    const summary = await runEvals(CHINA_GOLDEN_CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("pending cases document real gaps (they must still fail today)", async () => {
    const summary = await runEvals(CHINA_GOLDEN_CASES.filter((c) => c.pending));
    // If one starts passing, remove its `pending` flag.
    expect(summary.results.filter((r) => r.passed).map((r) => r.id)).toEqual([]);
  });
});

// The dated rules really switch: the golden cases above are pinned to before the dates.
describe("Dated rules switch on their day", () => {
  pinDate();
  const run = async (market: string, name: string, pct: number, extra: Record<string, unknown> = {}) =>
    evaluateCompliance({ productName: "Dated", market, ingredients: [{ name, concentrationPct: pct }], ...extra } as never, {
      allowPlannedMarkets: true,
    });

  it("China: 4-Methylbenzylidene Camphor is WARN before 2027-01-01 and FAIL (Table 1/1291) from then", async () => {
    const input = ["CN_NMPA", "4-Methylbenzylidene Camphor", 3, { productCategory: "SUNSCREEN" }] as const;
    expect((await run(...input)).status).toBe("WARN");
    setDay("2027-01-01");
    const after = await run(...input);
    expect(after.status).toBe("FAIL");
    expect(after.findings.find((f) => f.severity === "CRITICAL")?.citation).toBe("China STSC 2015 Table 1/1291");
  });

  it("Taiwan: Kojic Acid 1.5% is WARN before 2027-10-01 and FAIL (2027 list, 1% cap) from then", async () => {
    const input = ["TW_TFDA", "Kojic Acid", 1.5, { productCategory: "SKIN_CARE", productType: "LEAVE_ON" }] as const;
    expect((await run(...input)).status).toBe("WARN");
    setDay("2027-10-01");
    const after = await run(...input);
    expect(after.status).toBe("FAIL");
    expect(after.findings.find((f) => f.severity === "CRITICAL")?.citation).toBe("Taiwan TFDA Restricted List (2027)/9");
  });
});

describe("Japan golden cases (Phase 3)", () => {
  it("passes every non-pending Japan case with the exact citation", async () => {
    const summary = await runEvals(JAPAN_GOLDEN_CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("pending cases document real gaps (they must still fail today)", async () => {
    const summary = await runEvals(JAPAN_GOLDEN_CASES.filter((c) => c.pending));
    // If one starts passing, remove its `pending` flag.
    expect(summary.results.filter((r) => r.passed).map((r) => r.id)).toEqual([]);
  });
});

describe("Korea golden cases (Phase 3)", () => {
  it("passes every non-pending Korea case with the exact citation", async () => {
    const summary = await runEvals(KOREA_GOLDEN_CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("pending cases document real gaps (they must still fail today)", async () => {
    const summary = await runEvals(KOREA_GOLDEN_CASES.filter((c) => c.pending));
    // If one starts passing, remove its `pending` flag.
    expect(summary.results.filter((r) => r.passed).map((r) => r.id)).toEqual([]);
  });
});

describe("Japan: provenance and lookalikes", () => {
  it("every Japan card quotes the saved MHLW Standards or the e-Gov tar color ordinance", async () => {
    const { readFileSync } = await import("node:fs");
    const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, " ").trim();
    const strip = (t: string) => t.replace(/<[^>]+>/g, " ");
    const source = [
      "data/sources/japan/standards-ja-db-p1.html",
      "data/sources/japan/standards-ja-db-p2.html",
      "data/sources/japan/tar-colors-ordinance.xml",
    ]
      .map((f) => flat(strip(readFileSync(f, "utf8"))))
      .join(" ");
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const japan = loadAllRuleCards().filter((c) => c.markets.includes("JP_MHLW") && c.kind === "INGREDIENT");
    expect(japan).toHaveLength(219);
    expect(japan.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = japan.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))));
    expect(missing).toEqual([]);
  });

  const check = (ingredients: string[], extra: Record<string, string> = {}) =>
    evaluateCompliance(
      { productName: "Lookalike", market: "JP_MHLW", ingredients, ...extra } as never,
      { allowPlannedMarkets: true },
    );

  it.each([
    ["Bismuth Oxychloride", "is excepted from the bismuth compounds ban (Appendix 1/6)"],
    ["Phenyl Salicylate", "is Appendix 2-1, not the salicylate preservative group"],
    ["Zirconium Lake", "is a colour lake, not the aerosol zirconium entry"],
  ])("%s %s", async (name) => {
    const verdict = await check([name]);
    expect(verdict.findings.map((f) => f.citation)).not.toContain("Japan Standards for Cosmetics Appendix 1/6");
    expect(verdict.findings.map((f) => f.citation)).not.toContain("Japan Standards for Cosmetics Appendix 3-1: Salicylate");
    expect(verdict.findings.map((f) => f.citation)).not.toContain("Japan Standards for Cosmetics Appendix 2-2: Zirconium");
  });

  it("MIT alone matches the MIT entry, not the MCI/MIT solution", async () => {
    const verdict = await check(["Methylisothiazolinone"], { productType: "LEAVE_ON" });
    const citations = verdict.findings.map((f) => f.citation);
    expect(citations).toContain("Japan Standards for Cosmetics Appendix 3-2: Methyl isothiazolinone");
    expect(citations).not.toContain(
      "Japan Standards for Cosmetics Appendix 3-2: Methylchloro isothiazolinone and methyl isothiazolinone solution",
    );
  });

  it("a lake the Ordinance does not list fails; a listed lake passes", async () => {
    expect((await check(["Red 202 Aluminum Lake"])).status).toBe("FAIL");
    const listed = await check(["Yellow 4 Aluminum Lake"]);
    expect(listed.status).toBe("PASS");
    expect(listed.findings.map((f) => f.citation)).toContain("Japan Tar Color Ordinance Part 1/12");
  });

  it("hair dyes may use any tar color (Ordinance Art.3 proviso)", async () => {
    const verdict = await check(["Red 299"], { productCategory: "HAIR_DYE_NON_OXIDATIVE" });
    expect(verdict.findings.map((f) => f.citation)).not.toContain("Japan Tar Color Ordinance: not listed");
  });
});

describe("Korea: provenance and lookalikes", () => {
  it("every Korea card quotes the saved MFDS annexes and colorant notice (HWPX text)", async () => {
    const { execFileSync } = await import("node:child_process");
    // Cell text is split across runs and lines: compare with all whitespace removed.
    const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
    const source = ["data/sources/korea/annex1.hwpx", "data/sources/korea/annex2.hwpx", "data/sources/korea/colorants-annex1.hwpx"]
      .map((f) => execFileSync("unzip", ["-p", f, "Contents/section0.xml"], { maxBuffer: 64 * 1024 * 1024 }).toString("utf8"))
      .map((x) => flat(x.replace(/<[^>]+>/g, "")))
      .join(" ");
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const korea = loadAllRuleCards().filter((c) => c.markets.includes("KR_MFDS") && c.kind === "INGREDIENT");
    expect(korea).toHaveLength(1077 + 248 + 129);
    expect(korea.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = korea.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });

  const check = (name: string, extra: Record<string, string> = {}) =>
    evaluateCompliance(
      {
        productName: "Lookalike",
        market: "KR_MFDS",
        productCategory: "SKIN_CARE",
        productType: "LEAVE_ON",
        ingredients: [{ name, concentrationPct: 1 }],
        ...extra,
      } as never,
      { allowPlannedMarkets: true },
    );

  it.each(["Water", "Glycerin", "Niacinamide", "Dimethicone", "Mica", "Iron Oxides", "Retinol", "Adenosine", "Linalool", "Mineral Oil"])(
    "%s in a leave-on cream raises no warning or failure",
    async (name) => {
      expect((await check(name)).findings.filter((f) => f.severity !== "INFO")).toEqual([]);
    },
  );

  it("plain talc and limonene are quality-conditional bans (WARN), not outright bans", async () => {
    for (const name of ["Talc", "Limonene", "d-Limonene"]) {
      const v = await check(name);
      expect(v.status).toBe("WARN");
    }
  });

  it("TEA-salicylate (UV filter) does not take the salicylic acid names", async () => {
    const citations = (await check("Salicylic Acid", { productType: "RINSE_OFF" })).findings.map((f) => f.citation);
    expect(citations).not.toContain("Korea MFDS Safety Standards Annex 2 (UV filters): 티이에이-살리실레이트");
  });

  it("a name ending in '-1)' keeps it: α-damascone is not a footnoted dye exception", async () => {
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const cards = loadAllRuleCards().filter((c) => c.markets.includes("KR_MFDS"));
    expect(cards.some((c) => c.target === "α-다마스콘(시스-로즈 케톤-1)")).toBe(true);
    const blue = cards.find((c) => c.target === "1,4,5,8-테트라아미노안트라퀴논(디스퍼스블루1)");
    expect(blue?.ruleStatus).toBe("BANNED");
  });

  // Ordinary or Annex 2 (substantiation) claims, and stated exceptions: none may match a Korea claim card.
  const KR_ACCEPTABLE = [
    "보습", "Moisturizing", "Hydrating toner", "피부결 개선", "피부톤 개선", "진정", "Soothing", "각질 제거",
    "모공 노폐물 제거", "피부 피지분비 조절", "붓기 완화", "다크서클 완화", "피부노화 완화", "일시적 셀룰라이트 감소",
    "피부장벽 손상의 개선에 도움", "모발의 손상을 개선한다", "여드름성 피부에 사용에 적합", "여드름 흉터를 가려준다",
    "V라인 연출", "필러처럼 볼륨을 채워준다", "식물 줄기세포 추출물", "우유 엑소좀", "Dermatologist tested",
    "Protects hair color", "염색모 케어", "Safe for color-treated hair", "미세먼지 흡착 방지", "Brightening glow",
    "Long-lasting fragrance", "보습으로 건조로 인한 가려움의 일시적 완화에 도움",
  ];

  it.each(KR_ACCEPTABLE)("'%s' matches no Korea claim rule", async (claim) => {
    const { retrieveRelevantRuleCards } = await import("@/lib/rag/retrieve");
    const { ComplianceCheckAnyMarketSchema } = await import("@/lib/schemas/compliance");
    const retrieved = retrieveRelevantRuleCards(
      ComplianceCheckAnyMarketSchema.parse({ productName: "Lookalike", market: "KR_MFDS", ingredients: ["Glycerin"], claims: [claim] }),
    ).filter((r) => r.card.kind === "CLAIM");
    expect(retrieved.map((r) => r.card.citation)).toEqual([]);
  });

  it("every Korea claim card quotes the saved Enforcement Rule or MFDS advertising guideline", async () => {
    const { readFileSync } = await import("node:fs");
    const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
    const rule = flat(readFileSync("data/sources/korea/enforcement-rule.html", "utf8").replace(/<script[\s\S]*?<\/script>|<style[\s\S]*?<\/style>/g, "").replace(/<[^>]+>/g, " ").replace(/&nbsp;/g, " "));
    const ad = flat(readFileSync("data/sources/korea/ad-guideline-2026.txt", "utf8"));
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const claims = loadAllRuleCards().filter((c) => c.markets.includes("KR_MFDS") && c.kind === "CLAIM");
    expect(claims).toHaveLength(55);
    const missing = claims.flatMap((c) => c.sourceQuotes.filter((q) => !(rule + ad).includes(flat(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });

  it("softened wording does not lower a Korea drug claim to WARN", async () => {
    const verdict = await evaluateCompliance(
      { productName: "Cream", market: "KR_MFDS", ingredients: ["Glycerin"], claims: ["Helps with skin regeneration"] } as never,
      { allowPlannedMarkets: true },
    );
    expect(verdict.status).toBe("FAIL");
  });

  it("sodium lauroyl sarcosinate is rinse-off only; triethanolamine 1% in leave-on is within 2.5%", async () => {
    expect((await check("Sodium Lauroyl Sarcosinate")).status).toBe("FAIL");
    expect((await check("Sodium Lauroyl Sarcosinate", { productType: "RINSE_OFF" })).status).not.toBe("FAIL");
    // 1% is 40% of the 2.5% cap: PASS under the 80% rule (2026-12-18); 2% (80%) is near it.
    expect((await check("Triethanolamine")).status).toBe("PASS");
    const near = await evaluateCompliance(
      {
        productName: "Lookalike",
        market: "KR_MFDS",
        productCategory: "SKIN_CARE",
        productType: "LEAVE_ON",
        ingredients: [{ name: "Triethanolamine", concentrationPct: 2 }],
      },
      { allowPlannedMarkets: true },
    );
    expect(near.status).toBe("WARN");
    expect(near.findings.find((f) => f.target === "Triethanolamine")?.warnReason).toBe("NEAR_LIMIT");
  });

  it("colorants: English tar-color numbers are not matched; a listed CI number passes; a starred aluminum lake passes", async () => {
    expect((await check("Red 202")).status).toBe("PASS");
    expect((await check("CI 77891")).findings.map((f) => f.citation)).toContain("Korea MFDS Colorant Notice Annex 1/89");
    expect((await check("적색 205호 알루미늄레이크", { productCategory: "MAKEUP" })).findings.map((f) => f.citation)).toContain(
      "Korea MFDS Colorant Notice Annex 1/6",
    );
  });

  it("potassium sorbate over the 0.6% preservative cap fails", async () => {
    expect((await check("Potassium Sorbate")).status).toBe("FAIL");
  });
});

describe("Japan claims: provenance and the 56 efficacies", () => {
  const jpClaimCards = async (claim: string) => {
    const { retrieveRelevantRuleCards } = await import("@/lib/rag/retrieve");
    const { ComplianceCheckAnyMarketSchema } = await import("@/lib/schemas/compliance");
    return retrieveRelevantRuleCards(
      ComplianceCheckAnyMarketSchema.parse({ productName: "Lookalike", market: "JP_MHLW", ingredients: ["Glycerin"], claims: [claim] }),
    )
      .filter((r) => r.card.kind === "CLAIM")
      .map((r) => r.card.citation);
  };

  it("none of the 56 efficacies in the 2011 notice matches a claim card", async () => {
    const { readFileSync } = await import("node:fs");
    const text = readFileSync("data/sources/japan/efficacy-range-2011.txt", "utf8").normalize("NFKC");
    const efficacies = [...text.matchAll(/^\s*\((\d+)\)\s*(.+)$/gm)].map((m) => (m[2] ?? "").trim());
    // (56) appears twice: in the amendment and in the table.
    expect(new Set(efficacies).size).toBe(56);
    const hits: string[] = [];
    for (const e of new Set(efficacies)) {
      const c = await jpClaimCards(e);
      if (c.length) hits.push(`${e} -> ${c.join(", ")}`);
    }
    expect(hits).toEqual([]);
  });

  it.each(["化粧くずれを防ぐ", "小じわを目立たなく見せる", "みずみずしい肌に見せる", "清涼感を与える", "爽快にする", "売上げNo.1", "Moisturizing", "Brightening", "フケ、カユミを抑える"])(
    "'%s' (makeup effect, feel or allowed wording) matches no Japan claim rule",
    async (claim) => {
      expect(await jpClaimCards(claim)).toEqual([]);
    },
  );

  it("every Japan claim card quotes the saved MHLW Standards or notes", async () => {
    const { readFileSync } = await import("node:fs");
    const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
    const source = ["data/sources/japan/ad-standards-2017.txt", "data/sources/japan/ad-standards-notes-2017.txt"]
      .map((f) => flat(readFileSync(f, "utf8")))
      .join("");
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const claims = loadAllRuleCards().filter((c) => c.markets.includes("JP_MHLW") && c.kind === "CLAIM");
    expect(claims).toHaveLength(13);
    expect(claims.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))))).toEqual([]);
  });
});

describe("Taiwan golden cases (Phase 4)", () => {
  // The kojic acid cases compare today's list with the amendment that starts on 2027-10-01.
  pinDate();

  it("passes every non-pending Taiwan case with the exact citation", async () => {
    const summary = await runEvals(TAIWAN_GOLDEN_CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });
});

describe("India golden cases (Phase 4)", () => {
  it("passes every non-pending India case with the exact citation", async () => {
    const summary = await runEvals(INDIA_GOLDEN_CASES.filter((c) => !c.pending));
    expect(summary.results.filter((r) => !r.passed)).toEqual([]);
  });

  it("'Lead-free' and common ingredients raise nothing from the India rules", async () => {
    for (const name of ["Lead-free", "Glycerin", "Zinc Oxide", "Sodium Monofluorophosphate"]) {
      const v = await evaluateCompliance(
        { productName: "Lookalike", market: "IN_CDSCO", productCategory: "SKIN_CARE", productType: "LEAVE_ON", ingredients: [{ name, concentrationPct: 1 }] } as never,
        { allowPlannedMarkets: true },
      );
      const hits = v.findings.filter((f) => f.severity !== "INFO" && f.citation.startsWith("India Cosmetics Rules 2020") && !f.citation.endsWith("Rule 38"));
      expect(hits).toEqual([]);
    }
  });

  it("every India card quotes the saved Cosmetics Rules 2020", async () => {
    const { readFileSync } = await import("node:fs");
    const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
    const source = flat(readFileSync("data/sources/india/cosmetics-rules-2020.txt", "utf8"));
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    // IS 4707 cards have their own provenance tests (src/lib/evals/india-*.test.ts).
    const cards = loadAllRuleCards().filter((c) => c.markets.includes("IN_CDSCO") && c.citation.startsWith("India Cosmetics Rules 2020"));
    expect(cards).toHaveLength(7); // 6 rule cards + the rule 36 disease-claim card (2026-12-21)
    expect(cards.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`))).toEqual([]);
  });
});

describe("Taiwan: provenance and lookalikes", () => {
  pinDate();

  const pdfText = async (files: string[]) => {
    const { execFileSync } = await import("node:child_process");
    return files
      .map((f) => flat(execFileSync("pdftotext", ["-raw", f, "-"]).toString("utf8").replace(/\uf061/g, "α").replace(/\uf062/g, "β")))
      .join(" ");
  };
  const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
  const taiwanCards = async (prefix: string) => {
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    return loadAllRuleCards().filter((c) => c.markets.includes("TW_TFDA") && c.id.startsWith(prefix));
  };

  it("every prohibited-list card quotes the saved TFDA prohibited list (PDF text)", async () => {
    const source = await pdfText(["data/sources/taiwan/prohibited-2024.pdf"]);
    const cards = await taiwanCards("tw-prohibited-");
    // Entries 1–659 less #646 (a sourcing rule with no ingredient name).
    expect(cards).toHaveLength(658);
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = cards.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });

  it("every restricted-list card quotes the 2024 list or the 2025 amendment (PDF text)", async () => {
    const source = await pdfText(["data/sources/taiwan/restricted-2024.pdf", "data/sources/taiwan/restricted-2025.pdf"]);
    const cards = await taiwanCards("tw-restricted-");
    expect(cards.length).toBeGreaterThan(186);
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = cards.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
    // 2025 cards start on 2027-10-01; the 2024 cards they replace end that day.
    const future = cards.filter((c) => c.citation.startsWith("Taiwan TFDA Restricted List (2027)"));
    expect(future.every((c) => c.effectiveDate === "2027-10-01")).toBe(true);
    expect(cards.filter((c) => c.supersededOn).every((c) => c.supersededOn === "2027-10-01")).toBe(true);
  });

  it("every preservative-list card quotes the saved TFDA preservative list (PDF text)", async () => {
    const source = await pdfText(["data/sources/taiwan/preservatives-2019.pdf"]);
    const cards = await taiwanCards("tw-preservative-");
    // Entries 1–57; acid entries are split into acid and salt cards.
    expect(new Set(cards.map((c) => c.citation)).size).toBe(57);
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = cards.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });

  it("every sunscreen-list card quotes the saved TFDA sunscreen list (PDF text)", async () => {
    const source = await pdfText(["data/sources/taiwan/sunscreen-2024.pdf"]);
    const cards = await taiwanCards("tw-sunscreen-");
    // Entries 1–27; Benzophenone-5, the sodium salt in entry 3, has a card of its own.
    expect(new Set(cards.map((c) => c.citation)).size).toBe(27);
    expect(cards.every((c) => c.effectiveDate === "2024-07-01")).toBe(true);
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = cards.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });

  it("every colorant-list card quotes the saved TFDA colorant list (PDF text)", async () => {
    const source = await pdfText(["data/sources/taiwan/colorants-2020.pdf"]);
    const cards = await taiwanCards("tw-colorant-");
    expect(cards.filter((c) => c.citation.startsWith("Taiwan TFDA Colorant List/")).length).toBe(152);
    expect(cards.filter((c) => c.citation.startsWith("Taiwan TFDA Colorant List (note 2)/")).length).toBe(19);
    expect(cards.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = cards.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`));
    expect(missing).toEqual([]);
  });

  const check = (name: string) =>
    evaluateCompliance(
      {
        productName: "Lookalike",
        market: "TW_TFDA",
        productCategory: "SKIN_CARE",
        productType: "LEAVE_ON",
        ingredients: [{ name, concentrationPct: 1 }],
      } as never,
      { allowPlannedMarkets: true },
    );

  // Common ingredients, and names next to a prohibited entry that the entry does not cover:
  // other parts of a part-limited plant, the stated exceptions, synthetic "human" peptides.
  it.each([
    "Water", "Glycerin", "Niacinamide", "Dimethicone", "Mica", "Iron Oxides", "Limonene",
    "Sodium Hyaluronate", "Barium Sulfate", "CI 77491", "Red Iron Oxide", "CI 15850:1", "Carmine",
    "Laurus Nobilis Leaf Oil", "Ficus Carica Fruit Extract", "Croton Tiglium Leaf Extract", "Human Oligopeptide-1",
    "Cannabis Sativa Seed Oil", "Lead-free", "Mercurialis Annua Extract",
  ])("%s raises no warning or failure", async (name) => {
    expect((await check(name)).findings.filter((f) => f.severity !== "INFO")).toEqual([]);
  });

  it("talc, titanium dioxide and retinol warn only for the 2027 restrictions, not today's lists", async () => {
    for (const name of ["Talc", "Titanium Dioxide", "Retinol"]) {
      const findings = (await check(name)).findings.filter((f) => f.severity !== "INFO");
      expect(findings.length).toBeGreaterThan(0);
      // Titanium dioxide is also on the sunscreen list (#27), as text.
      const restricted = findings.filter((f) => f.citation !== "Taiwan TFDA Sunscreen List/27");
      expect(restricted.length).toBeGreaterThan(0);
      expect(restricted.every((f) => f.citation.startsWith("Taiwan TFDA Restricted List (2027)/") && f.message.startsWith("From 2027-10-01"))).toBe(true);
    }
  });

  it("zinc oxide and titanium dioxide warn from the sunscreen list without a % check (also colorants)", async () => {
    for (const [name, n] of [["Zinc Oxide", 11], ["Titanium Dioxide", 27]] as const) {
      const findings = (await check(name)).findings.filter((f) => f.citation === `Taiwan TFDA Sunscreen List/${n}`);
      expect(findings.map((f) => f.severity)).toEqual(["WARNING"]);
    }
  });

  it("part-limited plant entries match only the listed part", async () => {
    expect((await check("Laurus Nobilis Seed Oil")).status).toBe("FAIL");
    expect((await check("Ficus Carica Leaf Absolute")).status).toBe("FAIL");
    expect((await check("Croton Tiglium Seed Oil")).status).toBe("FAIL");
  });

  it("chromium oxide colorants are flagged for the colorant-table exception, not failed", async () => {
    expect((await check("Chromium Oxide Greens")).status).toBe("WARN");
  });
});

describe("Taiwan claims: provenance and Annex 2 wording", () => {
  const twClaimCards = async (claim: string, category = "SKIN_CARE") => {
    const { ComplianceCheckAnyMarketSchema } = await import("@/lib/schemas/compliance");
    return retrieveRelevantRuleCards(
      ComplianceCheckAnyMarketSchema.parse({ productName: "Lookalike", market: "TW_TFDA", productCategory: category, ingredients: ["Glycerin"], claims: [claim] }),
    ).filter((r) => r.card.kind === "CLAIM");
  };

  it("no Annex 2 wording (allowed) matches a FAIL claim card", async () => {
    const { readFileSync } = await import("node:fs");
    const phrases: string[] = JSON.parse(readFileSync("data/rules/taiwan/claims-annex2-phrases.json", "utf8"));
    expect(phrases.length).toBe(170);
    const hits: string[] = [];
    for (const phrase of phrases) {
      for (const part of [phrase, ...phrase.split(/[、/,，]/)]) {
        const banned = (await twClaimCards(part)).filter((r) => r.card.ruleStatus === "BANNED");
        if (banned.length) hits.push(`${part} -> ${banned.map((r) => r.card.citation).join(", ")}`);
      }
    }
    expect(hits).toEqual([]);
  }, 60_000);

  it.each(["Moisturizing", "Brightening", "Whitening", "Hair treatment", "Reduces the look of fine lines", "Cleansing foam", "Dermatologically tested", "淡化細紋", "遮蓋黑眼圈"])(
    "'%s' matches no Taiwan FAIL claim rule",
    async (claim) => {
      expect((await twClaimCards(claim)).filter((r) => r.card.ruleStatus === "BANNED").map((r) => r.card.citation)).toEqual([]);
    },
  );

  it("every Taiwan claim card quotes the saved criteria or annexes", async () => {
    const { readFileSync } = await import("node:fs");
    const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, "");
    const source = ["claims-criteria-2019.txt", "claims-annex1-2019.txt", "claims-annex2-2019.txt", "claims-annex3-2019.txt", "claims-annex4-2019.txt"]
      .map((f) => flat(readFileSync(`data/sources/taiwan/${f}`, "utf8")))
      .join("");
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const claims = loadAllRuleCards().filter((c) => c.markets.includes("TW_TFDA") && c.kind === "CLAIM");
    expect(claims).toHaveLength(60);
    expect(claims.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    expect(claims.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`))).toEqual([]);
  });
});

describe("Launch gate", () => {
  it("no ACTIVE market has pending golden cases", () => {
    const blocked = [...GOLDEN_CASES, ...ASEAN_GOLDEN_CASES, ...CHINA_GOLDEN_CASES, ...JAPAN_GOLDEN_CASES, ...KOREA_GOLDEN_CASES, ...TAIWAN_GOLDEN_CASES, ...INDIA_GOLDEN_CASES].filter(
      (c) => c.pending && marketLineage(c.input.market as MarketId).some((m) => MARKETS[m].status === "ACTIVE")
    );
    expect(blocked.map((c) => c.id)).toEqual([]);
  });
});

describe("ASEAN claims: acceptable lookalikes", () => {
  // Cosmetic claims that share words with unacceptable ones, or are acceptable secondary
  // claim areas in the guideline (dandruff, acne, cellulite). None may match a claim card.
  const ACCEPTABLE = [
    "Removes makeup",
    "Helps reduce dandruff",
    "Suitable for acne-prone skin",
    "Reduces the appearance of cellulite",
    "Whitens teeth",
    "Reduces sweating",
    "Long-lasting fragrance",
    "Nourishes nails",
    "Hydrates skin for 24 hours",
    "Promotes healthy-looking hair",
    "Anti-aging night cream",
    "Prevents cavities",
    "Reduces puffiness",
    "Stops sweat for 48 hours",
    "Reduces hair breakage",
    "Fat-free formula",
    "Fades the look of dark spots",
  ];

  it.each(ACCEPTABLE)("'%s' matches no ASEAN claim rule", (claim) => {
    const retrieved = retrieveRelevantRuleCards(
      ComplianceCheckAnyMarketSchema.parse({
        productName: "Lookalike",
        market: "ASEAN_ACD",
        ingredients: ["Aqua"],
        claims: [claim],
      }),
    ).filter((r) => r.card.kind === "CLAIM");
    expect(retrieved.map((r) => r.card.citation)).toEqual([]);
  });
});

describe("ASEAN claims: provenance", () => {
  it("every claim card's wording appears verbatim in the official guideline text", async () => {
    const { readFileSync } = await import("node:fs");
    const flat = (t: string) => t.replace(/[●•]/g, " ").replace(/\s+/g, " ").trim();
    // Page footers/headers interrupt entries that run over a page break.
    const source = flat(readFileSync("data/sources/asean/claims-guideline.txt", "utf8")).replace(
      /Version Date 04 September 2007 Page \d+ ASEAN Cosmetic Documents Appendix III – ASEAN Cosmetic Claims Guidelines /g,
      ""
    );
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const claims = loadAllRuleCards().filter((c) => c.id.startsWith("asean-claim-"));
    expect(claims).toHaveLength(20);
    const missing = claims.filter((c) => !source.toLowerCase().includes(flat(c.target)));
    expect(missing.map((c) => c.target)).toEqual([]);
  });
});

describe("Indonesia overlay: provenance", () => {
  it("every BPOM quote appears verbatim in BPOM Reg. 25/2025", async () => {
    const { readFileSync } = await import("node:fs");
    const flat = (t: string) => t.replace(/\s+/g, " ").trim();
    // Plain (non-layout) pdftotext output keeps each table cell's lines together.
    const source = flat(readFileSync("data/sources/indonesia/perbpom-25-2025.raw.txt", "utf8"));
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const bpom = loadAllRuleCards().filter((c) => c.citation.startsWith("BPOM Reg. 25/2025"));
    expect(bpom.length).toBeGreaterThan(0);
    expect(bpom.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = bpom.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))));
    expect(missing).toEqual([]);
  });

  it("every member-state exception points at an ASEAN entry that says so", async () => {
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const all = loadAllRuleCards();
    const byId = new Map(all.map((c) => [c.id, c]));
    const exceptions = all.filter((c) => /\((Except|Allowed only in) [^)]+\)$/.test(c.citation));
    expect(exceptions).toHaveLength(5);
    for (const card of exceptions) {
      const country = /\((?:Except|Allowed only in) ([^)]+)\)$/.exec(card.citation)?.[1] ?? "";
      expect(card.overrides.length).toBeGreaterThan(0);
      for (const id of card.overrides) expect(byId.get(id)?.text).toContain(country);
    }
  });

  // Compared 2026-12-18: BPOM Lampiran I hair-dye "after mixing" limits match ASEAN Annex III
  // (its own figure, or its "Indonesia only" figure where it has one). No overlay needed.
  it.each([
    ["asean-iii-253", 15, 253, "2,5%", "2,5 %"],
    ["asean-iii-256", 69, 256, "0,5%", "Indonesia only: After mixing under oxidative conditions the maximum concentration applied to hair must not exceed 0.5%"],
    ["asean-iii-259", 74, 259, "0,1%", "Indonesia only: After mixing under oxidative conditions the maximum concentration applied to hair must not exceed 0.1%"],
    ["asean-iii-265", 103, 265, "0,1%", "Indonesia only: After mixing under oxidative conditions the maximum concentration applied to hair must not exceed 0.1%"],
  ])("BPOM hair-dye limit for %s matches the ASEAN card", async (id, no, acd, bpomLimit, aseanText) => {
    const { readFileSync } = await import("node:fs");
    const lines = readFileSync("data/sources/indonesia/perbpom-25-2025.txt", "utf8").split("\n");
    const start = lines.findIndex((l) => new RegExp(`^ *${no} +${acd} +`).test(l));
    expect(start).toBeGreaterThan(0);
    expect(lines.slice(start, start + 12).join(" ")).toContain(`tidak lebih dari ${bpomLimit}`);
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    expect(loadAllRuleCards().find((c) => c.id === id)?.text).toContain(aseanText);
  });
});

describe("China STSC amendments: provenance", () => {
  it("every amended Table 1 entry quotes its saved NMPA notice attachment", async () => {
    const { readFileSync } = await import("node:fs");
    const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, " ").trim();
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const amended = loadAllRuleCards().filter(
      (c) => c.id.startsWith("cn-stsc-") && /Source file: /.test(c.text)
    );
    // Table 1: #1285–1298 added since 2021 and #888 revised by 2026 No.48 (15).
    // Tables 3–7: 11 revisions (2026 No.6, No.48) and 3 new hair dyes (2026 No.113).
    expect(amended.filter((c) => c.id.startsWith("cn-stsc-1-"))).toHaveLength(15);
    expect(amended.filter((c) => !c.id.startsWith("cn-stsc-1-"))).toHaveLength(14);
    const missing = amended.flatMap((c) => {
      const file = /Source file: (\S+?)\.?$/.exec(c.text)?.[1];
      if (!file) return [`${c.id}: no source file`];
      const source = flat(readFileSync(file, "utf8"));
      return c.sourceQuotes.filter((q) => !source.includes(flat(q))).map((q) => `${c.id}: ${q}`);
    });
    expect(missing).toEqual([]);
  });
});

describe("China claims: provenance and lookalikes", () => {
  it("every China claim card quotes the saved Regulation, catalogue or Labeling Measures", async () => {
    const { readFileSync } = await import("node:fs");
    const flat = (t: string) => t.normalize("NFKC").replace(/\s+/g, " ").trim();
    const source = [
      "data/sources/china/regulation/reg-727.txt",
      "data/sources/china/claims/classification-2021-49.txt",
      "data/sources/china/claims/labeling-2021-77.txt",
    ]
      .map((f) => flat(readFileSync(f, "utf8")))
      .join(" ");
    const { loadAllRuleCards } = await import("@/lib/rag/ingest");
    const claims = loadAllRuleCards().filter((c) => c.id.startsWith("cn-claim-"));
    expect(claims).toHaveLength(15);
    expect(claims.filter((c) => c.sourceQuotes.length === 0).map((c) => c.id)).toEqual([]);
    const missing = claims.flatMap((c) => c.sourceQuotes.filter((q) => !source.includes(flat(q))));
    expect(missing).toEqual([]);
  });

  // Ordinary efficacy claims from the catalogue (Table 1/06-26) and wording that shares
  // words with special or non-cosmetic claims. None may match a China claim card.
  const ACCEPTABLE = [
    "Moisturizing",
    "保湿",
    "清洁",
    "舒缓",
    "控油",
    "Removes makeup",
    "Helps reduce comedones",
    "有助于减少粉刺",
    "Suitable for acne-prone skin",
    "Protects hair color",
    "Safe for color-treated hair",
    "Reduces hair breakage",
    "Reduces unwanted hair growth",
    "Intensive hair treatment mask",
    "Aromatherapy body oil",
    "Cuts through oil",
    "Whitens teeth",
    "Anti-wrinkle",
    "Firming",
    "Dermatologist tested",
    "Long-lasting fragrance",
    "Cooling after-sun gel",
  ];

  it.each(ACCEPTABLE)("'%s' matches no China claim rule", (claim) => {
    const retrieved = retrieveRelevantRuleCards(
      ComplianceCheckAnyMarketSchema.parse({
        productName: "Lookalike",
        market: "CN_NMPA",
        ingredients: ["Glycerin"],
        claims: [claim],
      }),
    ).filter((r) => r.card.kind === "CLAIM");
    expect(retrieved.map((r) => r.card.citation)).toEqual([]);
  });

  it("softened wording does not lower a China non-cosmetic claim to WARN", async () => {
    const verdict = await evaluateCompliance(
      { productName: "Balm", market: "CN_NMPA", ingredients: ["Glycerin"], claims: ["Helps fade scars"] },
      { allowPlannedMarkets: true },
    );
    expect(verdict.status).toBe("FAIL");
    expect(verdict.findings.map((f) => f.citation)).toContain("NMPA 2021 No.49 Classification Table 1/08 note");
  });
});

describe("China launch (2.5)", () => {
  it("China is ACTIVE and a live check runs without the planned-market override", async () => {
    expect(MARKETS.CN_NMPA.status).toBe("ACTIVE");
    const { evaluateCompliance } = await import("@/lib/ai/evaluate");
    const verdict = await evaluateCompliance({
      productName: "Lash Serum",
      market: "CN_NMPA",
      ingredients: ["Glycerin", "Bimatoprost"],
    });
    expect(verdict.status).toBe("FAIL");
    expect(verdict.findings.map((f) => f.citation)).toContain("China STSC 2015 Table 1/1286");
  });
});

describe("Taiwan launch (4.3)", () => {
  it("Taiwan is ACTIVE, accepted by the public API schema, and a live check runs without the planned-market override", async () => {
    expect(MARKETS.TW_TFDA.status).toBe("ACTIVE");
    expect(ComplianceCheckInputSchema.safeParse({ productName: "Cream", market: "TW_TFDA", ingredients: ["Aqua"] }).success).toBe(true);
    const { evaluateCompliance } = await import("@/lib/ai/evaluate");
    const verdict = await evaluateCompliance({
      productName: "Slimming Gel",
      market: "TW_TFDA",
      ingredients: ["Glycerin", "Boric Acid"],
      claims: ["瘦身"],
    });
    expect(verdict.status).toBe("FAIL");
    const citations = verdict.findings.map((f) => f.citation);
    expect(citations).toContain("Taiwan TFDA Prohibited List/6");
    expect(citations).toContain("Taiwan Claims Criteria Annex 1/22");
  });
});

describe("ASEAN launch (1.6)", () => {
  it("ASEAN and all 10 members are ACTIVE and accepted by the public API schema", () => {
    const asean = (Object.keys(MARKETS) as MarketId[]).filter((m) => marketLineage(m).includes("ASEAN_ACD"));
    expect(asean).toHaveLength(11);
    for (const market of asean) {
      expect(MARKETS[market].status).toBe("ACTIVE");
      expect(
        ComplianceCheckInputSchema.safeParse({ productName: "Cream", market, ingredients: ["Aqua"] }).success
      ).toBe(true);
    }
  });

  it("a live ASEAN check runs without the planned-market override", async () => {
    const { evaluateCompliance } = await import("@/lib/ai/evaluate");
    const v = await evaluateCompliance({ productName: "Body Lotion", market: "ID_BPOM", ingredients: [{ name: "Isobutylparaben", concentrationPct: 0.2 }] });
    expect(v.status).toBe("FAIL");
  });
});
