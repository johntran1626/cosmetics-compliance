import type { MarketContract } from "../types";

/** ASEAN Cosmetic Directive annexes and claims, member exceptions, Indonesia overlay. Owned by the asean agent: fix the gaps, then remove them from the lists below. */
export const contract: MarketContract = {
  market: "ASEAN_ACD",
  curatedAliasFiles: ["data/rules/asean/curated-aliases.json"],
  entries: [
    { file: "data/rules/asean/disease-claims.json", markets: ["ASEAN_ACD"], sources: ["data/sources/asean"], citationPrefixes: ["ASEAN Cosmetic Claim Guideline"], gaps: [] },
    { file: "data/rules/asean/annex-ii.json", markets: ["ASEAN_ACD"], sources: ["data/sources/asean"], citationPrefixes: ["ASEAN Cosmetic Directive Annex II"], gaps: [] },
    { file: "data/rules/asean/annex-iii.json", markets: ["ASEAN_ACD"], sources: ["data/sources/asean"], citationPrefixes: ["ASEAN Cosmetic Directive Annex III"], gaps: [] },
    { file: "data/rules/asean/annex-iv.json", markets: ["ASEAN_ACD"], sources: ["data/sources/asean"], citationPrefixes: ["ASEAN Cosmetic Directive Annex IV"],
      gaps: [],
      // The source prints "Aluminium, zinc, magnesium and calcium stearates" with its colour and
      // field-of-application cells ("White X") between the name's first and second line in both
      // pdftotext reading orders. Dropped for the name check only.
      dropSpans: /(?<=Aluminium, zinc,)\s+White\s+X(?=\s+magnesium and)/g,
      nameForms: [
        {
          from: /^CI ?(\d{5}(?::\d)?)( \(nano\))?$/,
          to: "$1$2",
          why: "Annex IV prints the Colour Index number alone in its own column ('10006', '77268:1', '77266 (nano)'); cards name it 'CI 10006' / 'CI10006' as labels do",
        },
      ],
    },
    { file: "data/rules/asean/annex-vi.json", markets: ["ASEAN_ACD"], sources: ["data/sources/asean"], citationPrefixes: ["ASEAN Cosmetic Directive Annex VI"], gaps: [] },
    { file: "data/rules/asean/annex-vii.json", markets: ["ASEAN_ACD"], sources: ["data/sources/asean"], citationPrefixes: ["ASEAN Cosmetic Directive Annex VII"], gaps: [] },
    { file: "data/rules/asean/claims.json", markets: ["ASEAN_ACD"], sources: ["data/sources/asean"], citationPrefixes: ["ASEAN Cosmetic Claim Guideline"], gaps: [] },
    { file: "data/rules/asean/member-exceptions.json", markets: ["SG_HSA", "MY_NPRA", "TH_FDA", "ID_BPOM", "PH_FDA", "VN_DAV", "BN_MOH", "KH_MOH", "LA_FDD", "MM_FDA"], sources: ["data/sources/asean"], citationPrefixes: ["ASEAN Cosmetic Directive Annex"], gaps: [] },
    { file: "data/rules/indonesia/overlay.json", markets: ["ID_BPOM"], sources: ["data/sources/indonesia", "data/sources/asean"], citationPrefixes: ["BPOM Reg. 25/2025", "ASEAN Cosmetic Directive Annex"], gaps: [],
      nameForms: [
        {
          from: /^HC (Red|Blue|Yellow|Orange|Violet|Brown|Green) (?:No\. ?)?(\d+)$/,
          to: "HC $1 No $2",
          why: "BPOM 25/2025 prints HC dye names as 'HC Red No 7' (no full stop); labels write the INCI 'HC Red No. 7' or 'HC Red 7'",
        },
      ],
    },
  ],
};
