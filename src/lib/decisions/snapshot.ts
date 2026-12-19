import { MARKET_IDS, MARKETS } from "@/lib/markets/registry";
import { cardsByIdMap, computeStatuses, loadDecisions, type ItemStatus } from "./store";

/** Everything the decisions page shows, read fresh from the files. */
export function buildSnapshot(dir?: string) {
  const data = loadDecisions(dir);
  const cardsById = cardsByIdMap();
  const statuses = computeStatuses(data, cardsById);
  const cards: Record<string, { target: string; citation: string }> = {};
  for (const s of statuses) {
    for (const id of s.item.cardIds) {
      const card = cardsById.get(id);
      cards[id] = card ? { target: card.target, citation: card.citation } : { target: id, citation: "rule no longer exists" };
    }
  }
  return {
    markets: MARKET_IDS.map((id) => ({ id, name: MARKETS[id].name, status: MARKETS[id].status })),
    statuses: statuses.map(({ current: _c, ...s }): Omit<ItemStatus, "current"> => s),
    cards,
  };
}

export type DecisionsSnapshot = ReturnType<typeof buildSnapshot>;
export type ItemView = DecisionsSnapshot["statuses"][number];
