import type { MarketContract } from "../types";

/** Thailand national rules on top of the ASEAN Cosmetic Directive (overlay cards). Owned by the thailand agent. */
export const contract: MarketContract = {
  market: "TH_FDA",
  curatedAliasFiles: ["data/rules/thailand/curated-aliases.json"],
  entries: [
    {
      file: "data/rules/thailand/overlay.json",
      markets: ["TH_FDA"],
      sources: ["data/sources/thailand", "data/sources/asean"],
      citationPrefixes: ["Thailand "],
      gaps: [],
    },
  ],
};
