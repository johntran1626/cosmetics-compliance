import type { MarketContract } from "../types";

/** UAE cosmetic ingredient rules. Owned by the uae agent. */
export const contract: MarketContract = {
  market: "AE_MOIAT",
  curatedAliasFiles: ["data/rules/uae/curated-aliases.json"],
  entries: [
    {
      file: "data/rules/uae/rules.json",
      markets: ["AE_MOIAT"],
      sources: ["data/sources/uae"],
      citationPrefixes: ["UAE "],
      gaps: [],
    },
  ],
};
