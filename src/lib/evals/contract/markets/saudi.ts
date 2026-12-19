import type { MarketContract } from "../types";

/** Saudi Arabia cosmetic ingredient rules. Owned by the saudi agent. */
export const contract: MarketContract = {
  market: "SA_SFDA",
  curatedAliasFiles: ["data/rules/saudi/curated-aliases.json"],
  entries: [
    {
      file: "data/rules/saudi/rules.json",
      markets: ["SA_SFDA"],
      sources: ["data/sources/saudi"],
      citationPrefixes: ["Saudi Arabia "],
      gaps: [],
    },
  ],
};
