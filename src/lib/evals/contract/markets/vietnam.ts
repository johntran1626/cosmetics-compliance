import type { MarketContract } from "../types";

/** Vietnam national rules on top of the ASEAN Cosmetic Directive (overlay cards). Owned by the vietnam agent. */
export const contract: MarketContract = {
  market: "VN_DAV",
  curatedAliasFiles: ["data/rules/vietnam/curated-aliases.json"],
  entries: [
    {
      file: "data/rules/vietnam/overlay.json",
      markets: ["VN_DAV"],
      sources: ["data/sources/vietnam", "data/sources/asean"],
      citationPrefixes: ["Vietnam "],
      gaps: [],
    },
  ],
};
