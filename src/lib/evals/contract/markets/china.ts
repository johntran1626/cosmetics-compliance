import type { MarketContract } from "../types";

/** China IECIC 2021, STSC 2015 (with amendments) and claims rules. Owned by the china agent: fix the gaps, then remove them from the lists below. */
export const contract: MarketContract = {
  market: "CN_NMPA",
  curatedAliasFiles: ["data/rules/china/curated-aliases.json"],
  entries: [
    { file: "data/rules/china/iecic.json", markets: ["CN_NMPA"], sources: ["data/sources/china"], citationPrefixes: ["IECIC 2021/"], gaps: [] },
    { file: "data/rules/china/stsc-table-1.json", markets: ["CN_NMPA"], sources: ["data/sources/china"], citationPrefixes: ["China STSC 2015 Table 1/"], gaps: [] },
    { file: "data/rules/china/stsc-table-2.json", markets: ["CN_NMPA"], sources: ["data/sources/china"], citationPrefixes: ["China STSC 2015 Table 2/"], gaps: [] },
    {
      file: "data/rules/china/stsc-tables-3-7.json", markets: ["CN_NMPA"], sources: ["data/sources/china"], citationPrefixes: ["China STSC 2015 Table "], gaps: [],
      // Two name cells run over a page break, so the PDF text never prints them in one piece.
      nameForms: [
        {
          from: /^(对苯二亚甲基二樟脑磺酸及)其盐类$/,
          to: "$1",
          why: "Table 5 #25's Chinese name cell breaks across PDF pages 128-129 after 及; 其盐类 heads the next page, after the repeated table header.",
        },
        {
          from: /^(颜料白 19天然水合硅酸铝,.*石英砂,) ?云母等等\.属于杂质\)$/,
          to: "$1",
          why: "Table 6 #119's Chinese name cell breaks across PDF pages 145-146 after 石英砂; 云母等等.属于杂质) heads the next page, after the repeated table header.",
        },
      ],
    },
    { file: "data/rules/china/claims.json", markets: ["CN_NMPA"], sources: ["data/sources/china"], citationPrefixes: ["NMPA 2021 No.49", "NMPA 2021 No.77", "China "], gaps: [] },
  ],
};
