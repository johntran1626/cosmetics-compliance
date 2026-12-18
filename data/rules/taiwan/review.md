# Taiwan prohibited list: review notes

Source: Taiwan TFDA Prohibited List (化粧品禁止使用成分表, 衛授食字第1131601051號, 2024-03-21). 658 cards from entries 1–659.
Cards that took extra English names through the CAS bridge: 194.

Not a card: #646 sourcing rule (bovine/ovine material from BSE countries), no ingredient name.

## Conditional bans (WARN): 18

- #1: Mercury and its compounds (化粧品防腐劑成分名稱及使用限制表中另有規定者除外)化粧品於製造過程中，如因所需使用原料或其他因素，且技術上無法避免，致含自然殘留微量時，則其最終製品中所含不純物重金屬汞之殘留量，不得超過1 ppm。
- #8: Sodium borate含微量 Sodium borate 用以乳化 Beeswax 及 Bleached Beeswax 者，不在此限，惟其含量不得超過0.76%。
- #11: Cells, tissues or products of human origin經中央主管機關就個別業者之各別外泌體個案審查通過者，不在此限 註 。
- #12: Hydroxy-8-quinoline and its sulphate使用於染髮、燙髮產品中，用作 Hydrogen peroxide 之安定劑不得超過0.03% (以 base 計)。
- #15: 6-Methylcoumarin (口腔製劑另有規定者除外)
- #26: Chromium; Chromic acid and its salts (化粧品色素成分使用限制表中另有規定者除外)
- #33: Fluorine compounds（as Inorganic compounds）(口腔製劑另有規定者除外)
- #36: Hydrogen peroxide 使用於染髮、燙髮及牙齒美白產品當氧化劑除外。
- #48: p-Phenylenediamine (使用於染髮產品除外)
- #54: Selenium and its compounds (使用於髮類產品之 Selenium disulfide 除外)
- #55: Strontium compounds (口腔製劑另有規定者除外)
- #60: Zirconium and its compounds （用作色素之 zirconium lakes, salts, pigments 及化粧品成分使用限制表中另有規定者除外。）
- #68: Cantharides, Cantharis vesicatoria Cantharides tincture 用於髮類產品之規定，應參考化粧品成分使用限制表。
- #310: Verbena essential oils (Lippia citriodora Kunth.) (馬鞭草油) (Verbena absolute (Lippia citriodora Kunth.)除外)
- #314: Amorphophallus rivieri Durieu (Amorphophallus konjac) (蒟蒻)經精化、去毒程序而製成之食用蒟蒻除外。
- #324: Barium salts硫酸鋇及色素之不溶性鋇鹽(salts)、麗基(lakes)和顏料(pigments)除外。
- #351: Pitch, coal tar, high -temp., heat-treated, if it contains > 0.005% w/w benzo[a]pyrene
- #394: Creosote, if it contains > 0.005 % w/w benzo[a]pyrene

## Hair-dye-only bans (WARN, 不得使用於染髮用途化粧品): 109

Entries: #246, #247, #250, #251, #253, #255, #259, #260, #261, #262, #263, #264, #265, #266, #267, #268, #269, #270, #274, #275, #276, #281, #285, #286, #287, #288, #289, #290, #291, #292, #293, #294, #295, #296, #297, #298, #573, #574, #575, #576, #577, #578, #579, #580, #581, #582, #583, #584, #585, #586, #587, #588, #589, #590, #591, #592, #593, #594, #595, #596, #597, #598, #599, #600, #601, #602, #603, #604, #605, #606, #607, #608, #609, #610, #611, #612, #613, #614, #615, #616, #617, #618, #619, #620, #621, #622, #623, #624, #625, #626, #627, #628, #629, #630, #631, #632, #633, #634, #635, #636, #637, #638, #639, #640, #641, #642, #643, #644, #645

## Residue-capped bans (FAIL; the residue limit is in the text): 18

