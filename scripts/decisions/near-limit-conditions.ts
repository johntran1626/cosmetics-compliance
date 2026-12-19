/**
 * Writes the decisions batch data/decisions/items/near-limit-conditions.json.
 *
 * The 80% near-limit rule (approved 2026-12-18) makes an ingredient well under its cap a PASS. Some
 * capped ingredients also have rules the checker can't verify (a label warning, "not in
 * sprays", a purity limit). This batch asks, per market, whether those should still WARN.
 *
 * Run: npx vite-node --config vitest.config.ts scripts/decisions/near-limit-conditions.ts
 * Re-running keeps each item's createdAt, so earlier decisions stay attached.
 */
import fs from "node:fs";
import path from "node:path";
import { loadAllRuleCards, type RegulatoryRuleCard } from "@/lib/rag/ingest";
import { hasExtraConditions } from "@/lib/decisions/conditions";
import { DecisionBatchSchema, type DecisionItem } from "@/lib/decisions/schema";
import type { MarketId } from "@/lib/markets/registry";

const BATCH = "near-limit-conditions";
const OUT = path.join(process.cwd(), "data", "decisions", "items", `${BATCH}.json`);

interface Example {
  cardId: string;
  /** Part of the card's text, copied exactly (a test checks it is there). */
  quote: string;
  english?: string;
}

interface MarketConfig {
  id: string;
  market: MarketId;
  /** Markets whose cards belong to this question (national overlays join their region). */
  cardMarkets: MarketId[];
  place: string;
  kinds: string;
  examples: [Example, Example];
  example: { product: string; result: string };
}

const CONFIGS: MarketConfig[] = [
  {
    id: "asean-near-limit-conditions",
    market: "ASEAN_ACD",
    cardMarkets: ["ASEAN_ACD", "ID_BPOM", "LA_FDD"],
    place: "ASEAN (including Indonesia's and Laos's own rules)",
    kinds: 'a warning that must be printed on the label ("Contains Ammonia"), a purity limit, or "professional use only"',
    examples: [
      { cardId: "asean-iii-4", quote: "Maximum concentration: 6% calculated as NH 3. Label warnings: Above 2%: Contains Ammonia." },
      {
        cardId: "asean-iii-100",
        quote: "Maximum concentration: 1.5 %. Other limitations: Purity criteria: 3,3’,4,4’-Tetrachloroazobenzene ≤1 pp",
      },
    ],
    example: { product: "Hair dye with 3% ammonia (half the 6% limit)", result: "WARN · Conditions of use" },
  },
  {
    id: "china-near-limit-conditions",
    market: "CN_NMPA",
    cardMarkets: ["CN_NMPA"],
    place: "China",
    kinds: 'a warning that must be printed on the label, "not for children under 3", or "not in sprays"',
    examples: [
      {
        cardId: "cn-stsc-3-8",
        quote: "Other limits: 除香波外,不得用于三岁以下儿童使用的产品中. Label warnings: 含水杨酸;三岁以下儿童勿用",
        english:
          "Except in shampoos, not to be used in products for children under 3. The label must say: contains salicylic acid; not for children under 3.",
      },
      {
        cardId: "cn-stsc-4-12",
        quote: "Field of use: 禁用于喷雾产品. Maximum concentration: 0.5%. Label warnings: 含三氯叔丁醇.",
        english: "Not allowed in sprays. Maximum 0.5%. The label must say: contains chlorobutanol.",
      },
    ],
    example: { product: "Face serum with 1% salicylic acid (half the 2% limit)", result: "WARN · Conditions of use" },
  },
  {
    id: "taiwan-near-limit-conditions",
    market: "TW_TFDA",
    cardMarkets: ["TW_TFDA"],
    place: "Taiwan",
    kinds: "a warning that must be printed on the label, a limit on an impurity, or a nitrosamine limit",
    examples: [
      {
        cardId: "tw-restricted-2024-15",
        quote: "限量標準: 3%. 應刊載之注意事項 (required label warning): 可能使用於二歲以下孩童之產品(立即沖洗產品得免刊載該注意事項):二歲以下孩童使用前請諮詢醫師或藥師。",
        english:
          "Maximum 3%. Required label warning, for products that may be used on children under 2 (rinse-off products are exempt): ask a doctor or pharmacist before using on children under 2.",
      },
      {
        cardId: "tw-restricted-2024-11",
        quote: "限量標準: 7%. 限制規定 (conditions): 製品中所含之不純物(Hydroquinone)應在 20 ppm 以下。",
        english: "Maximum 7%. Condition: the hydroquinone impurity in the product must be 20 ppm or less.",
      },
    ],
    example: { product: "Body lotion with 1% camphor (a third of the 3% limit)", result: "WARN · Conditions of use" },
  },
  {
    id: "korea-near-limit-conditions",
    market: "KR_MFDS",
    cardMarkets: ["KR_MFDS"],
    place: "Korea",
    kinds: '"not in sprays", "not in products used on mucous membranes", or "not in products containing amines"',
    examples: [
      {
        cardId: "kr-std-2-1-1",
        quote: "글루타랄(펜탄-1,5-디알): 0.1%; 에어로졸(스프레이에 한함) 제품에는 사용금지",
        english: "Glutaral: maximum 0.1%; not allowed in aerosol (spray) products.",
      },
      {
        cardId: "kr-std-2-1-20",
        quote: "2-브로모-2-나이트로프로판-1,3-디올(브로노폴): 0.1%; 아민류나 아마이드류를 함유하고 있는 제품에는 사용금지",
        english: "Bronopol: maximum 0.1%; not allowed in products that contain amines or amides.",
      },
    ],
    example: { product: "Toner with 0.05% glutaral (half the 0.1% limit)", result: "WARN · Conditions of use" },
  },
];

