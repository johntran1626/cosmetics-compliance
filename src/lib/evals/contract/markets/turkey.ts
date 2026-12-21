import type { MarketContract, NameForm } from "../types";

// English names come from the EU annexes by CAS bridge (scripts/ingest_turkey_annexes.py): the EU entry
// with the same reference number and overlapping CAS numbers, else the EU entry with exactly the same
// CAS numbers. So the saved EU text is a source for names too (data/rules/turkey/review.md).
const SOURCES = ["data/sources/turkey", "data/sources/eu"];

/** The EU contract's name forms (markets/eu.ts), for names bridged from EU Annex II cards. */
const EU_BRIDGED_FORMS: NameForm[] = [
  { from: /; /g, to: " ", why: "Bridged from an EU Annex II card, which joins the lines of one printed name cell with \"; \"." },
  ...["INN", "ISO"].flatMap((m) => [
    {
      from: /^([^();,[\]]+?)((?: and|,) its\b.*| \(.*|; .*)$/,
      to: `$1 (${m})$2`,
      why: `Bridged from an EU Annex II card: EU Annex II prints "(${m})" right after a common name; the EU build drops it from the alias.`,
    },
    {
      from: /^(.+ \([^()]+)\)(.*)$/,
      to: `$1 (${m}))$2`,
      why: `Bridged from an EU Annex II card: EU Annex II prints "(${m})" inside the brackets after a short name; the EU build drops it from the alias.`,
    },
  ]),
];

const CI_FORM: NameForm = {
  from: /^CI ?(\d{5}(?::\d)?(?: \(nano\))?)$/i,
  to: "$1",
  why: "Annex IV prints the colour index number on its own in column c (\"77491\", \"77266 (nano)\"); the card names it \"CI 77491\" as labels do.",
};

// Limits: Turkish prints the percent sign before the number ("% 0,5"); statesLimit() reads both orders.

/** Turkey Cosmetics Regulation annexes (TİTCK). Owned by the turkey agent. */
export const contract: MarketContract = {
  market: "TR_TITCK",
  curatedAliasFiles: ["data/rules/turkey/curated-aliases.json"],
  entries: [
    { file: "data/rules/turkey/disease-claims.json", markets: ["TR_TITCK"], sources: ["data/sources/turkey"], citationPrefixes: ["Turkey Cosmetics Regulation Article"], gaps: [] },
    { file: "data/rules/turkey/annex-ii.json", markets: ["TR_TITCK"], sources: SOURCES, citationPrefixes: ["Turkey Cosmetics Regulation Annex II/"], gaps: [], nameForms: EU_BRIDGED_FORMS },
    { file: "data/rules/turkey/annex-iii.json", markets: ["TR_TITCK"], sources: SOURCES, citationPrefixes: ["Turkey Cosmetics Regulation Annex III/"], gaps: [], nameForms: EU_BRIDGED_FORMS },
    { file: "data/rules/turkey/annex-iv.json", markets: ["TR_TITCK"], sources: SOURCES, citationPrefixes: ["Turkey Cosmetics Regulation Annex IV/"], gaps: [], nameForms: [CI_FORM, ...EU_BRIDGED_FORMS] },
    { file: "data/rules/turkey/annex-v.json", markets: ["TR_TITCK"], sources: SOURCES, citationPrefixes: ["Turkey Cosmetics Regulation Annex V/"], gaps: [], nameForms: EU_BRIDGED_FORMS },
    { file: "data/rules/turkey/annex-vi.json", markets: ["TR_TITCK"], sources: SOURCES, citationPrefixes: ["Turkey Cosmetics Regulation Annex VI/"], gaps: [], nameForms: EU_BRIDGED_FORMS },
  ],
};
