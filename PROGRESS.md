# Progress Log — Cosmetics Compliance v2

## Current Step
- **Active:** Asia + Southeast Asia expansion. Phase 1 (ASEAN) live 2026-12-18; Phase 2 (China) live 2026-12-18; 2.3 China claims approved; Phase 3: Japan data loaded (PLANNED, awaiting review 3.1); Korea next
- **Mode:** delivery. Approval gates are marked 🔒 (rules in `CLAUDE.md`)

## Completed
- [x] Workspace initialized with Next.js 15, TypeScript (strict), Zod, and Vitest boilerplate
- [x] Operating rules codified in `CLAUDE.md`, `GEMINI.md` and `.agents/rules/coaching-workflow.md`
- [x] 2026-12-18: Switched from coaching mode to delivery mode
- [x] `FEATURE_MAP.md` created
- [x] `./scripts/check.sh` configured and verified
- [x] Step 1: Compliance input/output schemas (`src/lib/schemas/compliance.ts`)
- [x] Step 2: Regulatory ingestion & chunking pipeline (`src/lib/rag/ingest.ts`)
- [x] Step 3: Retrieval module (`src/lib/rag/retrieve.ts`)
- [x] Step 4: Grounded compliance evaluator (`src/lib/ai/evaluate.ts`)
- [x] Step 5: API route (`src/app/api/check/route.ts`)
- [x] Step 6: Frontend compliance checker UI (`src/app/page.tsx` + `src/app/layout.tsx`)
- [x] Step 7: Automated evals harness & tests (`src/lib/evals/run.ts`, `src/lib/evals/run.test.ts`)
- [x] Complete `docs/SCOPE_GUIDE.md` for S, C, O, P, and E
- [x] 2026-12-17: Replaced SCOPE with the Done → Delegate → Check loop (`docs/WORKFLOW_GUIDE.md`); `SCOPE_GUIDE.md` removed

## Plan: Asia + Southeast Asia expansion

### 🔒 Decisions needed up front (one batch)
- [ ] Market priority: default ASEAN → China → Japan/Korea → Taiwan/India
- [ ] Budget for live-LLM eval runs and paid scraping (default: free tiers only)
- [ ] Who signs off on rule cards before they ship (default: user reviews batched lists; recommend a qualified regulatory reviewer before real customers rely on verdicts)

### Phase 0: Multi-market foundation ✅ 2026-12-18 (22 tests pass; original 5 evals unchanged)
- [x] 0.1 Market registry: replace the `MarketSchema` enum with a config (id, name, parent region, policy) so countries can inherit a regional base (e.g. `ID_BPOM` → `ASEAN_ACD`)
- [x] 0.2 Market policy `unlistedIngredient: PASS | WARN | FAIL` (positive-list markets such as China flag unknown ingredients)
- [x] 0.3 Rule cards: add `aliases`, `maxConcentrationPct`, `appliesTo` (leave-on/rinse-off), `sourceUrl`, `effectiveDate`, `lastVerified`
- [x] 0.4 Input: optional `concentrationPct` per ingredient + `productType`; ingredients become objects (strings still accepted)
- [x] 0.5 Claim outcomes: add `RECLASSIFIES` (quasi-drug / special / functional cosmetic) next to BANNED/ALLOWED
- [x] 0.6 Retrieval + evaluator: alias matching, concentration checks, unknown-ingredient findings, inheritance of regional cards
- [x] 0.7 Verdict gets `notCovered[]` (notification, PIF, labeling language, halal) so a PASS isn't read as full clearance
- [x] 0.8 Break-it tests: synonyms, unknown ingredient, over-limit concentration, reworded claims, prompt injection, bad JSON

