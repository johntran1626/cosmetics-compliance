# Saudi Arabia (SA_SFDA): SFDA cosmetic ingredient lists, review notes

Status: ACTIVE (switched on 2026-12-20). Built 2026-12-18 by `scripts/ingest_saudi_rules.py` (+ `scripts/saudi_pdf_tables.py`;
files downloaded by `scripts/saudi_fetch_lists.py`). Generated details are in `parse-report.md`.

## Source (official, saved in `data/sources/saudi/`)

| File | What it is | From |
|---|---|---|
| `sfda-prohibited-ingredients-2026-12-19.pdf` | SFDA Cosmetics Prohibited Ingredients (70 pages) | oldsfda.sfda.gov.sa `/file/prohibited-ingredients-list` |
| `sfda-restricted-substances-2026-12-19.pdf` | SFDA Cosmetics Restricted Components (107 pages) | `/file/get-restricted-substances` |
| `sfda-allowed-colorants-2026-12-19.pdf` | SFDA Colorants Allowed in Cosmetics Products | `/file/get-allowed-colorants` |
| `sfda-allowed-preservatives-2026-12-19.pdf` | SFDA Preservatives Allowed in Cosmetics Products | `/file/get-allowed-preservatives` |
| `sfda-allowed-uv-filters-2026-12-19.pdf` | SFDA UV filters Allowed in Cosmetics Products | `/file/get-allowed-uv-filters` |
| `implementing-regulation-cosmetic-products-law.pdf` | Implementing Regulation of the Cosmetic Products Law (English translation) | sfda.gov.sa `sites/default/files/2021-03/...` |

- Legal basis: Implementing Regulation, Article Four: "The Authority shall determine illegal and restricted use
  substances in cosmetic products and publish them on its website", updated "periodically or whenever the need arises".
- SFDA keeps the lists as live database tables (sfda.gov.sa > Information Lists > cosmetics) and generates each PDF
  on request; the files carry no amendment date, only the day generated ("Saturday, December 19, 2026", Saudi time;
  downloaded 18 Dec 2026 US time). So `effectiveDate` is 2026-12-18 (the lists in force when read), `lastVerified`
  2026-12-18, `sourceUrl` the download link of each list.
- The www.sfda.gov.sa list pages show the same entries 10 at a time; their English detail pages miss fields the
  Arabic ones have (e.g. octinoxate's 10%), so the PDFs are used. The PDFs cut some long cells (e.g. UV 3 field
  "... propellent spr"); the reading copes (field text only), nothing is read from a cut-off number.
- SFDA.CO/GSO 1943:2024 (the technical regulation SFDA cites alongside the lists) is a standard sold by SASO/GSO:
  not bought, not used. Nothing in these cards depends on it.
- What SFDA adopts from the EU: the lists use EU 1223/2009 annex numbers and wording. The prohibited list has EU
  Annex II up to 1751 (the EU's 2024-2025 amendments, incl. 2025/877: 4-MBC, TPO, dibutyltin compounds) but not
  EU 1752-1767 (EU 2026/78 and 2026/909). It is SFDA's own list, not an adoption by reference, so every quote comes
  from the SFDA files; `data/sources/eu` is a source for bridged names only.

## Cards (2,325)

Prohibited 1,720 · Restricted 364 · Colorants 154 · Preservatives 53 · UV filters 34.
Not carded: 20 + 3 + 1 rows printed "Moved or deleted"; prohibited 1539-1542 (petroleum/coal-tar contaminant
categories, in notCovered, as for the EU).

How it is read: each SFDA row is handed to the EU build's own annex functions (`scripts/ingest_eu_annexes.py`,
imported, unchanged) in the EU column order, so the approved EU/ASEAN readings apply to SFDA's wording. Columns SFDA
does not print stay empty, except the glossary/INCI column of the restricted, preservative and UV lists, which takes
the bridged EU entry's names. Saudi-only adjustments (each listed in parse-report.md):
- A maximum printed as a bare number (25 entries, e.g. UV 2 "0.06", UV 8 "0.05", preservative 34 "0.01",
  restricted 379 "0.15") is not read as a limit: the card WARNs and shows the figure (decision item).
