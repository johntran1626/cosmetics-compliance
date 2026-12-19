import type { MarketContract } from "../types";

/** Philippines national rules on top of the ASEAN Cosmetic Directive (overlay cards). Owned by the philippines agent. */
export const contract: MarketContract = {
  market: "PH_FDA",
  curatedAliasFiles: ["data/rules/philippines/curated-aliases.json"],
  entries: [
    {
      file: "data/rules/philippines/overlay.json",
      markets: ["PH_FDA"],
      sources: ["data/sources/philippines", "data/sources/asean"],
      citationPrefixes: ["Philippines "],
      gaps: [],
    },
  ],
};