- Notes: markets live in `src/lib/markets/registry.ts`; only ACTIVE markets are accepted as input (PLANNED ones return 400 so they can't give a false PASS). Ingredient matching is now exact/alias only. LLM verdicts are rejected if they cite anything not retrieved, and can never be milder than the rule-based verdict.
- 🔒 Review item: seed card `eu-salicylic-acid-limit` text may not match EU Annex III/98 (verify limits before adding structured `limits`).

### Phase 1: ASEAN (one directive, 10 countries). ASEAN stays PLANNED until all steps are done
- Sources: official ACD annexes v2026-1 (22 June 2026, via HSA Singapore) + claims guideline, saved in `data/sources/asean/`
- [x] 1.1 Golden cases written first: `ASEAN_GOLDEN_CASES` in `src/lib/evals/run.ts` (36 pass; none pending)
- [x] 1.2a Annex II (banned) parsed: `scripts/ingest_asean_annex_ii.py` → `data/rules/asean/annex-ii.json` (1,724 cards). Parse report: `data/rules/asean/annex-ii-review.md`
- [x] 1.2b Approved 2026-12-18: conditional bans (527) → WARN "banned unless" with the official entry; combined "X and Y" entries split into separate names. Parser fixes: merged rows split by line, 8 "Entry deleted" rows skipped, footnote markers stripped. Now 1,716 cards
- [x] 1.2c Approved 2026-12-18: group entries (1442, 1539–1542: petroleum/coal-tar/natural-gas derivatives by benzene or benzo[a]pyrene content): added as a `notCovered` line on every ASEAN verdict
- [x] 1.3a Annex III (restricted) parsed: `scripts/ingest_asean_annex_iii.py` → `data/rules/asean/annex-iii.json` (229 cards; every source ref accounted for, 14 blank in source). 18 have structured limits (leave-on/rinse-off %), each checked against the official text; the rest WARN with the full official conditions. 6 golden cases pass
- [x] 1.3b Product category input: 17 categories (`ProductCategorySchema`), optional in API and UI. 158 Annex III cards carry `fields`, mapped only when every phrase of the official field text matches; a category outside a card's fields → FAIL, unknown category → WARN. Parser fix: a Ref printed beside a row's 2nd line (ref 8 at a page top) no longer leaks its first line into the previous row. 5 new golden cases pass (hydroquinone skin care FAIL / nail system WARN; HC Yellow No 2 hair care FAIL / non-oxidative dye WARN; calcium fluorophosphate skin care FAIL); no pending cases left
- [x] 1.3c Annex IV (colorants), VI (preservatives), VII (UV filters): `scripts/ingest_asean_annex_iv_vi_vii.py` → `annex-iv.json` (158: all 148 CI numbers + 10 named), `annex-vi.json` (53), `annex-vii.json` (34; Annex VII is version 2025-2, 12 Dec 2025). Cells come from the PDF's own table rules. Every live reference has a card. Caps: the highest plain % in the max-concentration column is an upper bound in every product (above it = FAIL); "Rinse-off products only" scopes it. Purpose-dependent entries never FAIL on the VI/VII limit: VI entries marked (+) or footnoted "for non-preservative usage see Annex III" (13), and zinc oxide / titanium dioxide (also colourants). Annex IV column 2 → FAIL in eye products (`excludedFields`). Curated INCI label names in `data/rules/asean/curated-aliases.json` (names only). 19 new golden cases pass. Annex III fixes: "Benzyl alcohol(" footnote residue, zinc salts listed individually. Report: `annex-iv-vi-vii-review.md`
- [x] Review batch 1.3c approved 2026-12-18 and implemented: unlisted "CI nnnnn" → FAIL (market `positiveLists`, cited "ASEAN Cosmetic Directive Annex IV (not listed)"); Annex IV column 3 → FAIL in lip, eye and oral products, column 4 → FAIL in leave-on (`productTypes`); VI caps apply whatever the stated purpose unless (+)/Annex III footnote; zinc oxide / titanium dioxide UV caps apply in SUNSCREEN (`whenCategory`); 33 curated INCI names. 7 golden cases added
- [x] 1.4 Claims: all 20 unacceptable claims in the ASEAN Cosmetic Claim Guideline §3 (Appendix III, 4 Sep 2007) → `data/rules/asean/claims.json`, BANNED → FAIL, cited by product type and verbatim wording (a test checks each against the source text). Matching uses per-card patterns built from the guideline's own wording and inflections, not word overlap, so "Removes makeup" no longer risks matching "Removes scars"; older seed claims now need a strong overlap (score ≥ 0.5). 10 golden cases + 10 acceptable lookalikes (dandruff, acne-prone, cellulite appearance, whitens teeth...) pass
- [x] Review batch 1.4 approved 2026-12-18: softened wording → WARN; claims apply to every product type; synonyms added as extra patterns per card (e.g. promotes/boosts/regrows hair; cures/clears acne; antifungal; antiviral; stops hair loss/hair fall; melts/dissolves fat; gingivitis/gum disease/bleeding gums; pheromone). Not matched on purpose: "anti-aging", "prevents cavities" (caries is an acceptable secondary claim), "reduces puffiness", "stops sweat for 48 hours", "fat-free". 6 synonym golden cases + 17 lookalikes pass
- [x] 1.4b Annex II/III parser fixes 2026-12-18 (found while comparing with BPOM): name lines that line up with no Ref (81, e.g. "Isobutylparaben", ~60 nickel compounds in list entries 1442/1460–1463, lists continuing onto the next page) were silently dropped; they are now placed in their table row using the PDF's drawn row lines (0 unattached). "(INCI: X)" names are aliases (Isopropyl-/Isobutyl-/Phenyl-/Benzyl-/Pentylparaben now match). "Moved or Deleted" rows skipped (1129, 1130). Junk aliases removed ("acetate", "sulphate", "Nickel bis"…). Source notes kept in card text, not aliases ("Except Lao PDR" on II/1577, "Except Malaysia" on II/1722, "Except Indonesia" on III/340). Annex III blank 8b skipped. **Correction to 1.2c:** II/1442 is a named list of nickel silicates, not a petroleum group entry; it is now a normal ban card and the `notCovered` line cites 1539–1542 only. Annex II: 1,715 cards. 5 golden cases added
- [x] 1.5 Indonesia overlay (BPOM Reg. 25/2025, enacted 9 Sep 2025, replaces 23/2019 and 17/2022; saved in `data/sources/indonesia/`). Every BPOM appendix compared with the ASEAN cards by ACD number. New card field `overrides`: a national card replaces the inherited cards it names, in its own market only; `sourceQuotes` hold verbatim source text, checked by a test. `data/rules/indonesia/overlay.json` (8 cards): HC Red No 7 banned (Lampiran V/46, replaces ASEAN III/266); plastic microbeads in rinse-off banned (V/1374, conditional → WARN); isopropyl-/isobutyl-/benzylparaben allowed ≤ 0.14% total (Lampiran III/14 + Pasal 7, replaces ASEAN II/1374, 1375, 1377); camphor (I/36) and menthol (I/79) restricted in body powder; peanut, hydrolyzed wheat protein and ammonium silver zinc aluminum silicate: ASEAN III/322, 323, 340 marked "Except Indonesia" → ALLOWED. Checked and needing no overlay: colorants (Lampiran II = ASEAN Annex IV), boric acid/tetraborates (same limits), deoxyarbutin (already ASEAN II/1657). 12 golden cases (each Indonesian rule paired with another member that keeps the ASEAN verdict) + provenance tests pass
- [x] Review batch 1.5 approved 2026-12-18 (all defaults): ASEAN bans kept over older BPOM allowances (4-MBC, 2-chloroacetamide, newer bans) and ASEAN's 7.34% homosalate cap kept; camphor/menthol WARN and name-only microbead matching accepted; halal stays in `notCovered`. Member notes implemented in `data/rules/asean/member-exceptions.json`: Lao PDR formaldehyde only in nail hardeners ≤ 2.2% (replaces II/1577 and III/13 for LA_FDD); Malaysia exempt from the phenacetin ban (II/1722). 5 golden cases pass; a test checks each exception against the ASEAN text that states it. Still to do: compare BPOM hair-dye "after mixing" limits (Lampiran I/253, 256, 259, 265) line by line
- [x] 1.6 2026-12-18: ASEAN_ACD and all 10 members switched to ACTIVE (accepted by the API and listed in the UI). Launch gate: no pending golden cases. 56 tests pass

### Phase 2: China (NMPA / CSAR)
- [x] 2.1 2026-12-18: 17 China golden cases in `CHINA_GOLDEN_CASES` (16 pending until 2.2; "not on IECIC → FAIL" already passes). Citation formats: `China STSC 2015 Table N/#`, `IECIC 2021/#`. 58 tests pass
  - Sources in `data/sources/china/`: IECIC 2021 (NMPA 2021 No.62, xlsx, 8,964 numbered entries incl. max historical use %), STSC 2015 PDF (563 pp), banned lists 2021 No.74 (Table 1 raw materials, Table 2 plants/animals)
  - STSC amendments found on the NMPA index (all 9 pages) and saved in `amendments/`: 2023 No.41 (#1285 benvitimod; benzene impurity 2 mg/kg), 2024 No.12 (#1286–1290 prostaglandin analogues), 2026 No.6 (18 items: bans #1291 4-MBC, #1292 6-amino-m-cresol, #1293 lilial, #1294 D4 (impurity <0.1%), #1295 PFOS, #1296 PFOA, #1297 zinc pyrithione; revised salicylic acid, climbazole, MIT 0.0015% rinse-off only, PHMB, BP-3, homosalate, octocrylene, toluene-2,5-diamine (+sulfate), dioxane 10 mg/kg, microbial ≤100 CFU for eye/lip/children; effective 2027-01-01 for microbial, dioxane, 4-MBC, 6-amino-m-cresol, PFOS, PFOA, the rest 2028-01-01), 2026 No.48 (o-phenylphenol 0.2% rinse-off / 0.15% leave-on; Acid Violet 43; mercury 1 mg/kg, preservatives #43/#47 abolished), 2026 No.113 (#1298 IR3535 from 2028-12-01; hair dyes #76 Acid Yellow 23, #77 Acid Blue 9, #78 Basic Violet 2)
  - Not the governing source yet: GB 《化妆品安全通用要求》 (published 2026-08-06, in force 2028-01-01). Re-check China when it takes effect
  - Open for 2.2: confirm the 2026 No.48 effective date (No.99 has the transition rules); check for IECIC additions after 2021; IECIC still lists banned ingredients, so a ban must outrank the listing
- [x] Review batch 2.1 approved 2026-12-18: (1) a published rule not yet in force gives WARN with its start date, then applies normally from that date (`effectiveDate` on the card; evaluator compares with today, UTC); (2) citation formats `China STSC 2015 Table N/#` and `IECIC 2021/#`, amending notice recorded in the card text. 60 tests pass
- [x] 2.2 2026-12-18: China data loaded (all 29 China golden cases pass, 63 tests). Review batch 2.2 open 🔒
  - IECIC 2021: 8,965 ALLOWED cards (`scripts/ingest_china_iecic.py`), INCI + Chinese + former Chinese names; 7 serials are absent in the source sheet itself
  - STSC Table 1 banned: 1,298 cards (`scripts/ingest_china_stsc_banned.py`): #1–1284 from 2021 No.74, #1285–1298 from later notices with start dates (WARN until in force), #888 mercury revised (2026 No.48, in force 2026-07-01, preservative exception removed). 345 conditional entries WARN (281 petroleum fractions "if they contain >0.1% benzene/butadiene"; petrolatum, butane, isobutane). Group entries (antihistamines, hormones, adrenergic agents) match their named examples
  - STSC Table 2 banned plants/animals: 109 cards (`scripts/ingest_china_stsc_banned_plants.py`) with genus/species `namePatterns` (notes 2–3: whole plant incl. extracts unless a part is named); hand patterns for fragrance-only, part-only and "except" entries (candelilla wax, star anise)
  - STSC Tables 3–7: 371 cards (`scripts/china_stsc_tables.py` reads ruled cells; `scripts/ingest_china_stsc_limits.py` builds cards): 163 with structured limits, 49 WARN with full conditions; colorant columns use the approved ASEAN mapping; hair dyes limited to hair dye categories; 11 revisions (2026 No.6/No.48) as WARN-until-in-force cards, old rows `supersededOn` that date; 3 new hair dyes (2026 No.113); mercury preservative rows superseded 2026-07-01
  - New card fields: `namePatterns` (anchored regex on the ingredient name), `supersededOn` (card stops applying when a revision takes effect). Provenance test checks all 29 amendment quotes against the saved notice files
  - Curated names in `data/rules/china/curated-aliases.json` (all in IECIC or the entry text); Table 4 note 1c salts/esters generated and kept only if IECIC lists them
  - Registry `notCovered` for China: finished-product test limits, #883/#1247 sourcing bans, function-dependent limits
- [x] Review batch 2.2 approved 2026-12-18: China ACTIVE; conditional bans WARN (incl. petrolatum, butane, isobutane); plant bans cover the whole plant unless a part is named; group bans match named examples only; dual-listed preservatives use the highest cap across uses; curated and note-1c generated names. English INNs added for Table 1 #1285–1288, #1290 (none for #1289 他氟乙酰胺). AHA (Table 3 #37) gets no glycolic/lactic/mandelic aliases: decided not to
- [x] 2.5 2026-12-18: CN_NMPA switched to ACTIVE (API + UI). Launch gate: no pending China cases; 31 China golden cases pass; 64 tests
- [x] 2.3 2026-12-18: 15 China claim cards (`scripts/build_china_claims.py` → `data/rules/china/claims.json`, review list `claims-review.md`), 19 golden cases written first:
  - Special cosmetics (WARN, register with NMPA): Regulation Art.16 + Classification Catalogue (NMPA 2021 No.49) Table 1/01 hair dye, /02 perm, /03 whitening, /04 sunscreen, /05 anti-hair-loss; Table 3/C pregnant/breastfeeding (new efficacy)
  - Not cosmetics (FAIL): Table 1 notes 05 (hair growth, hormones), 06 (antibacterial/anti-inflammatory acne), 08 (scars, burns, broken skin), 14 (antimicrobial deodorant), 20 (hyperhidrosis)
  - Prohibited label claims (FAIL): Labeling Measures (NMPA 2021 No.77) Art.19(1) medical, (2) absolute words, (9) medical/state endorsements, (10) efficacy/safety guarantees
  - New card field `noSoftening`: "helps"/"may" wording does not lower these to WARN (China rules cover the effect however phrased)
  - Sources saved: `data/sources/china/regulation/reg-727.txt` (State Council Gazette), `claims/classification-2021-49.txt`, `claims/labeling-2021-77.txt`; provenance test checks every quote; 22 lookalike claims match nothing
- [x] Review batch 2.3 approved 2026-12-18: brightening = whitening (WARN); acne scars FAIL (08 note), pigment marks WARN (03); absolute words FAIL ("100% natural" not flagged); anti-allergy/anti-itch/药妆/cosmeceutical = medical FAIL; dermatologist recommended/approved/developed FAIL, "tested" passes; 无刺激/no irritation FAIL; no softening for China
- [ ] 2.4 Storage check: if rule count makes in-memory retrieval slow, move to Postgres + pgvector 🔒 new infrastructure

### Phase 3: Japan (MHLW) + South Korea (MFDS)
- [x] 3.1a Japan 2026-12-18: 24 golden cases written first, all pass; 219 cards (`scripts/ingest_japan_standards.py`)
  - Sources: MHLW law database text of the Standards for Cosmetics (MHW Notification 331/2000, latest amendment R6 Notification 243) `data/sources/japan/standards-ja-db-p1/p2.html`; MHLW provisional English PDF (2024); e-Gov XML of the Tar Color Ordinance (MHW Ordinance 30/1966)
  - Appendix 1 (30 banned), 2 (18 restricted incl. conditions by product type), 3 (48 preservatives), 4 (34 UV filters); three-column tables mapped to rinse-off / leave-on / mucosa (lip, eye, oral)
  - Tar colors: 83 colors + 6 lake items; Part 3 not in mucosa products; Red 219 / Yellow 204 hair and nail only; unlisted numbered tar colors FAIL (positive list, hair dyes exempt per Art.3 proviso)
  - Engine: ALLOWED cards can now carry `fields` / `excludedFields`; positive lists can exempt categories
  - Provenance test: every Japanese quote found in the saved MHLW/e-Gov text; lookalike tests (bismuth oxychloride, phenyl salicylate, zirconium lakes, MIT vs MCI/MIT)
- [x] Review batch 3.1 (Japan) approved 2026-12-18: citation formats; mucosa = lip/eye/oral; curated INCI names (61/156 confirmed in ASEAN annexes; photosensitizer Quaternium names also confirmed by Korea Annex 2); US-style color names read with Japanese numbering; zirconium aerosol WARN; ○ = 100% cap. Korea citation format approved: "Korea MFDS Safety Standards Annex 1: <Korean name>" / "Annex 2 (<section>): <Korean name>"
- [ ] 3.1b Korea (MFDS): golden cases, then banned/restricted/preservative/UV/colorant lists 🔒 batch review
  - Sources saved 2026-12-18: Regulation on Safety Standards for Cosmetics, MFDS Notice 2026-19 (in force 2026-03-18), law.go.kr Annex 1 (banned, 1,320 rows) and Annex 2 (restricted: 153 preservative, 33 UV, 88 hair dye, 192 other rows) as HWPX + PDF in `data/sources/korea/`; `scripts/korea_hwpx_tables.py` reads the HWPX tables with merged cells
  - Names are Korean with CAS numbers only; plan: English/INCI aliases via CAS from the ASEAN Annex II–VII cards (1,614 ASEAN cards carry CAS)
  - Built 2026-12-18 (`scripts/ingest_korea_standards.py` → `data/rules/korea/annex-1.json`, `annex-2.json`, `review.md`): 1,077 Annex 1 cards (62 dye-exception RESTRICTED, 63 conditional WARN) and 248 Annex 2 cards (38 kept as text). 21 golden cases pass; provenance test checks every quote against the HWPX text; lookalike tests cover common ingredients
  - CAS bridge tightened: a source card's names are used only when all its CAS numbers are in the Korean entry, or the Korean entry is itself a group inside the source card (stops TEA-salicylate taking the salicylic acid names). 1,007 entries bridged; 86 curated names, each checked against EU CosIng (INCI name with matching CAS, or exact INCI where no CAS) by `scripts/verify_korea_curated.py`; unverifiable synonyms dropped
  - Fixes found by the common-ingredient sweep: plain Talc and Limonene now WARN (quality-conditional bans), not FAIL; three names ending in "1)" (Disperse Blue 1, toluidine sulfate (1:1), phytonadione (vitamin K1)) were misread as dye exceptions and are BANNED again
  - Review batch 3.1b approved 2026-12-18
  - Colorants built 2026-12-18 (`scripts/ingest_korea_colorants.py` → `data/rules/korea/colorants.json`, `colorants-review.md`): MFDS Notice 2023-61 (in force 2023-09-21) Annex 1, 129 entries, saved as `data/sources/korea/colorants-annex1.hwpx/.pdf` and `colorants-notice.html`. Positive list on Korean colorant names and CI numbers ("Korea MFDS Colorant Notice: not listed"); Art.4 lakes, with no Ba/Sr/Zr lakes for the 33 entries marked *. Names only as printed in the annex. 13 golden cases pass. 🔒 review batch: colorants-review.md
  - Colorant batch approved 2026-12-18 (commit b213056)
- [ ] 3.2 Japan's permitted efficacy-claim list; Korea functional-cosmetic claims
  - Korea built 2026-12-18 (`scripts/build_korea_claims.py` → `data/rules/korea/claims.json`, `claims-review.md`): 10 functional-claim cards (Enforcement Rule Art.2, in force 2026-11-27; WARN, needs MFDS review or report) and 45 prohibited-expression cards (MFDS advertising guideline 안내서-0086-08, 2026-11-30, Annex 1; FAIL, 3 kept as conditions). Sources saved in `data/sources/korea/` (enforcement-rule.html, enforcement-rule-annex5.pdf/.txt/.hwp, ad-guideline-2026.pdf/.txt). 21 golden cases, 30 lookalikes and a provenance test pass. review batch approved 2026-12-18; KR_MFDS stays PLANNED (switching to ACTIVE needs approval)
  - Japan built 2026-12-18 (`scripts/build_japan_claims.py` → `data/rules/japan/claims.json`, `claims-review.md`): 9 quasi-drug efficacy cards (WARN, needs quasi-drug approval) and 4 Advertising Standards cards (FAIL: beyond the cosmetic range, guarantees, superlatives, endorsements and patents). Sources: efficacy range notice 2011 (56 efficacies), MHLW Proper Advertising Standards 2017 and notes, saved in `data/sources/japan/`. 19 golden cases; all 56 efficacies and the notes' makeup/feel examples match no card; provenance test passes. Review batch approved 2026-12-18

### Phase 4: Taiwan (TFDA) + India (CDSCO)
- [ ] 4.1 Same pattern: golden cases → thin slice → full load 🔒 batch review

### Cross-cutting
- [ ] Load the full FDA MoCRA / EU 1223/2009 annexes (carried over from the old plan; ASEAN diffs depend on the EU set being complete)
- [ ] Real-LLM eval run across all markets (evals currently only exercise `evaluateFromRules`) 🔒 costs money
- [ ] Freshness: report of cards past a `lastVerified` threshold; re-run ingest when annexes update
- [ ] UI: market picker grouped by region; show `notCovered` and citations per finding