function main(): void {
  const cards = loadAllRuleCards();
  const byId = new Map(cards.map((c) => [c.id, c]));
  const affected = cards.filter((c) => c.ruleStatus === "RESTRICTED" && c.limits.length > 0 && hasExtraConditions(c));

  const previous = fs.existsSync(OUT)
    ? new Map(
        DecisionBatchSchema.parse(JSON.parse(fs.readFileSync(OUT, "utf8"))).items.map((i) => [i.id, i.createdAt])
      )
    : new Map<string, string>();
  const now = new Date().toISOString();

  const items: DecisionItem[] = CONFIGS.map((cfg) => {
    const cardIds = affected
      .filter((c) => cfg.cardMarkets.includes(c.markets[0]!))
      .map((c) => c.id)
      .sort();
    const lawSays = cfg.examples.map((ex) => {
      const card: RegulatoryRuleCard | undefined = byId.get(ex.cardId);
      if (!card) throw new Error(`${cfg.id}: unknown card ${ex.cardId}`);
      if (!cardIds.includes(ex.cardId)) throw new Error(`${cfg.id}: example ${ex.cardId} is not in the affected rules`);
      if (!card.text.includes(ex.quote)) throw new Error(`${cfg.id}: quote not found in ${ex.cardId}`);
      return { quote: ex.quote, english: ex.english, citation: card.citation, url: card.sourceUrl };
    });
    return {
      id: cfg.id,
      market: cfg.market,
      subject: "Ingredients with a % limit and other rules",
      question:
        `In ${cfg.place}, ${cardIds.length} ingredients have a maximum % and also another rule the checker can't see ` +
        `from an ingredient list, such as ${cfg.kinds}. Under the new 80% rule, a product well under the maximum ` +
        `would show PASS, and that other rule would only appear as small print. Should these still show WARN?`,
      lawSays,
      suggestion: {
        verdict: "WARN",
        warnReason: "CONDITIONS_OF_USE",
        because:
          "A PASS would hide a step the brand still has to take, like printing the warning or keeping it out of sprays. " +
          "WARN keeps it visible. Ingredients with no other rules still get PASS under 80%.",
        userMessage:
          "Within the limit, but this ingredient has other rules to follow (shown above). Check them.",
      },
      ifApproved: `These ${cardIds.length} ingredients show WARN (Conditions of use) at any % up to their limit, instead of PASS.`,
      example: cfg.example,
      cardIds,
      scope: "CONDITIONS_BELOW_NEAR_LIMIT",
      createdAt: previous.get(cfg.id) ?? now,
    };
  });

  const batch = DecisionBatchSchema.parse({
    batch: BATCH,
    title: "Near the limit: ingredients that also have other rules",
    items,
  });
  fs.mkdirSync(path.dirname(OUT), { recursive: true });
  fs.writeFileSync(OUT, JSON.stringify(batch, null, 2) + "\n");
  console.log(`Wrote ${OUT}: ${items.map((i) => `${i.id} (${i.cardIds.length} rules)`).join(", ")}`);
}

main();
