# India IS 4707 Part 3 (preservatives): review notes

Source: IS 4707 (Part 3) : 2025, "List of Preservatives Allowed in Cosmetics with Restriction" (BIS, August 2025; effectiveDate 2025-08-01 as no day is printed). No amendment issued. Annex A rows i-liii plus one unnumbered row (salicylic acid, printed between iii and iv): 54 entries, 64 cards. Built by scripts/ingest_india_is4707_part3.py; every name and quote is checked against the PDF text.

Every card is RESTRICTED (the standard's title: "allowed with restriction"). Whether a preservative that is not on this list may be used at all (positive list) is a decision item, not encoded.

## Capped and checked: 41

- i Benzoic acid: a) 2.5 percent (acid); b) 1.7 percent (acid); c) 0.5 percent (acid); a) Rinse-off products except oral products; b) Oral products; and c) Leave on products
- iii Propionic acid: 2 percent (acid)
- iv Sorbic acid: 0.6 percent (acid)
- v o-Phenylphenol: a) 0.2 percent (as phenol); b) 0.15 percent (as phenol); a) Rinse-off products; and b) Leave-on products
- viii Chlorobutanol: 0.5 percent
- ix 4-Hydroxybenzoic acid (a): a) 0.4 percent (as acid) for single ester, 0.8 percent (as acid) for mixtures of esters
- x Dehydroacetic acid: 0.6 percent (as acid)
- xi Formic acid: 0.5 percent (as acid)
- xii Dibromohexamidine Isethionate: 0.1 percent
- xv Undecylenic acid: 0.2 percent (as acid)
- xvi Hexetidine: 0.1 percent
- xvii 5-Bromo-5-nitro-1,3-dioxane: 0.1 percent; Rinse-off products
- xviii Bronopol: 0.1 percent
- xix Dichlorobenzyl Alcohol: 0.15 percent
- xxi Chlorocresol: 0.2 percent; barred: EYE_PRODUCT, LIP_PRODUCT, ORAL_HYGIENE
- xxiii Chloroxylenol: 0.5 percent
- xxiv Imidazolidinyl urea: 0.6 percent
- xxv Polyaminopropyl biguanide: 0.1 percent
- xxvi Phenoxyethanol: 1.0 percent
- xxvii Methenamine: 0.15 percent
- xxix DMDM Hydantoin: 0.6 percent
- xxxi Piroctone Olamine: a) 1.0 percent; b) 0.5 percent; a) Rinse-off products; b) others products
- xxxii Bromochlorophene: 0.1 percent
- xxxiii o-Cymen-5-ol: 0.1 percent
- xxxiv Methylchloroisothiazolinone and Methylisothiazolinone: 0.0015 percent (of a mixture in the ratio 3 : 1 of 5-chloro-2-methylisothiazol-3(2H)-one and 2-methylisothiazol-3(2H)-one); Rinse-off products
- xxxv Chlorhexidine: 0.3 percent (as chlorhexidine)
- xxxvii Cetrimonium bromide: 0.1 percent
- xxxviii Dimethyl Oxazolidine: 0.1 percent
- xxxix Diazolidinyl Urea: 0.5 percent
- xl Hexamidine: 0.1 percent
- xli Glutaral: 0.1 percent
- xlii 7-Ethylbicyclooxazolidine: 0.3 percent; barred: EYE_PRODUCT, LIP_PRODUCT, ORAL_HYGIENE
- xliii Chlorphenesin: 0.3 percent
- xliv Sodium Hydroxymethylglycinate: 0.5 percent
- xlv Silver chloride: 0.004 percent (as AgCl); barred: EYE_PRODUCT, LIP_PRODUCT, ORAL_HYGIENE
- xlvi Benzethonium Chloride: 0.1 percent; (a) Rinse-off products; (b) Leave-on products other than oral products
- xlviii Benzylhemiformal: 0.15 percent; Rinse-off products
- xlix Iodopropynyl butylcarbamate: a) 0.02 percent; b) 0.01 percent; c) 0.0075 percent; a) Rinse-off products; b) Leave-on products; c) Deodorants/Anti-perspirants; barred: LIP_PRODUCT, ORAL_HYGIENE
- l Methylisothiazolinone: 0.0015 percent; Rinse-off products
- lii Citric acid (and) Silver citrate: 0.2 percent, corresponding to 0.0024 percent of silver; barred: EYE_PRODUCT, ORAL_HYGIENE
- liii Hydroxyethoxyphenyl Butanone: 0.7 percent

## (*) entries, text only (WARN, never FAIL on the cap): 10

Note 1: substances marked (*) may be used at other concentrations for other purposes apparent from the product (deodorants in soaps, anti-dandruff agents in shampoos). In entry xxxvii only three of the seven names carry (*): those three are a separate text-only card; the other four keep the 0.1 percent cap.

