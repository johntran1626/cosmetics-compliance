import type { MarketContract } from "../types";

/** EU Regulation 1223/2009 Annexes II-VI (consolidated 18 May 2026). Owned by the eu agent. */
export const contract: MarketContract = {
  market: "EU_1223",
  curatedAliasFiles: ["data/rules/eu/curated-aliases.json"],
  entries: [
    { file: "data/rules/eu/disease-claims.json", markets: ["EU_1223"], sources: ["data/sources/eu"], citationPrefixes: ["EU 1223/2009 Article"], gaps: [] },
    {
      file: "data/rules/eu/annex-ii.json", markets: ["EU_1223"], sources: ["data/sources/eu"], citationPrefixes: ["EU 1223/2009 Annex II/"], gaps: [],
      // The Annex II build (ASEAN helper aliases_for) drops the "(INN)" / "(ISO)" markers from a printed
      // name to make its label aliases; these forms put the marker back where Annex II prints it.
      nameForms: [
        {
          from: /^([^();,[\]]+?)( and .*|, .*| \(.*|; .*)$/,
          to: "$1 (INN)$2",
          why: 'Annex II prints "(INN)" right after a common name; the build drops it from the alias ("Aminocaproic acid (INN) and its salts" gives "Aminocaproic acid and its salts").',
        },
        {
          from: /^([^();,[\]]+?)( and .*|, .*| \(.*|; .*)$/,
          to: "$1 (ISO)$2",
          why: 'Annex II prints "(ISO)" right after a pesticide\'s common name; the build drops it from the alias ("Mancozeb (ISO); manganese ..." gives "Mancozeb; manganese ...").',
        },
        {
          from: /^(.+ \([^()]+)\)(.*)$/,
          to: "$1 (INN))$2",
          why: 'Annex II prints "(INN)" inside the brackets after a short name ("... 3-oxide (Minoxidil (INN))"); the build drops it from the alias.',
        },
      ],
    },
    { file: "data/rules/eu/annex-iii.json", markets: ["EU_1223"], sources: ["data/sources/eu"], citationPrefixes: ["EU 1223/2009 Annex III/"], gaps: [] },
    {
      file: "data/rules/eu/annex-iv.json", markets: ["EU_1223"], sources: ["data/sources/eu"], citationPrefixes: ["EU 1223/2009 Annex IV/"], gaps: [],
      nameForms: [
        { from: /^CI ?(\d{5}(?::\d)?)$/i, to: "$1", why: 'Annex IV prints the colour index number on its own in the "Colour index Number" column (10006, 77268:1); the card names it "CI 10006" as labels do.' },
      ],
    },
    { file: "data/rules/eu/annex-v.json", markets: ["EU_1223"], sources: ["data/sources/eu"], citationPrefixes: ["EU 1223/2009 Annex V/"], gaps: [] },
    { file: "data/rules/eu/annex-vi.json", markets: ["EU_1223"], sources: ["data/sources/eu"], citationPrefixes: ["EU 1223/2009 Annex VI/"], gaps: [] },
  ],
};
