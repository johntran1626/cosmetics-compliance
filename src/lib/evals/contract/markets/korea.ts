import type { MarketContract } from "../types";

// English names on Annex 1/2 cards come from the CAS bridge (PROGRESS.md "CAS bridge"): names of
// ASEAN Annex II/III/VI/VII and China STSC Table 1 cards with the same CAS numbers, so those saved
// sources are listed too. Curated (CosIng-verified) names are in curated-aliases.json.
const BRIDGE = ["data/sources/korea", "data/sources/asean", "data/sources/china"];
const INN_FORM = {
  from: /^(\S.*?) and its salts$/,
  to: "$1 (INN) and its salts",
  why: "Bridged from ASEAN Annex II, which prints the INN marker before the group words (\"Guanethidine (INN) and its salts\"); the ASEAN card name drops \"(INN)\"",
};

/** Korea MFDS Safety Standards, colorants and claims rules. Owned by the korea agent: fix the gaps, then remove them from the lists below. */
export const contract: MarketContract = {
  market: "KR_MFDS",
  curatedAliasFiles: ["data/rules/korea/curated-aliases.json"],
  entries: [
    { file: "data/rules/korea/annex-1.json", markets: ["KR_MFDS"], sources: BRIDGE, citationPrefixes: ["Korea MFDS Safety Standards Annex 1"], gaps: [], nameForms: [INN_FORM] },
    { file: "data/rules/korea/annex-2.json", markets: ["KR_MFDS"], sources: BRIDGE, citationPrefixes: ["Korea MFDS Safety Standards Annex 2"], gaps: [], nameForms: [INN_FORM] },
    { file: "data/rules/korea/colorants.json", markets: ["KR_MFDS"], sources: ["data/sources/korea"], citationPrefixes: ["Korea MFDS Colorant Notice"], gaps: [] },
    { file: "data/rules/korea/claims.json", markets: ["KR_MFDS"], sources: ["data/sources/korea"], citationPrefixes: ["Korea "], gaps: [] },
  ],
};
