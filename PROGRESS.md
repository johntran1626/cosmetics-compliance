# Progress Log — Cosmetics Compliance v2

## Current Step
- **Active:** Asia + Southeast Asia expansion. Phase 1 (ASEAN) live 2026-12-18; next Phase 2 (China)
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
- [ ] 2.1 Golden cases incl. "ingredient not on IECIC → FAIL"
- [ ] 2.2 Load IECIC positive list (Chinese + INCI names as aliases) and STSC prohibited/restricted tables 🔒 batch review
- [ ] 2.3 Special-cosmetic claim cards (whitening, sunscreen, hair dye, anti-hair-loss, etc.)
- [ ] 2.4 Storage check: if rule count makes in-memory retrieval slow, move to Postgres + pgvector 🔒 new infrastructure

### Phase 3: Japan (MHLW) + South Korea (MFDS)
- [ ] 3.1 Golden cases, then positive lists (preservatives, UV filters, tar colors) + negative lists 🔒 batch review
- [ ] 3.2 Japan's permitted efficacy-claim list; Korea functional-cosmetic claims

### Phase 4: Taiwan (TFDA) + India (CDSCO)
- [ ] 4.1 Same pattern: golden cases → thin slice → full load 🔒 batch review

### Cross-cutting
- [ ] Load the full FDA MoCRA / EU 1223/2009 annexes (carried over from the old plan; ASEAN diffs depend on the EU set being complete)
- [ ] Real-LLM eval run across all markets (evals currently only exercise `evaluateFromRules`) 🔒 costs money
- [ ] Freshness: report of cards past a `lastVerified` threshold; re-run ingest when annexes update
- [ ] UI: market picker grouped by region; show `notCovered` and citations per finding
