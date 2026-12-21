# Japan rule cards: review list (step 3.1)

Statuses and limits come from the Standards for Cosmetics and the Tar Color Ordinance.
Interpretive choices:

- Mucosa column ("cosmetics that may be used on mucosa") is applied to LIP_PRODUCT, EYE_PRODUCT, ORAL_HYGIENE.
- "○" (no upper limit) is stored as a 100% cap; a blank cell means prohibited for that product type.
- Tar colors not in the Ordinance (names like "Red 299" or "赤色299号") FAIL; US-style names (Red 6, Red 7, Red 27, Yellow 5) are read with Japanese numbering.
- Zirconium in aerosols: WARN (the checker has no aerosol product type).

Rule contract (2026-12-18):

- Quotes: each Standards card quotes the Japanese name cell and its table row as printed in the MHLW database text (name and amount cells), plus the column header "100g中の最大配合量(g)" where the amount cells carry no unit (Appendix 2-3, 3, 4). Appendix 2-2 cards also quote the product-type heading each row falls under.
- Names: a curated label name printed in the saved sources stays inline; any other goes to curated-aliases.json, verified by scripts/verify_japan_curated.py as an exact EU CosIng INCI name (no CAS: the Japanese tables give none). Names marked INN are the INN CosIng gives for the record instead (e.g. Monobenzone on EU Annex II/178). Names in neither were dropped (listed below).
- Tar colors: US-style names ("Red 202", "Red No. 104 (1)"), short display names (赤202) and lake names pass the contract through the nameForms in src/lib/evals/contract/markets/japan.ts (approved reading, 2026-12-18).
- LIMIT_IN_QUOTE is still open for standards.json: in Appendix 2-3, 3 and 4 the unit is only in the column header; the amount cells are bare numbers (e.g. row "安息香酸 0.2" under header "100g中の最大配合量(g)").

Data corrections from the quotes (2026-12-18): Appendix 1 #3, #4 and #5 had been given the section 3-5 text of the Standards as their Japanese name (the parser started at the first mention of 別表第1). Fixed; status and citations unchanged:

- jp-std-1-3: Japanese name -> エストラジオール、エストロン又はエチニルエストラジオール以外のホルモン及びその誘導体
- jp-std-1-4: Japanese name -> 塩化ビニルモノマー
- jp-std-1-5: Japanese name -> 塩化メチレン

Targets that were curated names not printed in the sources now use the printed English name; the label name is a curated alias: jp-std-1-1 Dimethoxane -> 6-Acetoxy-2,4-dimethyl-m-dioxane, jp-std-1-5 Dichloromethane -> Methylene chloride, jp-std-1-11 Pregnenolone Acetate -> Progrenolone acetate, jp-std-1-18 Monobenzone -> Hydroquinone monobenzylether, jp-std-1-22 Pilocarpine -> Pilocalpine, jp-std-1-27 Hexachlorophene -> Hexachlorophen, jp-std-1-29 Formaldehyde -> Formalin, jp-std-1-30 Methanol -> Methyl alcohol. Lake cards (jp-tar-1-12, 2-48 to 2-50, 3-26, 3-27) now use the printed item as target.

Dropped (not printed in the sources, not an exact CosIng INCI or INN name): jp-std-1-1: Dimethoxane; jp-std-1-3: Cortisone, Dexamethasone, Hydrocortisone, Prednisolone; jp-std-1-5: Dichloromethane; jp-std-1-13: Phenylmercuric Borate, Phenylmercuric Nitrate; jp-std-1-19: 3,3',4',5-Tetrachlorosalicylanilide, Dibromsalan, Metabromsalan; jp-std-1-22: Pilocarpine; jp-std-1-26: Dibucaine, Procaine HCl; jp-std-1-29: ホルムアルデヒド; jp-std-3-1-15: Sodium Lauryldiaminoethylglycinate; jp-std-2-3-1: Zizyphus Jujuba Fruit Extract; jp-std-2-3-3: Coenzyme Q10; jp-std-3-2-18: Laurylisoquinolinium Bromide; jp-std-3-2-30: Methylchloroisothiazolinone/Methylisothiazolinone; jp-std-4-2-3: Methyl Diisopropyl Cinnamate; jp-std-4-2-17: Amyl Dimethyl PABA; jp-std-4-2-18: Padimate O; jp-std-4-2-20: Octyl Methoxycinnamate; jp-std-2-2-11: Borax.

Curated names per entry (inline = printed in the saved sources; curated = curated-aliases.json):