- Spaces added around list markers ("(a) 0.5%(b) 0.2%"), "(see note 4)" read as the EU's "(4)".
- Colorant field "Rinse-off product" and "... applied on the mucous membranes" read as the EU wording (5 entries).
- Prohibited "with exception of" (no "the", 191 and 248) read as an exception (WARN), as the EU's wording.
- Preservatives whose Other column says "For use other than as a preservative, see Annex III" get no cap (7), as
  the EU's footnote does.
- UV names printed "chemical / INN" give the INN as a name too (e.g. "Octinoxate").

## Differences from the EU annexes (EU consolidated 18 May 2026)

- Saudi-only entries: prohibited 1752 Haram animal substances (pigs, donkeys, dogs ...); restricted 379 azelaic
  acid ("0.15"), 380 urea (10%, more in bath products), 381 alpha-hydroxy acids (10%, pH >= 3.5).
- EU entries SFDA does not have: Annex II 1752 (multi-walled carbon nanotubes; SFDA uses 1752 for its own entry)
  and 1753-1767; Annex III 233, 268 (as numbered by the EU; SFDA lists Basic Red 51 as 168), 379-386 (silver,
  hexyl salicylate, aluminium, acetylated vetiver, HC Blue 18, hydroxypropyl-p-phenylenediamine, HC Yellow 16,
  HC Red 18); Annex V/61.
- 4-methylbenzylidene camphor: banned (prohibited 1730) and still an allowed UV filter at 4% (UV 18); both
  findings show, the product FAILs (decided 2026-12-20: the later ban applies; UV 18 is superseded by 1730). TPO (1731) has no restricted entry left, as in the EU.
- Silver zinc zeolite (1597) is a plain ban: the EU's exception points to Annex V/61, which SFDA does not have.
- Perboric acid salts 1398-1399 are still prohibited by SFDA (no current EU entry with these numbers).
- 25 bare-number maxima (above) where the EU has a % cap; restricted 323 prints "(a) 0,1 (b) 0,2 %" (no unit on
  the first), read as text; restricted 260 says oxidative where the EU says non-oxidative; restricted 222-237 and
  267 print "hair day products" or other wording the field reading doesn't know, so they apply to every category
  (WARN). Full list: parse-report.md, "reads differently from EU".

## Names

SFDA names as printed (wrapped lines joined; a line ending in "-" joins without a space), footnote marks and
"(see note n)" dropped. English INCI/glossary names by CAS bridge to the saved EU text (same number and
overlapping CAS, colorants the same CI number or chemical name, else the one EU entry with the same CAS set);
2,312 of 2,325 cards are bridged. A same-numbered EU entry with no CAS on either side is used only when the names
share half their words (stops prohibited 1752 taking the EU's carbon-nanotube names). Names the contract can't
find in the saved sources are dropped (66). No curated aliases.

## Rule contract

`npm run -s contract:report -- data/rules/saudi`: QUOTES 0, LIMIT 0, NAMES 0; no gaps. Quotes are checked against
the SFDA files only by the build script. Name forms (saudi.ts): the EU's "(INN)"/"(ISO)" and "; " forms, and the
bare CI number.

## Decision items (data/decisions/items/saudi.json), all approved as suggested 2026-12-20

- `sa-q-bare-number-limits`: bare-number maxima stay WARN with SFDA's printed figure (25 cards).
- `sa-q-colorant-positive-list`: unlisted CI numbers WARN ("check with SFDA"); `positiveLists` outcome WARN.
- `sa-q-preservative-uv-positive-lists`: unlisted preservatives/UV filters stay "Not checked".
- `sa-q-prohibited-and-allowed`: 4-MBC FAILs: prohibited 1730 is later and supersedes UV 18.
- `sa-q-haram-animal-substances`: prohibited 1752 stays "Not checked" (check supplier certificates).
