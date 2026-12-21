# Decision log

Every judgment call made while turning official regulations into checker rules, in plain English, by country.
Use it to see why the checker gives a verdict, and to revisit a call later.

How to read it:
- **Rule card**: one rule the checker applies, built from one entry of an official list.
- **FAIL / WARN / PASS**: FAIL = not allowed as listed; WARN = allowed only if a condition is met, or needs a human check; PASS = nothing found.
- **Approved** dates are when you signed the decision off. The detailed lists behind each decision are in the `*-review.md` file named in brackets.
- A decision is changed by editing the build script named in the review file, re-running it and the tests, and adding a dated line here.
- **From 2026-12-18, new questions go to the decisions page** (`npm run decisions` → http://localhost:3000/decisions). Each one is approved, approved as a different verdict, or rejected with a reason there; the full history is in `data/decisions/log.jsonl`. Approved page decisions are copied into the tables below by country.

---

## All markets (how the checker works everywhere)

| Decision | What it means in practice | Approved |
|---|---|---|
| Statuses come from the official text; only *how a label word is matched* is our interpretation | We never invent whether something is banned. We only decide which ingredient names or claim wordings point to an official rule, and we list those choices for review. | 2026-12-18 |
| Every rule card quotes its source, and a test checks the quote is really in the saved document | If a quote can't be found in the official PDF/page we saved, the tests fail. This stops rules drifting from their source. | 2026-12-18 |
| Ingredients match only on an exact name, an official alias, or a narrow name pattern | "Salicylic Acid" never matches a rule for a different acid. Safer, but a misspelt ingredient is not caught. | 2026-12-18 |
| Extra English names come from other official lists with the same CAS number ("CAS bridge") | A Taiwanese or Korean entry with no English name borrows the name from the ASEAN or China list for the same chemical. A single salt never borrows a whole group's names. | 2026-12-18 |
| "Banned unless…" entries give WARN, not FAIL | When the law bans something except in a stated case (for example "except as an impurity below 0.1%"), the checker can't know which case applies, so it warns and shows the official wording. | 2026-12-18 |
| A rule published but not yet in force gives WARN with its start date | You get early notice; from that date the rule applies normally. The rule it replaces stops applying that same day. | 2026-12-18 |
| When several rules match, the strictest wins | One FAIL anywhere makes the product FAIL. | 2026-12-18 |
| "Mucous membranes" means lip, eye and oral products | Used for Japan, Korea, Taiwan and the ASEAN colorant columns. | 2026-12-18 |
| Softened claim wording ("helps", "may") lowers a banned claim to WARN only where the regulator says so (ASEAN); never for China, Japan, Korea, Taiwan | "Helps reduce wrinkles" is still treated as a wrinkle claim in those markets. | 2026-12-18 |
| A market is only selectable once it is ACTIVE | PLANNED markets are refused by the app, so nobody gets a false PASS from a half-built market. | 2026-12-18 |
| Each verdict lists what was *not* checked (registration, labeling language, evidence files, etc.) | A PASS means "no listed ingredient or claim problem found", not "cleared for sale". | 2026-12-18 |
| Commits carry no AI co-author line; CLAUDE.md, GEMINI.md, .agents/ and .claude/ are never committed | Repository hygiene. | 2026-12-18 |
| Users only ever see PASS, WARN or FAIL; "needs review" is only for you, on the decisions page | A rule still waiting for your decision shows users **WARN · Not yet verified**, worded by what it would likely do: "may not be allowed… treat it as not allowed until confirmed" for a likely ban (listed first), "may have conditions" for a likely WARN, "expected to be allowed" for a likely PASS, "updated recently, being re-checked" after a law change, and "being re-checked" after you reject (the rejected reading is never shown). A confirmed FAIL elsewhere still makes the product FAIL. The summary says when some rules are still being verified. (Replaces a short-lived fourth verdict, NEEDS REVIEW, the same day.) | 2026-12-18 |
| Every WARN says why (10 reasons) | Upcoming rule, softened claim, banned with exception, needs registration, product category missing, conditions of use, % missing, near limit, not in rule set, not yet verified. WARN stays broad, but the reason is always shown. | 2026-12-18 |
| Near the limit = 80% of the cap or more | Under a % cap, WARN only from 80% of the cap up to the cap (e.g. phenoxyethanol 0.8% vs 1%). Below 80% the result is PASS with the share of the cap shown. (First set at 70%, changed to 80% the same day.) Ten golden cases moved from WARN to PASS because of this; their citations didn't change. | 2026-12-18 |
| Decisions page: only questions that need review, each with a suggested PASS / WARN / FAIL | Buttons: Approve (my suggestion), Approve as… (pick another verdict, with a reason), Reject (reason required; it goes to the Rejected tab and I come back with a fix). Approve-all per batch. Tabs: Needs review, Approved, Rejected, History. Questions are written in plain English, with the law quoted in English and the original wording one click away. | 2026-12-18 |
| An approval covers exactly what was approved | If a rule or the question changes after you approve it, it comes back to Needs review as "stale" with what changed. A rejected question also comes back if the law changes. | 2026-12-18 |
| A market can't go live with questions raised before its launch still undecided | Checked by a test using each market's launch time. Questions raised after launch show users WARN · Not yet verified until decided. | 2026-12-18 |
| A finished market is switched on without asking | When a market's lists are complete, its tests pass and it has no open questions, Claude switches it to live and reports it afterwards. US and EU stay as they are. | 2026-12-18 |
| The decisions page only runs on your computer | In a production build the page and its API don't exist; the checker still shows "Not yet verified" from the saved files. | 2026-12-18 |
| Review-list clean-up (6 items) | US "Red 7 Lake" kept as a label name. Korean "ISO" / "알킬" and a Taiwan "Singapore: …" note removed as names (no verdict changes). Sodium/potassium hydroxide (Annex III/15a) not matched by name; EU, ASEAN, Turkey and Saudi results say so. Thailand keeps the ASEAN FAIL for 8 newer bans missing from its own list. China: 44 entries also match the English name printed in the entry (e.g. Atropine, Nonylphenol), so those now FAIL or WARN in China instead of passing silently. | 2026-12-21 |
| Certificates (halal first): enter them on the form; markets that require one PASS with it, WARN without it | A certificate entered is shown in the result (issuer, number, expiry). Missing → WARN "Certificate missing"; past its expiry → WARN "Certificate expired". It never hides an ingredient or claim FAIL, and the checker does not verify it with the issuer. In markets that don't require one, it is shown for reference only. Only Indonesia requires halal today (Law 33/2014 Art. 4, saved); Malaysia, Saudi Arabia and the UAE treat it as voluntary for cosmetics. | 2026-12-21 |
| Claims to treat, cure or prevent a disease → FAIL in ASEAN (all 11), EU, Turkey, Saudi Arabia, India | A claim pairing treat / cure / heal / prevent / relieve with a named disease from a fixed list (eczema, psoriasis, dermatitis, rosacea, infection, fungal infection, warts, cold sores and similar), or "anti-eczema" / "antifungal" words. "Eczema-prone skin" and "prone to" never match. ASEAN: stated directly in Claim Guideline §2(d) ("should not be presented as treating or preventing disease"); softened wording ("helps relieve eczema") WARNs as for ASEAN's other claims. EU (Art. 20(1) + 2(1)(a)), Turkey (Art. 23(1) + 4(1)(ö)), Saudi Arabia (Art. 1(6) + 21) and India (Rules 2020 rule 36): read from the cosmetic-purpose definition and the misleading-claim ban; softened wording also FAILs. | 2026-12-21 |

---

## EU — ACTIVE (full annexes loaded 2026-12-18)

Source: Regulation (EC) No 1223/2009, consolidated text of 18 May 2026 (CELEX 02009R1223-20260518), saved in `data/sources/eu/`. 2,347 rule cards: Annex II 1,733, III 372, IV 154, V 55, VI 33. Parse report: `data/rules/eu/review.md`.

| Decision | Detail | Date |
|---|---|---|
| Read the EU annexes the same way as the ASEAN ones you approved | The ASEAN annexes are built on the EU's and use the same wording: bans with an exception WARN; structured % limits only when unambiguous; colorant "not in eye products" / "not on mucous membranes" / "rinse-off products" mapped as for ASEAN; the highest plain % is a preservative or UV-filter cap; entries footnoted to another annex for other uses get no cap. | 2026-12-18 |
| Colorants not in Annex IV FAIL, except in hair dyes | Article 14(1)(c) says so in those words. | 2026-12-18 |
| Zinc oxide and titanium dioxide UV-filter caps (25%) apply in sunscreens only | Both are also colorants (Annex IV/143, 144), as approved for ASEAN. Zinc oxide is linked to its colorant entry by CAS number, because the EU text has no footnote for it. | 2026-12-18 |
| The 2 sample EU cards were replaced by the full annexes | Same citations (Annex II/1339, III/98). The hydroquinone sample case now says it is a leave-on skin cream; with no category, hydroquinone WARNs, because Annex III/14 allows it in artificial nail systems. | 2026-12-18 |
| Not checked: petroleum/coal-tar contaminant entries (Annex II/1539–1542) and nanomaterial specifications | Listed under "Not checked for this market". | 2026-12-18 |

---

## US — ACTIVE (21 CFR rules loaded 2026-12-18)

Source: eCFR Title 21, version 2026-12-17 (XML saved in `data/sources/us/`). 78 rule cards: Part 700 Subpart B and 250.250(e), 10 cards; color additives listed for cosmetics (Part 73 Subpart C and Part 74 Subpart C), 68 cards. Parse report: `data/rules/us/review.md`. Open questions: batch `us-cfr` on the decisions page.

| Decision | Detail | Date |
|---|---|---|
| Color listing wording mapped to product categories | "Externally applied" excludes lips and mucous membranes (lip and oral products), per 21 CFR 70.3(v). A listing that doesn't name the eye area excludes eye products, per 70.5(a). Specific uses are hand-mapped; that mapping is open as `us-cfr-q-specific-use-categories`. | 2026-12-18 |
| Lakes match their color | Lakes are named "<color> <radical> Lake" (21 CFR 82.51, 82.1051), and short label names ("Red 7", "Red 7 Lake") match the same card. For FD&C Blue 1, Red 40 and Yellow 5, only the straight color and its aluminum lake are listed for the eye area. Other named lakes FAIL in eye products; a bare "Lake" is read as the aluminum lake. | 2026-12-18 |
| Titanium dioxide and zinc oxide WARN | Both are listed for cosmetics including the eye area, but both are also sunscreen actives (21 CFR 700.35). The sample card `fda-titanium-dioxide-limit` was replaced; the citation is unchanged (21 CFR 73.2575). | 2026-12-18 |
| Mercury: 0.0065% in eye products, 0.0001% elsewhere; hexachlorophene 0.1%, not in lip or oral products | Both quoted from 700.13(d)(2) and 250.250(e). Both WARN within the limit because of their other conditions (preservative only, no alternative available). | 2026-12-18 |
| Aerosol-only bans (vinyl chloride, zirconium, CFC propellants) WARN | The checker can't see the product form. | 2026-12-18 |
| Not yet built: colors not listed in Parts 73/74 FAIL (positive list) | Waiting for your answer. | 2026-12-18 |
| Bithionol and vinyl chloride are bans despite softer wording (`us-cfr-q-weak-ban-wording`) | 700.11 says proceedings "may be initiated", 700.14 "subject to regulatory action". Bithionol FAILs; vinyl chloride WARNs because the ban covers aerosols only. | 2026-12-20 |
| Certified (Part 74) colors PASS where listed (`us-cfr-q-certified-colors-pass`) | 39 colors. Batch certification can't be seen from a label, so the PASS message says each batch must be FDA-certified. Not listed for the product type = FAIL. | 2026-12-20 |
| Colors limited to named uses FAIL outside them (`us-cfr-q-specific-use-categories`) | Henna: hair dyes and hair care. Disodium EDTA-copper: hair care. D&C Black No. 2 and 3: eye, lip, makeup, nail. Luminescent zinc sulfide: makeup, nail. Silver nitrate: eye products. | 2026-12-20 |

---

## ASEAN (10 countries) — ACTIVE

Source: ASEAN Cosmetic Directive annexes v2026-1 (22 June 2026) and the ASEAN claims guideline.

| Decision | What it means in practice | Approved |
|---|---|---|
| Annex II (banned): conditional bans WARN; "X and Y" entries split into separate names | 527 entries have exceptions, so they warn. Combined entries become one rule per substance so each name matches. [annex-ii-review.md] | 2026-12-18 |
| Group entries (petroleum, coal-tar and natural-gas derivatives judged by benzene or benzo[a]pyrene content) are not matched by name | They are listed under "not covered" on every ASEAN verdict instead. | 2026-12-18 |
| Annex IV colorants are a positive list: an unlisted "CI nnnnn" FAILs | Column 2 = not in eye products; column 3 = not in lip, eye or oral products; column 4 = rinse-off only. [annex-iv-vi-vii-review.md] | 2026-12-18 |
| Preservative caps (Annex VI) apply whatever the stated purpose, except entries the annex marks as purpose-dependent | A label rarely says why an ingredient is there, so the cap applies unless ASEAN itself says otherwise. | 2026-12-18 |
| Zinc oxide and titanium dioxide UV-filter caps apply only in sunscreens | Both are also colorants, so a cap in a foundation would be wrong. | 2026-12-18 |
| Claims: softened wording WARNs; claims apply to every product type; listed synonyms added (e.g. "regrows hair", "melts fat") | Deliberately *not* flagged: "anti-aging", "prevents cavities", "reduces puffiness", "stops sweat for 48 hours", "fat-free". | 2026-12-18 |
| Indonesia: ASEAN bans kept over older BPOM allowances; ASEAN's 7.34% homosalate cap kept | Where Indonesia's own older list is looser, the stricter ASEAN rule wins. Camphor/menthol WARN; microbeads matched by name only. Halal: see "Certificates" (2026-12-21). | 2026-12-18 |
| Laos: formaldehyde only in nail hardeners up to 2.2% | National exception recorded in `member-exceptions.json`. | 2026-12-18 |
| Malaysia: exempt from the phenacetin ban | National exception recorded in `member-exceptions.json`. | 2026-12-18 |
| Indonesian hair-dye "after mixing" limits match ASEAN, so no overlay needed | BPOM Lampiran I gives 2.5% (III/253), 0.5% (III/256), 0.1% (III/259) and 0.1% (III/265). These equal the ASEAN figure or ASEAN's own "Indonesia only" figure, which the card text already shows. A test pins all four. | 2026-12-18 |
| Ingredients with a % limit plus another rule WARN at any % up to the limit (decisions page `asean-near-limit-conditions`) | 25 ingredients also carry a rule the checker can't see from an ingredient list (label warning, purity, not in sprays). Below 80% of the cap they WARN (Conditions of use) instead of PASS, so the extra rule isn't hidden. Ingredients with no extra rule still PASS below 80%. | 2026-12-20 |
| Thailand: 4-methylbenzylidene camphor and homosalate follow the Thai sunscreen list (`th-q-sunscreens-asean-ahead`) | ASEAN's June 2026 annexes ban 4-MBC and cap homosalate at 7.34% in face products; Thailand's B.E. 2562 list still allows 4% and 10%. In Thailand they WARN up to those limits ("ASEAN has moved, plan to reformulate") and FAIL above. | 2026-12-20 |

---

## China — ACTIVE

Sources: Safety and Technical Standards for Cosmetics (STSC 2015, as amended), IECIC 2021 (existing ingredient inventory), NMPA classification catalogue and labeling measures.

| Decision | What it means in practice | Approved |
|---|---|---|
| China is a positive-list market: an ingredient not in IECIC 2021 is flagged | Unlike most markets, "not listed" is itself a problem in China. | 2026-12-18 |
| Conditional bans WARN (including petrolatum, butane, isobutane) | They are banned only when impure; the checker can't see purity. [stsc-table-1-review.md] | 2026-12-18 |
| A plant ban covers the whole plant unless a part is named | "Plant X" bans its leaf, root and seed extracts too. | 2026-12-18 |
| Group bans match only the examples the list names | We don't guess other members of a chemical group. | 2026-12-18 |
| Preservatives listed twice use the highest cap across uses | Avoids failing a product for a purpose it may not have. | 2026-12-18 |
| AHA entry gets no glycolic/lactic/mandelic aliases | Decided not to add them. | 2026-12-18 |
| Claims: whitening/brightening, sunscreen, hair dye, perm, anti-hair-loss and pregnancy claims WARN (special-cosmetic registration) | These are allowed only as registered "special cosmetics". [claims-review.md] | 2026-12-18 |
| Claims that FAIL: acne scars, absolute words ("best", "No.1", "100%…"), anti-allergy/anti-itch, "cosmeceutical/药妆", dermatologist-recommended/approved/developed, "no irritation" | "Dermatologist tested" passes; "100% natural" is not flagged; pigment marks WARN. No softening in China. | 2026-12-18 |
| Ingredients with a % limit plus another rule WARN at any % up to the limit (decisions page `china-near-limit-conditions`) | 41 ingredients also carry a rule the checker can't see from an ingredient list (label warning, purity, not in sprays). Below 80% of the cap they WARN (Conditions of use) instead of PASS, so the extra rule isn't hidden. Ingredients with no extra rule still PASS below 80%. | 2026-12-20 |

---

## Japan — ACTIVE (switched on 2026-12-18, under the standing "switch on when complete" rule)

Sources: Standards for Cosmetics (MHLW), Tar Color Ordinance, efficacy range notice 2011 (56 efficacies), Proper Advertising Standards 2017 and notes.

| Decision | What it means in practice | Approved |
|---|---|---|
| "○" (no upper limit) stored as 100%; a blank cell means not allowed for that product type | Read the table literally. [japan/review.md] | 2026-12-18 |
| Tar colors not in the Ordinance FAIL; US-style names (Red 6, Yellow 5) are read with Japanese numbering | "Red 299" fails as unlisted. | 2026-12-18 |
| Zirconium in aerosols WARNs | The checker has no aerosol product type. | 2026-12-18 |
| Curated English/INCI names added where the Japanese list gives none (61 of 156 confirmed in ASEAN lists) | Lets English labels match Japanese entries. | 2026-12-18 |
| The 56 permitted efficacies, makeup effects ("makes fine lines less visible") and feel wording PASS | A test checks all 56 match no rule. [claims-review.md] | 2026-12-18 |
| Quasi-drug efficacies (spots/whitening, acne, dandruff prevention, hair growth, deodorant, etc.) WARN | The product needs quasi-drug approval. Acne claims about washing and spots "from sunburn" are cosmetic efficacies and pass. | 2026-12-18 |
| Wrinkle improvement beyond "fine lines from dryness" FAILs; disease, cure, anti-inflammatory, cell regeneration, fat-burning FAIL | My reading of "no effect beyond the cosmetic range"; the sources don't list these words. | 2026-12-18 |
| Guarantees, superlatives, endorsements and patents FAIL; sales "No.1" is not flagged | As printed in the Advertising Standards notes. | 2026-12-18 |

---

## Korea — ACTIVE (switched on 2026-12-20, under the standing "switch on when complete" rule)

Sources: MFDS cosmetic safety standards Notice 2026-19 (Annex 1 banned, Annex 2 restricted), colorant Notice 2023-61, Enforcement Rule Art.2 (functional cosmetics), MFDS advertising guideline 2026.

| Decision | What it means in practice | Approved |
|---|---|---|
| Banned-above-a-threshold entries WARN (asbestos in talc, oxidised limonene, secondary amines, microplastics in rinse-off) | So plain Talc and Limonene warn rather than fail. [korea/review.md] | 2026-12-18 |
| Preservative limits apply whatever the function | Sodium Lauroyl Sarcosinate fails in leave-on; Triethanolamine capped at 2.5% in leave-on. | 2026-12-18 |
| Annex 1 entries allowed only as hair dyes FAIL outside hair dyes | 62 entries. | 2026-12-18 |
| Zinc oxide / titanium dioxide UV caps WARN only | Both are also colorants. | 2026-12-18 |
| Colorants are a positive list; only names printed in Annex 1 are used (no translations) | An unlisted Korean colorant name or CI number FAILs. English tar numbers ("Red 202") pass unchecked. [colorants-review.md] | 2026-12-18 |
| Ingredients with a % limit plus another rule WARN at any % up to the limit (decisions page `korea-near-limit-conditions`) | 57 ingredients also carry a rule the checker can't see from an ingredient list. Below 80% of the cap they WARN (Conditions of use) instead of PASS. Same as ASEAN, China and Taiwan. | 2026-12-20 |
| Lakes: the listed metal lakes are allowed; starred entries exclude barium, strontium and zirconium lakes | As Art.4 and the Annex 1 note say. | 2026-12-18 |
| Functional claims (whitening, wrinkle, UV, hair dye, hair loss, acne-prone skin, etc.) WARN | The product needs MFDS functional-cosmetic review or report. [claims-review.md] | 2026-12-18 |
| Prohibited expressions FAIL (atopy, anti-inflammatory, detox, hair growth, "medicine/drug", hospital-only, doctor-developed, etc.) | 3 kept as conditions: antibacterial (body cleansers with data), collagen increase (wrinkle functional only), MFDS-approval wording. | 2026-12-18 |

---

## Taiwan — ACTIVE (switched on 2026-12-18)

Sources: TFDA prohibited list, restricted list (2024, and the 2025 amendment in force 2027-10-01), preservative list, sunscreen list, colorant list, and the claims criteria (law.moj.gov.tw L0030099) with its four annexes. All saved in `data/sources/taiwan/`.

### Ingredients

| Decision | What it means in practice | Approved |
|---|---|---|
| Bans with a residue cap FAIL; bans with a carve-out, and hair-dye-only bans, WARN | E.g. a substance banned "except as an impurity" warns. [taiwan/review.md] | 2026-12-18 |
| Name patterns for elements, whole plants and part-limited plants | "Lead…" compounds match but "Lead-free" doesn't; a ban on a plant's root doesn't catch its leaf. | 2026-12-18 |
| Prohibited #646 (material from BSE countries) is not a rule card | It's a sourcing rule, not an ingredient you can see on a label. | 2026-12-18 |
| 2025 restricted-list changes start 2027-10-01 | Until then they WARN with the date; the 2024 rules they replace end that day. [restricted-review.md] | 2026-12-18 |
| Product-type words mapped to our categories (e.g. 髮類 "hair products" = hair care, dyes and perms; 臉部 "face" = skin care and makeup) | Needed to apply "only in…" and "not in…" limits. | 2026-12-18 |
| A limit "counted as" another substance (以 X 計) is not % checked | The label % is of the compound, the limit is of something else, so we warn with the text instead. | 2026-12-18 |
| Boric acid stays FAIL | The prohibited list (#6) overrides the restricted list (#62). | 2026-12-18 |
| Preservative caps apply whatever the purpose; dual-use entries are text only; acid caps are checked on the free acid, salts warn | [preservatives-review.md] | 2026-12-18 |
| "Not in oral/lip/eye/mucosa products" conditions bar those categories | Unless another group of the same entry allows oral products. | 2026-12-18 |
| Sunscreen caps: the headline cap is checked; lower caps for other uses stay in the text | Benzophenone-3 6% (0.5% when only protecting the product); zinc oxide 25% (10% as astringent). [sunscreens-review.md] | 2026-12-18 |
| Zinc oxide and titanium dioxide sunscreen entries WARN without a % check | Also colorants. | 2026-12-18 |
| Sunscreen salts of "counted as acid" filters warn; Benzophenone-5 is the sodium salt; Tris-biphenyl triazine's no-spray rule is text | UV filters not on the list are allowed if the EU, US or Japan allow them (not checked). | 2026-12-18 |
| Colorant use categories mapped as for ASEAN; "not in hair dyes" bars both hair-dye categories | [colorants-review.md] | 2026-12-18 |
| The 19 colorants of the colorant list's note 2 are BANNED | The list doesn't say "banned", but it closes the only route (EU/US/Japan approval) by which an unlisted colorant may be used. | 2026-12-18 |
| CI salts ("CI 15850:1") match their colorant entry | Note 1 allows lakes and salts. Lakes named in words ("Red 7 Lake") don't match. | 2026-12-18 |
| ppm caps, lip-only caps and nano-grade conditions on colorants are text | Carbon black's 10% applies to the nano grade only. | 2026-12-18 |
| 16 hair-dye restricted entries that are also permitted colorants cap hair dyes only and WARN elsewhere | Fixes a real conflict: Acid Red 33 in a lipstick was failing although the colorant list allows it everywhere. | 2026-12-18 |
| Ingredients with a % limit plus another rule WARN at any % up to the limit (decisions page `taiwan-near-limit-conditions`) | 79 ingredients also carry a rule the checker can't see from an ingredient list (label warning, purity, not in sprays). Below 80% of the cap they WARN (Conditions of use) instead of PASS, so the extra rule isn't hidden. Ingredients with no extra rule still PASS below 80%. | 2026-12-20 |

### Claims

| Decision | What it means in practice | Approved |
|---|---|---|
| Annex 1 (34 items: slimming, breast enlargement, anti-allergy, collagen synthesis, hair-loss prevention…) FAIL | False or exaggerated by law. English versions ("Slimming", "Hypoallergenic") are my reading. [claims-review.md] | 2026-12-18 |
| Annex 4 (20 items: erasing wrinkles, scar removal, anti-inflammatory, hair growth, "medicated"…) FAIL | Medical efficacy by law. | 2026-12-18 |
| Disease wording (treat, cure, heal, eczema, psoriasis, dermatitis, rosacea) and drug/medical-device wording FAIL | The law bans disease claims but lists no diseases; the words are my reading. | 2026-12-18 |
| Annex 2 wording PASSes; items needing test data (anti-dandruff, anti-acne, antibacterial, dark circles) WARN | A test checks all 170 allowed items match no FAIL rule. | 2026-12-18 |
| Oral-care claims (cavities, sensitivity, plaque/gums) WARN in toothpaste and mouthwash, FAIL elsewhere | They need the "with correct brushing habits" note and evidence. They are kept out of the disease and pain bans. | 2026-12-18 |
| Hair removal (除毛、脫毛) FAILs as printed, even for depilatories; "medicated" (藥用) FAILs now that its transition ended in 2024 | Literal reading of Annex 4. | 2026-12-18 |
| Not checked: images and product names read together, untrue claims beyond the listed words, whether evidence exists | Listed under "not covered". | 2026-12-18 |

---

## Turkey — ACTIVE (switched on 2026-12-20, under the standing "switch on when complete" rule)

Source: Kozmetik Ürünler Yönetmeliği (RG 8/5/2023 No. 32184), annexes as amended by RG 5/3/2024 No. 32480 (consolidated Word file on mevzuat.gov.tr, saved in `data/sources/turkey/`). 2,288 rule cards, Annexes II-VI. Parse report: `data/rules/turkey/review.md`.

| Decision | What it means in practice | Approved |
|---|---|---|
| Colorants not in Annex IV FAIL, except in hair dyes (`tr-q-colorant-positive-list`) | Article 17(1)(c) says so in plain words, as EU Article 14(1)(c). An unlisted CI number in a lipstick FAILs. | 2026-12-20 |
| Preservatives and UV filters not in Annexes V and VI are not checked (`tr-q-preservative-uv-positive-lists`) | The rule depends on why an ingredient is used, which a label doesn't say. Listed under "Not checked"; the Annex V and VI caps still apply. | 2026-12-20 |
| Turkey's own text wins over newer EU bans (`tr-q-eu-changes-not-adopted`) | 4-methylbenzylidene camphor (VI/18, 4%), boric acid and borates (III/1a, 1b) and TPO (III/311, artificial nails) stay allowed within Turkey's limits. "Not checked" warns that newer EU bans are not yet in Turkey's text. | 2026-12-20 |
| CI 42045 (IV/59) read as "not on mucous membranes" (`tr-q-iv-59-mucous-wording`) | The annex prints only "uygulanan ürünlerde kullanılmamalıdır"; every other entry with this wording names mucous membranes, and the EU entry does too. FAIL in lip, eye and oral products, WARN elsewhere. Pinned by two golden cases. | 2026-12-20 |

---

## Saudi Arabia — ACTIVE (switched on 2026-12-20, under the standing "switch on when complete" rule)

Source: SFDA's cosmetic ingredient lists under the Implementing Regulation of the Cosmetic Products Law, Article Four (prohibited, restricted, allowed colorants, preservatives and UV filters), as published 18 December 2026, saved in `data/sources/saudi/`. 2,325 rule cards. SFDA.CO/GSO 1943 is a paid standard and was not used. Review notes: `data/rules/saudi/review.md`.

| Decision | What it means in practice | Approved |
|---|---|---|
| Maxima printed as a bare number stay WARN (`sa-q-bare-number-limits`) | 25 entries print e.g. "0.05" where the EU says 5%. No unit is printed, so the checker shows SFDA's figure and says to confirm with SFDA; it never passes or fails on the %. | 2026-12-20 |
| Colorants not on SFDA's allowed list WARN (`sa-q-colorant-positive-list`) | The list is titled "allowed" but no Saudi text we can read bans unlisted colorants. An unlisted CI number WARNs ("check with SFDA"), never FAILs. | 2026-12-20 |
| Preservatives and UV filters not on SFDA's lists are not checked (`sa-q-preservative-uv-positive-lists`) | A label doesn't say why an ingredient is used. Listed under "Not checked". | 2026-12-20 |
| A ban outranks an older allowed entry (`sa-q-prohibited-and-allowed`) | 4-methylbenzylidene camphor is prohibited (1730) and still on the UV list (18). The ban is the later entry, so it FAILs. | 2026-12-20 |
| Haram animal-derived substances (prohibited 1752) are not checked (`sa-q-haram-animal-substances`) | Ingredient names don't show the source animal (collagen, gelatin, keratin can be plant or animal). Listed under "Not checked: check supplier certificates". The planned halal badge would build on this. | 2026-12-20 |

---

## India — ACTIVE (switched on 2026-12-20, under the standing "switch on when complete" rule)

Sources: Cosmetics Rules 2020 (G.S.R. 763(E)) and the 2025 amendment (G.S.R. 513(E)), saved in `data/sources/india/`. The main ingredient lists are in the BIS standard IS 4707, which the Rules adopt "as amended from time to time".

| Decision | What it means in practice | Approved |
|---|---|---|
| Use the current BIS IS 4707 (Part 1: 2020 + Amd. 1: 2023, colourants; Part 2: 2025 + Amd. 1: 2026, GNRAS and restricted ingredients; Part 3: 2025, preservatives; Part 4: 2022, UV filters), not the free 2017 copy | The 2017 edition is out of date and could ban or allow the wrong things. BIS standards are copyrighted, so the PDFs stay in `data/sources/india/bis/` (git-ignored) and only the derived rule cards are committed. | 2026-12-18 |
| ~~Hexachlorophene WARNs (soaps may contain up to 1% with a warning)~~ Replaced 2026-12-20, see below | The checker can't tell a soap from other products, so it shows the exception. | 2026-12-18 |
| Mercury: FAIL over 0.007% in eye products (as a preservative) or over 0.0001% elsewhere | Straight from rule 39(5). Mercury compounds count as the metal, so their % isn't checked. | 2026-12-18 |
| Lead and arsenic compounds WARN ("not for colouring") under rule 39(6); the BIS list bans lead compounds outright, so lead FAILs (2026-12-20, below) | The ban covers colouring use only; matched on names starting "Lead"/"Arsenic" ("Lead-free" doesn't match). | 2026-12-18 |
| PPD hair dyes WARN with the required caution legend; toothpaste fluoride WARNs (max 1000 ppm, stated on the pack) | Fluoride matched on names ending "fluoride" or "monofluorophosphate" (my reading; the rule names no compounds). | 2026-12-18 |

### IS 4707 lists and the Rules 2020 (decided 2026-12-20 on the decisions page)

| Decision | What it means in practice | Approved |
|---|---|---|
| Colourants with only a purity requirement WARN (`in-is4707-p1-q-purity-criteria`) | 50 colourants (e.g. titanium dioxide "Purity criteria as set out in Commission Directive 95/45/EC") WARN: check the supplier's spec. Unlike US certified colors, nothing guarantees the purity. | 2026-12-20 |
| Ingredients of human origin WARN (`in-is4707-p2a-q-human-origin`) | Banned, but the Central Licensing Authority may allow them case by case. "Human Oligopeptide-1" and other synthetic peptides don't match. | 2026-12-20 |
| Sodium perborate FAILs everywhere (`in-is4707-p2a-q-perborate`) | The powder hair-dye allowance ended 31 August 2025. Matched on the BIS names and, since 2026-12-20, the INCI name "Sodium Perborate" (CosIng record with CAS 11138-47-9). | 2026-12-20 |
| 9 hair dyes that are also permitted colourants WARN outside hair dyes (`in-is4707-p2b-q-colourant-overlap`) | E.g. Acid Red 33 in a lipstick; Part 1 allows them. Hair dyes keep the 0.5% cap. | 2026-12-20 |
| 19 hair-dye substances WARN in eye products (`in-is4707-p2b-q-eyelash-eye-products`) | Also allowed in professional eyelash tints, which the checker can't tell from mascara. | 2026-12-20 |
| 10 restricted entries for non-preservative use WARN (`in-is4707-p2b-q-preservative-footnote`) | Their limits apply only when the ingredient is not the preservative; Part 3 checks preservative use. | 2026-12-20 |
| Preservatives not on Part 3 are not checked (`in-is4707-p3-q-positive-list`) | The standard never says others are banned, and a label doesn't say which ingredient preserves. | 2026-12-20 |
| 10 dual-use preservatives (*) WARN, never FAIL on the % (`in-is4707-p3-q-dual-use`) | E.g. salicylic acid for anti-dandruff. Same as Taiwan. | 2026-12-20 |
| Limits counted "as acid", "as Hg", "as chlorhexidine": % checked only for the free acid; salts and esters WARN (`in-is4707-p3-q-counted-as`) | 0.5% sodium benzoate is about 0.42% benzoic acid; paraben limits are totals. Same as Taiwan. | 2026-12-20 |
| Product words read as categories (`in-is4707-p3-q-categories`) | "Mucous membranes" = eye, lip, oral; "oral" = toothpaste and mouthwash; Methylchloroisothiazolinone alone matches the MCI/MIT mixture entry. | 2026-12-20 |
| UV filters not on Part 4 are not checked (`in-is4707-p4-q-positive-list`) | No reliable way to spot an unlisted UV filter by name. | 2026-12-20 |
| Zinc oxide and titanium dioxide: 25% cap only in sunscreens (`in-is4707-p4-q-zno-tio2`) | Other products WARN; same as ASEAN. | 2026-12-20 |
| "(as acid)" UV limits: acids and octocrylene checked by %, salts WARN (`in-is4707-p4-q-as-acid`) | Octocrylene is checked as 10% of itself, the stricter reading. | 2026-12-20 |
| Nano forms match the normal entry and cap (`in-is4707-p4-q-nano`) | "Zinc Oxide (nano)", "Titanium Dioxide (nano)" and MBBT (nano), in `data/rules/india/curated-aliases.json`; note 3 treats the nano form as the same entry. | 2026-12-20 |
| Hexachlorophene FAILs everywhere (`in-rules-q-hexachlorophene-soap`) | Rule 39(4) allows soaps made in India up to 1%; the BIS list bans it with no exception and the checker has no soap category. Strictest wins; the soap exception is shown. Replaces the 2026-12-18 WARN. | 2026-12-20 |
| Plain "Mercury" in an eye product WARNs (`in-rules-q-mercury-eye`) | Only the Part 3 mercury preservatives (thiomersal, phenylmercuric salts) are allowed, up to 0.007% as Hg. Over that, FAIL. | 2026-12-20 |
| Lead acetate in a hair dye FAILs (`in-rules-q-lead-hair-dye`) | Rule 39(6) bans lead for colouring; BIS bans lead compounds in every cosmetic. | 2026-12-20 |
