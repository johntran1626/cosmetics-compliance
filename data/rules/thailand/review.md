# Thailand (TH_FDA): national overlay review

Built 2026-12-18 by `scripts/ingest_thailand_overlay.py` (5 cards in `overlay.json`, 1 decision item in
`data/decisions/items/thailand.json`). TH_FDA was already live and inherits every ASEAN card; these
cards replace or add to that only where the Thai text differs.

## Sources (Thai FDA cosmetics division, https://cosmetic.fda.moph.go.th/interesting-law/category/cosmetic-laws)

All under the Cosmetic Act B.E. 2558 (2015). Saved in `data/sources/thailand/`.

| Instrument | Latest amendment in force | Files |
|---|---|---|
| MoPH Notification on prohibited substances B.E. 2566 (2023) | No. 6 B.E. 2569, Royal Gazette 12 June 2026 | `prohibited-2566*.pdf` (signed text + FDA searchable annex), `prohibited-2567-no2/no3`, `-2568-no4/no5`, `-2569-no6` |
| MoPH Notification on restricted substances (names, quantities, conditions) B.E. 2561 (2018), Royal Gazette 8 June 2018 | No. 9 B.E. 2568, in force 25 Dec 2025 | `restricted-2561.pdf`, `restricted-2562-no2` ... `restricted-2568-no9` |
| MoPH Notification on sunscreen agents B.E. 2562 (2019), Royal Gazette 29 March 2019 | No. 7 B.E. 2568 (octocrylene only) | `sunscreen-2562*.pdf` ... `sunscreen-2568-no7` |
| MoPH Notification on prohibited cosmetic characteristics (No. 2) B.E. 2562 (plastic microbeads), in force 1 Jan 2020 | - | `characteristics-2562-no2-microbeads.pdf` |
| Thai FDA explanatory note on the 10 notifications of 24 Dec 2025 (updated 18 May 2026) | - | `explanatory-note-2568-12-24.pdf` |

Text quality: the 2018-2023 files extract cleanly. The Royal Gazette files from 2024 on
(prohibited No. 2-6, restricted No. 8-9, sunscreen No. 5-7) have a broken Thai font: English names,
CAS numbers and percentages extract, Thai words do not. Quotes therefore come from the clean files;
the explanatory note confirms that No. 9 restated the hydrogen peroxide entry without changing fields
or limits.

## Differences from ASEAN that change a verdict (cards)

| Card | Thai rule | ASEAN | Replaces |
|---|---|---|---|
| th-char-2562-2-microbeads | Rinse-off cosmetics with plastic microbeads (< 5 mm, solid, insoluble, non-degradable, for scrubbing) may not be made, imported or sold (from 1 Jan 2020). BANNED with condition → WARN | no rule | - |
| th-restricted-2561-154 | Glycolic / lactic acid: home-use skin products 10%, physician-only skin products 30%, other products no limit. Cap 30% in SKIN_CARE | no numeric cap; 10-20% professional tier; >20% for medical practitioners ("For Thailand only: >20%-30%") | asean-iii-a6 |
| th-restricted-2561-10 | Hydrogen peroxide: hair 12%, skin 4%, nail hardener 2%, oral 0.1%, dentist-dispensed tooth whitening 6% (sold only to dentists). No tier above 6% | up to 35% by dentists ("Thailand Only: ... >6% ... regulated as Medical Device") | asean-iii-12 |
| th-sunscreen-2562-16 | 4-Methylbenzylidene camphor allowed as a sunscreen agent, max 4% | banned (Annex II/1723, 2026-1) | asean-ii-1723 |
| th-sunscreen-2562-2 | Homosalate max 10%, any product | 7.34%, face products only, not propellant sprays (Annex VII/3) | asean-vii-3 |

The last two follow the Thai list as printed, which Thai FDA enforces today; whether Thailand should
follow it or the newer ASEAN text is decision item `th-q-sunscreens-asean-ahead` (until decided they
show WARN "Not yet verified").

## Checked and found the same as ASEAN (no card)

Method: a scratch script matched entries by CAS number and name and compared the percentages; every
entry it flagged was then read by hand. This is a careful comparison, not a clause-by-clause legal
review of every amendment.

- Prohibited list: all 1,709 Thai entries (2023 list + No. 2-6) have an ASEAN Annex II counterpart
  (DEET, deoxyarbutin, theophylline, silver nitrate and the 2025-2026 additions included); the 29 the
  script could not pair were paired by hand (wording or CAS differences, or Thai "except substances in
  the restricted-substances notification" entries that mirror ASEAN Annex III).
- Restricted list (2018 + No. 2-9): apart from 154 and 10 above, the flagged differences are ASEAN
  updates Thailand has since adopted by amendment (fluorides, Tagetes, piroctone olamine, silver
  nitrate removed, hydrogen peroxide restated, silver zinc zeolite and methyl N-methylanthranilate
  added from 22 June 2026).
- Colorants (B.E. 2564 + No. 2-3): every ASEAN Annex IV CI number is on the Thai list.
- Preservatives (B.E. 2561 + No. 2-6): no difference that changes a verdict was found; chlorophene and
  chloroacetamide were removed in No. 6 (2025) as they are now prohibited, as in ASEAN.
- Sunscreens: other entries match ASEAN Annex VII (octocrylene 9% sprays / 10% others from No. 7).

## Differences not loaded as cards (noted)

- **ASEAN bans not yet in the Thai prohibited list**: benzophenone (II/1703), trimethylolpropane
  triacrylate (II/1721), phenacetin (II/1722), miconazole (II/1724), bifonazole (II/1725), clotrimazole
  (II/1726), thiabendazole (II/1727), tioconazole (II/1728). The Thai list simply has no entry (no
  contrary Thai text), so TH keeps the inherited ASEAN ban. Open question for review, not a card.
- **Impurity tolerances** printed in the Thai prohibited list (intentional use stays banned, as in
  ASEAN): arsenic 5 ppm, cadmium 3 ppm, mercury 1 ppm, lead 20 ppm, 1,4-dioxane 10 ppm (No. 2),
  acrylamide 0.1 ppm leave-on body / 0.5 ppm other, diethylene glycol 0.1%, D4 0.1% (No. 6). Listed
  under "Not checked" for TH (registry).
- **Export-only exceptions** (aminocaproic acid toothpaste, Basic Violet 10 and diethanolamine hand
  wash, silver nitrate black hair dye): export only, still banned for sale in Thailand.
- Alcohol hand-sanitising products (characteristics notification B.E. 2563): a product rule, not an
  ingredient rule; listed under "Not checked".