- #21: Arsenic and its compounds
- #22: Cadmium and its compounds
- #27: Dibutyl phthalate
- #30: Dioxane
- #34: Formaldehyde(Formalin)
- #38: Lead and its compounds
- #105: Acrylamide
- #111: Asbestos
- #186: Benzyl butyl phthalate (BBP)
- #188: bis(2-Ethylhexyl) phthalate (Diethylhexyl phthalate)
- #189: Bis(2-methoxyethyl) phthalate (Dimethoxyethyl phthalate)
- #202: 1,2-Benzenedicarboxylic acid, dipentylester, branched and linear; n-Pentyl-isopentylphthalate; di-n-Pentyl phthalate; Diisopentylphthalate
- #284: Di-n-octyl phthalate
- #299: diethylene glycol
- #302: Methyl alcohol
- #309: Safrole (Shikimol)
- #325: Tetrahydrocannabinols
- #326: Nonylphenol and Nonylphenol polyethylene glycol ether

## Name patterns written per entry: 80

- #1 Mercury and its compounds: `^mercury(?=\s|$)`, `^(phenyl)?mercuric(?=\s|$)`
- #11 Cells, tissues or products of human origin: `^human\b(?!.*peptide)`
- #20 Antimony and its compounds: `^antimony(?=\s|$)`
- #21 Arsenic and its compounds: `^arsenic(?=\s|$)`
- #22 Cadmium and its compounds: `^cadmium(?=\s|$)`
- #26 Chromium; Chromic acid and its salts: `^chrom(ium|ic)(?=\s|$)`
- #38 Lead and its compounds: `^lead(?=\s|$)`
- #54 Selenium and its compounds: `^selenium(?=\s|$)`
- #55 Strontium compounds: `^strontium(?=\s|$)`
- #60 Zirconium and its compounds: `^zirconium(?=\s|$)`
- #61 Aconitum napellus L. (leaves, roots and galenical preparations): `^aconitum napellus\b`
- #62 Adonis vernalis L. and its preparations: `^adonis vernalis\b`
- #63 Ammi majus L. and its galenical preparations: `^ammi majus\b`
- #64 Anamirta cocculus L. (fruit): `^anamirta cocculus\b.*\bfruit\b`
- #65 Apocynum cannabinum L. and its preparations: `^apocynum cannabinum\b`
- #66 Aristolochic acid and its salts; Aristolochia spp. and their preparations: `^aristolochia\b`
- #67 Atropa belladonna L. and its preparations: `^atropa belladonna\b`
- #69 Chenopodium ambrosioides L. (essential oil): `^chenopodium ambrosioides\b.*\boil\b`
- #70 Claviceps purpurea Tul., its alkaloids and galenical preparations: `^claviceps purpurea\b`
- #71 Colchicum autumnale L. and its galenical preparations: `^colchicum autumnale\b`
- #72 Conium maculatum L. (fruit, powder, galenical preparations): `^conium maculatum\b`
- #73 Croton tiglium L. (oil): `^croton tiglium\b.*\boil\b`
- #74 Datura stramonium L. and its galenical preparations: `^datura stramonium\b`
- #76 Hyoscyamus niger L. (leaves, seeds, powder and galenical preparations): `^hyoscyamus niger\b`
- #77 Ipecacuanha (Cephaelis ipecacuanha Brot. and related species) (roots, powder and galenical preparations): `^cephaelis ipecacuanha\b`
- #78 Juniperus sabina L. (leaves, essential oil and galenical preparations): `^juniperus sabina\b`
- #79 Oil from the seeds of Laurus nobilis L.: `^laurus nobilis\b.*\bseed\b.*\boil\b`
- #80 Lobelia inflata L. and its galenical preparations: `^lobelia inflata\b`
- #81 Physostigma venenosum Balf.: `^physostigma venenosum\b`
- #82 Phytolacca spp. and their preparations: `^phytolacca\b`
- #83 Pilocarpus jaborandi Holmes and its galenical preparations: `^pilocarpus jaborandi\b`
- #84 Prunus laurocerasus L. (cherry laurel water): `^prunus laurocerasus\b.*\bwater\b`
- #85 Pyrethrum album L. and its galenical preparations: `^pyrethrum album\b`
- #86 Schoenocaulon officinale Lind (seeds and galenical preparations): `^schoenocaulon officinale\b`
- #87 Solanum nigrum L. and its galenical preparations: `^solanum nigrum\b`
- #88 Strophanthus species and their galenical preparations: `^strophanthus\b`
- #89 Strychnos species and their galenical preparations: `^strychnos\b`
- #90 Thevetia neriifolia Juss., glycoside extract: `^thevetia neriifolia\b`
- #91 Urginea scilla Steinh. and its galenical preparations: `^urginea scilla\b`
- #92 Veratrum spp. and their preparations: `^veratrum\b`
- #98 Hirudo: `^hirudo\b`
- #228 Areca catechu L.: `^areca catechu\b`
- #229 Asarum blumei Duch.: `^asarum blumei\b`
- #230 Brucea javanica (L.) Merr.: `^brucea javanica\b`
- #231 Bufo melanostictus: `^bufo melanostictus\b`
- #232 Clematis chinensis Osbeck: `^clematis chinensis\b`
- #233 Convallaria majalis L. (Convallaria keiskei Miq.): `^convallaria (majalis|keiskei)\b`
- #234 Coriaria sinica Maxim.: `^coriaria sinica\b`
- #235 Derris trifoliata Lour.: `^derris trifoliata\b`
- #236 Ephedra Tourn. ex L, (Ephedraceae).: `^ephedra\b`
- #237 Euphorbia lathyris L.: `^euphorbia lathyris\b`
- #238 Illicium lanceolatum A.C. Smith: `^illicium lanceolatum\b`
- #239 Lycoris radiata Herb.: `^lycoris radiata\b`
- #240 Nerium indicum Mill.: `^nerium indicum\b`
- #241 Phytolacca acinosa Roxb.: `^phytolacca acinosa\b`
- #242 Pinellia ternata (Thunb.) Breit.: `^pinellia ternata\b`
- #243 Rhododendron molle G. Don: `^rhododendron molle\b`
- #244 Sinapis alba L.: `^sinapis alba\b`
- #310 Verbena essential oils (Lippia citriodora Kunth.): `^lippia citriodora\b.*\boil\b`
- #311 Costus root oil (Saussurea lappa Clarke): `^saussurea lappa\b.*\broot\b.*\boil\b`
- #312 Fig leaf absolute (Ficus carica L.): `^ficus carica\b.*\bleaf\b.*\babsolute\b`
- #313 Alocasia cucullata (Lour.) Schott: `^alocasia cucullata\b`
- #314 Amorphophallus rivieri Durieu (Amorphophallus konjac): `^amorphophallus (rivieri|konjac)\b`
- #315 Alocasia macrorrhiza(L.)Schott (Alocasia odora (Roxb.) K. Koch): `^alocasia (macrorrhiza|odora)\b`
- #316 Catharanthus roseus (L.) G. Don: `^catharanthus roseus\b`
- #317 Cerbera manghas L.: `^cerbera manghas\b`
- #318 Ranunculus L.,(Ranunculaceae): `^ranunculus\b`
- #319 Crotalaria sessiliflora L.: `^crotalaria sessiliflora\b`
- #320 Dioscorea hispida Dennst.: `^dioscorea hispida\b`
- #321 Gelsemium elegans Benth.: `^gelsemium elegans\b`
- #322 Stellera chamaejasme L.: `^stellera chamaejasme\b`
- #323 Anemone hupehensis Lemoine: `^anemone hupehensis\b`
- #324 Barium salts: `^barium(?=\s|$)(?!\s+sulfate$)`
- #395 Drosera peltata Sm. var. Multisepala Y. Z. Ruan: `^drosera peltata\b`
- #396 Skimmia reevesiana Fortune: `^skimmia reevesiana\b`
- #397 Typhonium giganteum Engl.: `^typhonium giganteum\b`
- #398 Sapium sebiferum (L.) Roxb.: `^sapium sebiferum\b`
- #647 Alanroot oil(Inula helenium L.): `^inula helenium\b.*\boil\b`
- #648 Rauwolfia serpentina L., alkaloids and their salts: `^rauwolfia serpentina\b`
- #650 Tripterygium wilfordii Hook.f.: `^tripterygium wilfordii\b`
