import type { MarketContract, NameForm } from "../types";

// SFDA's lists are read with the EU build's readings (scripts/ingest_saudi_rules.py). English INCI and
// glossary names come from the EU annexes by CAS bridge (same reference number and overlapping CAS
// numbers, else the EU entry with exactly the same CAS numbers; colorants: the same colour index
// number), so the saved EU text is a source for names too (data/rules/saudi/review.md). Every card's
// quotes come from the saved SFDA files only (checked by the build script).
const SOURCES = ["data/sources/saudi", "data/sources/eu"];

/** The EU contract's name forms (markets/eu.ts): SFDA prints the EU's Annex II names, "(INN)" and all. */
const INN_FORMS: NameForm[] = [
  { from: /; /g, to: " ", why: "The EU reading joins the lines of one printed name cell with \"; \" (SFDA prints an entry over several rows, e.g. prohibited 38)." },
  ...["INN", "ISO"].flatMap((m) => [
    {
      from: /^([^();,[\]]+?)((?: and|,) its\b.*| \(.*|; .*)$/,
      to: `$1 (${m})$2`,
      why: `SFDA prints "(${m})" right after a common name, as EU Annex II does; the EU reading drops it from the alias.`,
    },
    {
      from: /^(.+ \([^()]+)\)(.*)$/,
      to: `$1 (${m}))$2`,
      why: `SFDA prints "(${m})" inside the brackets after a short name, as EU Annex II does; the EU reading drops it from the alias.`,
    },
  ]),
];

const CI_FORM: NameForm = {
  from: /^CI ?(\d{5}(?::\d)?(?: \(nano\))?)$/i,
  to: "$1",
  why: "Names bridged from EU Annex IV, which prints the colour index number on its own (\"77491\"); the card names it \"CI 77491\" as labels do.",
};

/** Saudi Arabia: SFDA's published cosmetic ingredient lists (Implementing Regulation Article Four). Owned by the saudi agent. */
export const contract: MarketContract = {
  market: "SA_SFDA",
  curatedAliasFiles: ["data/rules/saudi/curated-aliases.json"],
  entries: [
    { file: "data/rules/saudi/disease-claims.json", markets: ["SA_SFDA"], sources: ["data/sources/saudi"], citationPrefixes: ["Saudi Arabia Cosmetic Products Law Implementing Regulation"], gaps: [] },
    {
      file: "data/rules/saudi/rules.json",
      markets: ["SA_SFDA"],
      sources: SOURCES,
      citationPrefixes: ["Saudi Arabia "],
      gaps: [],
      nameForms: [CI_FORM, ...INN_FORMS],
    },
  ],
};