- unnumbered Salicylic acid
- vi Zinc pyrithione
- vii Sodium sulfite
- xx Triclocarban
- xxviii Climbazole
- xxx Benzyl alcohol
- xxxvi Phenoxyisopropanol
- xxxvii Cetrimonium chloride (star)
- xlvii Benzalkonium chloride
- li Ethyl Lauroyl Arginate HCl

## Cap counted as another moiety: product scope only, no % check (WARN): 12

"(acid)" / "(as acid)": the free acid's card is checked; salts and esters get this card. Parabens: the esters' caps are "as acid" and the mixture totals (0.8 percent; butyl + propyl 0.14 percent) cannot be checked per ingredient. Thiomersal and phenylmercuric salts: counted as Hg, eye products only.

- i Sodium Benzoate (salts): as acid
- ii Potassium benzoate: as acid
- iii Sodium propionate (salts): as acid
- iv Potassium sorbate (salts): as acid
- ix Methylparaben (a-esters): as acid (and 0.8 percent for a mixture of esters)
- ix Propylparaben (b): as acid, summed over butyl- and propylparaben and their salts
- x Sodium dehydroacetate (salts): as acid
- xi Sodium formate (salts): as acid
- xiii Thiomersal: as mercury (Hg)
- xiv Phenyl Mercuric Acetate: as mercury (Hg)
- xv Sodium undecylenate (salts): as acid
- xxxv Chlorhexidine Digluconate (salts): as chlorhexidine

## Kept as text (WARN): 1

- xxii Triclosan: allowed only in a list of product kinds (toothpastes, hand and body soaps, non-spray deodorants, face powders, blemish concealers, nail cleaners; mouthwashes at 0.2 percent) that does not map onto the app's categories (toothpaste and mouthwash are both oral hygiene with different caps).

## Entries split into several cards

- i: Benzoic acid; Sodium Benzoate (salts)
- iii: Propionic acid; Sodium propionate (salts)
- iv: Sorbic acid; Potassium sorbate (salts)
- ix: 4-Hydroxybenzoic acid (a); Methylparaben (a-esters); Propylparaben (b)
- x: Dehydroacetic acid; Sodium dehydroacetate (salts)
- xi: Formic acid; Sodium formate (salts)
- xv: Undecylenic acid; Sodium undecylenate (salts)
- xxxv: Chlorhexidine; Chlorhexidine Digluconate (salts)
- xxxvii: Cetrimonium bromide; Cetrimonium chloride (star)

## Category words

- "mucous membranes" = eye, lip and oral products (xxi, xlii); "oral products" = oral hygiene; "eye and lip products" (xlv, lii, xlix) as written.
- xiii, xiv "Eye products": only eye products (fields).
- i: oral products 1.7 percent apply to oral hygiene whatever the product type; rinse-off 2.5, leave-on 0.5.
- xlvi Benzethonium chloride: 0.1 percent in rinse-off and leave-on; "leave-on other than oral" is text.
- xxxiv: the label name "Methylchloroisothiazolinone" alone matches the mixture entry (it is only sold in the 3:1 mixture); the cap is the mixture's.

## Conditions written as text ("Other limitations" / "Label warnings")

Children under 3 (salicylic acid, parabens b, IPBC, silver chloride), children under 10 (ethyl lauroyl arginate), sprays/aerosols (viii, x, xli, li), inhalation (xxv, salicylic acid), nitrosamines (xvii, xviii), pH (xxxviii), purity (xx), releasable formaldehyde (xliv), body lotions and creams (xlix), MIT vs MCI/MIT mutually exclusive (xxxiv, l), label wordings. Such a card WARNs below 80 percent of the cap.

## Rule contract (2026-12-18)

- Every capped card also quotes the column (3) cell stating each cap (e.g. "0.1 percent", "a) 1.0 percent"), taken from the entry's limit as printed and checked against the PDF text.

## Oddities in the source

- The salicylic acid row has no Sl No; its citation is "India IS 4707 Part 3/unnumbered (Salicylic acid)".
- Cross-references use the EU Annex V numbers: parabens "entry 11a and b", footnote 2A "entry 55", footnote 7 "entry 37 of Part 3" (meaning xxxiv and l here).
- xxi Chlorocresol: CAS printed 59-50-60 (not a valid CAS; 59-50-7 is chlorocresol). CAS not used for matching.
- lii: "0.0024s percent of silver" (stray s).
- Note 4 (formaldehyde releasers: label "contains formaldehyde" above 0.05 percent formaldehyde) is not on any card: it depends on the finished product's free formaldehyde.