| Appendix | Entry | Inline | Curated (CosIng) |
|---|---|---|---|
| 1 | #1 6-Acetoxy-2,4-dimethyl-m-dioxane |  |  |
| 1 | #3 Hormones and those derivatives except estradiol, estrone and ethinylestradiol |  | Progesterone, Testosterone |
| 1 | #4 Vinyl chloride monomer | Vinyl Chloride |  |
| 1 | #5 Methylene chloride |  |  |
| 1 | #6 Bismuth compounds other than bismuth oxychloride (+ patterns ['^bismuth\\b(?!.*oxychloride)']) |  |  |
| 1 | #8 Cadmium compounds (+ patterns ['^cadmium\\b']) |  |  |
| 1 | #11 Progrenolone acetate |  | Pregnenolone Acetate |
| 1 | #12 Dichlorophene | Dichlorophen |  |
| 1 | #13 Mercury and its compounds (+ patterns ['^mercur(y|ic|ous)\\b', '^水銀']) | Mercury | Phenylmercuric Acetate (INN), Thimerosal |
| 1 | #14 Strontium compounds (+ patterns ['^strontium\\b']) |  |  |
| 1 | #16 Selenium compounds (+ patterns ['^selenium\\b']) |  | Selenium Sulfide |
| 1 | #17 Nitrofuran type compounds |  | Furazolidone (INN), Nitrofurantoin (INN), Nitrofurazone |
| 1 | #18 Hydroquinone monobenzylether | Hydroquinone Monobenzyl Ether | Monobenzone (INN) |
| 1 | #19 Halogenated salicylanilide |  | Tribromsalan (INN) |
| 1 | #20 Vitamin L1 and Vitamin L2 | Vitamin L1, Vitamin L2 |  |
| 1 | #22 Pilocalpine (+ patterns ['^pilocarpine\\b']) |  |  |
| 1 | #24 Inorganic fluorine compounds |  | Ammonium Fluoride, Potassium Fluoride, Sodium Fluoride, Sodium Monofluorophosphate, Stannous Fluoride |
| 1 | #26 Local anesthetics such as procaine | Procaine | Benzocaine (INN), Lidocaine, Lidocaine HCl, Tetracaine (INN) |
| 1 | #27 Hexachlorophen |  | Hexachlorophene |
| 1 | #29 Formalin |  | Formaldehyde |
| 1 | #30 Methyl alcohol | メタノール | Methanol |
| 2-1 | Aluminum chlorhydroxy allantoinate |  | Alcloxa |
| 2-1 | Cantharides tincture, ginger tincture or capsicum tincture | Cantharides Tincture, Ginger Tincture, Capsicum Tincture |  |
| 2-1 | Polyoxyethylene laurylether (8-10E.O.) |  | Laureth-10, Laureth-8, Laureth-9 |
| 3-1 | Benzoate |  | Ammonium Benzoate, Calcium Benzoate, Magnesium Benzoate, Potassium Benzoate, Sodium Benzoate |
| 3-1 | Photosensitizing dyes |  | Quaternium-45, Quaternium-51, Quaternium-73 |
| 3-1 | Chlorcresol |  | Chlorocresol, p-Chloro-m-Cresol |
| 3-1 | Salicylate |  | Calcium Salicylate, Magnesium Salicylate, MEA-Salicylate, Potassium Salicylate, Sodium Salicylate, TEA-Salicylate |
| 3-1 | Sorbic acid and sorbate | Sorbic Acid | Calcium Sorbate, Potassium Sorbate, Sodium Sorbate |
| 3-1 | Dehydroacetic acid and dehydroacetate | Dehydroacetic Acid | Sodium Dehydroacetate |
| 3-1 | Trichlorohydroxydiphenylether (Triclosan) | Triclosan |  |
| 3-1 | p-Oxybenzoic acid esters and their sodium salts |  | Benzylparaben, Butylparaben, Ethylparaben, Isobutylparaben, Isopropylparaben, Methylparaben, Propylparaben, Sodium Butylparaben, Sodium Ethylparaben, Sodium Isobutylparaben, Sodium Methylparaben, Sodium Propylparaben |
| 3-1 | Sodium lauryldiaminoethylglycine |  |  |
| 3-1 | Resorcin |  | Resorcinol |
| 4-1 | Homomenthyl salicylate |  | Homosalate |
| 4-1 | 2-Cyano-3,3-diphenyl prop-2-enoic acid 2-ethylhexyl ester (octocrylene) | Octocrylene |  |
| 4-1 | Glyceryl mono-2-ethylhexanoate di-p-methoxycinnamate |  | Glyceryl Ethylhexanoate Dimethoxycinnamate |
| 4-1 | p-Aminobenzoic acid and its esters |  | Ethyl PABA, Glyceryl PABA, PABA |
| 4-1 | 4-tert-Butyl-4’-methoxy dibenzoylmethane |  | Avobenzone (INN), Butyl Methoxydibenzoylmethane |
| 2-3 | Jujube Extract |  |  |
| 2-3 | Ubidecarenone |  | Ubiquinone |
| 3-2 | Isopropylmethylphenol |  | o-Cymen-5-ol |
| 3-2 | Chlorhexidine hydrochloride |  | Chlorhexidine Dihydrochloride |
| 3-2 | o-Phenyl phenol | o-Phenylphenol |  |
| 3-2 | Chlorhexidine gluconate |  | Chlorhexidine Digluconate |
| 3-2 | Chlorxylenol |  | Chloroxylenol |
| 3-2 | 1,3-Dimethylol-5, 5-dimethylhydantoin |  | DMDM Hydantoin |
| 3-2 | Alkylisoquinolinium bromide |  |  |
| 3-2 | Trichlorocarbanilide |  | Triclocarban |
| 3-2 | p-Chlorphenol |  | p-Chlorophenol |
| 3-2 | Halocarban |  | Cloflucarban |
| 3-2 | Methyl isothiazolinone | Methylisothiazolinone |  |
| 3-2 | Methylchloro isothiazolinone and methyl isothiazolinone solution | Methylchloroisothiazolinone |  |
| 3-2 | N,N”-Methylenebis[N’-(3-hydroxymethyl-2,5-dioxo-4-imidazolidinyl)urea] |  | Imidazolidinyl Urea |
| 4-2 | Octyl salicylate |  | Ethylhexyl Salicylate, Octisalate (INN) |
| 4-2 | Methyl-2, 5-diisopropylcinnamate |  |  |
| 4-2 | 2-[4-(diethylamino)-2-hydroxybenzyl] benzoic acid hexylester |  | Diethylamino Hydroxybenzoyl Hexyl Benzoate |
| 4-2 | Dihydroxydimethoxybenzophenone |  | Benzophenone-6 |
| 4-2 | Sodium dihydroxydimethoxybenzophenone disulfonate |  | Benzophenone-9 |
| 4-2 | Dihydroxybenzophenone | Benzophenone-1 |  |
| 4-2 | Dimethicodiethyl-benzal malonate |  | Polysilicone-15 |
| 4-2 | Dimethoxybenzylidenedioxo-imidazolidine 2-ethylhexyl propionate |  | Ethylhexyl Dimethoxybenzylidene Dioxoimidazolidine Propionate |
| 4-2 | Tetrahydroxybenzophenone |  | Benzophenone-2 |
| 4-2 | 2,4,6-Tris [4-(2-ethylhexyloxycarbonyl) anilino] -1,3,5-triazine |  | Ethylhexyl Triazone |
| 4-2 | Amyl p-dimethylaminobenzoate |  |  |
| 4-2 | 2-Ethylhexyl p-dimethylaminobenzoate |  | Ethylhexyl Dimethyl PABA |
| 4-2 | 2-Ethylhexyl p-methoxycinnamate |  | Ethylhexyl Methoxycinnamate, Octinoxate (INN) |
| 4-2 | 2,4-Bis-[{4-(2-ethylhexyloxy)-2-hydroxy}-phenyl]-6-(4-methoxyphenyl)-1,3,5-triazine |  | Bemotrizinol (INN), Bis-Ethylhexyloxyphenol Methoxyphenyl Triazine |
| 4-2 | 2-Hydroxy-4-methoxybenzophenone |  | Benzophenone-3, Oxybenzone (INN) |
| 4-2 | Hydroxymethoxybenzophenone sulfonate and its trihydrate |  | Benzophenone-4, Sulisobenzone (INN) |
| 4-2 | Sodium hydroxymethoxybenzophenone sulfonate | Benzophenone-5 |  |
| 4-2 | Phenylbenzimidazole sulfonic acid |  | Ensulizole (INN) |
| 4-2 | 2,2’-methylenebis(6-(2H-benzotriazole-2-yl)-4-(1,1,3,3-tetramethylbutyl)phenol |  | Bisoctrizole (INN), Methylene Bis-Benzotriazolyl Tetramethylbutylphenol |
| 2-2 | Undecylenic acid monoethanolamide |  | Undecylenamide MEA |
| 2-2 | Zinc p-phenolsulfonate |  | Zinc Phenolsulfonate |
| 2-2 | 2-(2-Hydroxy-5-methylphenyl) benzotriazole | Drometrizole |  |
| 2-2 | Cysteamine Hydrochloride |  | Cysteamine HCl |
| 2-2 | Estradiol, estrone and ethinylestradiol | Estradiol, Estrone, Ethinylestradiol |  |
| 2-2 | Aminoether type antihistamines | Diphenhydramine | Diphenhydramine HCl |
| 2-2 | Sodium pyroborate |  | Sodium Borate |
