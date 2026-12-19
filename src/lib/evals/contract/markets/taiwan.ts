import type { MarketContract } from "../types";

/**
 * Taiwan TFDA ingredient lists and claims rules.
 * The ingredient lists take extra English names through a CAS bridge to the ASEAN and China cards
 * (scripts/ingest_taiwan_prohibited.py cas_bridge); those names are checked against the official
 * lists the bridged cards are built from: the ASEAN Annexes and China's STSC 2015.
 */
const TW = "data/sources/taiwan";
const BRIDGE = [TW, "data/sources/asean/annexes-2026-06.pdf", "data/sources/china/stsc-2015.pdf"];

export const contract: MarketContract = {
  market: "TW_TFDA",
  curatedAliasFiles: ["data/rules/taiwan/curated-aliases.json"],
  entries: [
    { file: "data/rules/taiwan/prohibited.json", markets: ["TW_TFDA"], sources: BRIDGE, citationPrefixes: ["Taiwan "], gaps: [] },
    { file: "data/rules/taiwan/restricted.json", markets: ["TW_TFDA"], sources: BRIDGE, citationPrefixes: ["Taiwan "], gaps: [] },
    { file: "data/rules/taiwan/preservatives.json", markets: ["TW_TFDA"], sources: BRIDGE, citationPrefixes: ["Taiwan "], gaps: [] },
    { file: "data/rules/taiwan/sunscreens.json", markets: ["TW_TFDA"], sources: BRIDGE, citationPrefixes: ["Taiwan "], gaps: [] },
    { file: "data/rules/taiwan/colorants.json", markets: ["TW_TFDA"], sources: [TW], citationPrefixes: ["Taiwan "], gaps: [] },
    { file: "data/rules/taiwan/claims.json", markets: ["TW_TFDA"], sources: [TW], citationPrefixes: ["Taiwan "], gaps: [] },
  ],
};
