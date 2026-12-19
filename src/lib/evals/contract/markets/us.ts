import type { MarketContract } from "../types";

/** US 21 CFR Part 700, 250.250 and color additives (Parts 73, 74, 82). Owned by the us agent. */
export const contract: MarketContract = {
  market: "US_FDA",
  curatedAliasFiles: ["data/rules/us/curated-aliases.json"],
  entries: [
    {
      file: "data/rules/us/cfr-prohibited-restricted.json",
      markets: ["US_FDA"],
      // eCFR Title 21 sections, plus 21 CFR 2.125 and 40 CFR part 82 subpart A (the class I ODS list
      // 700.23 points to via 2.125(a)) for the CFC chemical names and numbers.
      sources: ["data/sources/us"],
      citationPrefixes: ["21 CFR "],
      gaps: [],
      nameForms: [
        {
          from: /^4['′],5-Dibromosalicylanilide$/,
          to: "4'5-Dibromosalicylanilide",
          why: "21 CFR 700.15(a) prints dibromsalan's chemical name without the comma between the locants: 'DBS,4′5-dibromosalicylanilide'",
        },
        {
          from: /^Mechanically separated beef$/i,
          to: "Mechanically separated (MS) (Beef)",
          why: "21 CFR 700.27(a)(1) and (a)(3) print the term with its abbreviation: 'mechanically separated (MS) (Beef)'",
        },
      ],
    },
    {
      file: "data/rules/us/color-additives.json",
      markets: ["US_FDA"],
      sources: ["data/sources/us"],
      citationPrefixes: ["21 CFR "],
      gaps: [],
      nameForms: [
        {
          from: /^(.+) lakes other than aluminum$/,
          to: "$1",
          why: "The '-lakes' cards' target describes the non-aluminum lakes of a color listed in 74.xxxx; lakes are named from the listed color name (21 CFR 82.51(b), 82.1051(b)), which is the name checked",
        },
      ],
    },
  ],
};
