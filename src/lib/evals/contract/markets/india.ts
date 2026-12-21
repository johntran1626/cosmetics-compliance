import type { MarketContract } from "../types";

/** India Cosmetics Rules 2020 and BIS IS 4707 Parts 1-4. Owned by the india agent: fix the gaps, then remove them from the lists below. */
export const contract: MarketContract = {
  market: "IN_CDSCO",
  curatedAliasFiles: ["data/rules/india/curated-aliases.json"],
  entries: [
    { file: "data/rules/india/disease-claims.json", markets: ["IN_CDSCO"], sources: ["data/sources/india"], citationPrefixes: ["India Cosmetics Rules 2020 Rule"], gaps: [] },
    {
      file: "data/rules/india/rules-2020.json",
      markets: ["IN_CDSCO"],
      sources: ["data/sources/india"],
      citationPrefixes: ["India Cosmetics Rules 2020"],
      gaps: [],
      dropLines: /BSB Edge/i,
      nameForms: [
        {
          from: /^(?:Lead|Arsenic) compounds \(for colouring\)$/,
          to: "lead and arsenic compounds for the purpose of colouring",
          why: "Rule 39(6) names both elements in one phrase, \"lead and arsenic compounds for the purpose of colouring cosmetics\"; each card's target is one element of it with the purpose in brackets",
        },
        {
          from: /^Fluoride \(toothpaste\)$/,
          to: "toothpaste containing fluoride",
          why: "Rule 38 is headed \"Special provisions relating to toothpaste containing fluoride\"; the card's target is that fluoride with the product in brackets",
        },
      ],
    },
    {
      file: "data/rules/india/is4707-part1-colourants.json",
      markets: ["IN_CDSCO"],
      sources: ["data/sources/india"],
      citationPrefixes: ["India IS 4707 Part 1/"],
      gaps: [],
      dropLines: /BSB Edge/i,
      nameForms: [
        {
          from: /^CI (\d{5}(?::\d)?)$/,
          to: "$1",
          why: "IS 4707 Part 1 prints the Colour Index number in its own column (\"Colour Index No.\") without the letters CI",
        },
      ],
    },
    {
      file: "data/rules/india/is4707-part2-annex-a-prohibited.json",
      markets: ["IN_CDSCO"],
      sources: ["data/sources/india"],
      citationPrefixes: ["India IS 4707 Part 2 Annex A/"],
      gaps: [],
      // Annex A prints the CAS number and the INN/ISO markers inside the entry ("Aminocaproic acid (*) and
      // its salts", "Dinoseb (CAS No. 88-85-7), its salts and esters"); card names leave them out. Also
      // dropped for names: footnote markers before a "[n]" ("monohydrate6) [3]", A/1403), and the page
      // header, page number and download-stamp prefix that split an entry across pages (A/1497).
      dropSpans: new RegExp(
        [
          String.raw`\(?\s*CAS\s+No\.?[^()]*(?:\([^()]*\)[^()]*)*\)`,
          String.raw`\((?:\*|ISO|INNM?|INCI)\)`,
          String.raw`-\s*ISO\b`,
          String.raw`(?<=[a-z])\d\)(?=\s*\[\d)`,
          String.raw`^IS 4707 \(Part 2\) : 2025\n\d+\n`,
          String.raw`^.*?\(\S+@\S+\)\s*(?:\d{1,3}\.){3}\d{1,3}\.?`,
        ].join("|"),
        "gim",
      ),
      dropLines: /BSB Edge/i,
      nameForms: [
        {
          from: /^([A-Z][a-z]+ [a-z]+) \(/,
          to: "$1 L. (",
          why: "Annex A prints the botanical author \"L.\" (Linnaeus) after the species name (\"Croton tiglium L. (oil)\"); names leave author abbreviations out",
        },
        {
          from: /^(Thevetia neriifolia),/,
          to: "$1 Juss.,",
          why: "Annex A/316 prints the botanical author \"Juss.\" after the species name; names leave author abbreviations out",
        },
      ],
    },
    {
      file: "data/rules/india/is4707-part2-annex-b-restricted.json",
      markets: ["IN_CDSCO"],
      sources: ["data/sources/india"],
      citationPrefixes: ["India IS 4707 Part 2 Annex B/"],
      gaps: [],
      dropLines: /BSB Edge/i,
    },
    {
      file: "data/rules/india/is4707-part3-preservatives.json",
      markets: ["IN_CDSCO"],
      sources: ["data/sources/india"],
      citationPrefixes: ["India IS 4707 Part 3/"],
      gaps: [],
      dropLines: /BSB Edge/i,
    },
    {
      file: "data/rules/india/is4707-part4-uv-filters.json",
      markets: ["IN_CDSCO"],
      sources: ["data/sources/india"],
      citationPrefixes: ["India IS 4707 Part 4/"],
      gaps: [],
      limitUnitHeader: {
        quote: "Maximum Authorized Concentration, Percent",
        why: "Table 1 prints the unit (percent) only in this column heading; each row gives the cap as a bare number (\"6\", \"8 (as acid)\")",
      },
      dropLines: /BSB Edge/i,
    },
  ],
};
