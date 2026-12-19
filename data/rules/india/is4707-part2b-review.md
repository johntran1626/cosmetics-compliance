# India IS 4707 Part 2 Annex B (restricted): review notes

Source: IS 4707 (Part 2) : 2025 (Fifth Revision, BIS, August 2025), Annex B "List of substances which cosmetic products must not contain except subject to restrictions and conditions laid down", with Amendment No. 1 (October 2026). Built by `scripts/ingest_india_is4707_part2b.py`.

## Counts

- Entries in the source: 317 rows: Sl No 1-313 plus 8a, 8b, 8c, 10a, 10b, 15a and 99a (last Sl No 313; 99a is printed "99 a").
- Amendment No. 1 deletes Sl No 303, 304 (menthol; camphor): no card.
- Cards: 315 (one per entry; no entry split).
- Structured (field and/or % checked): 148.
- Field or product type checked, % kept as text (limit counted as another moiety): 39.
- Kept as text (WARN with the official wording): 128.
- effectiveDate 2025-08-01 (the standard prints "August 2025"); amended entries 2026-10-01 (the amendment prints "October 2026").

## Amendment No. 1 (October 2026)

- Sl No 66-89 substituted: cards built from the amendment's rows, cited "(Amd. 1)". Columns that differ from the 2025 text (by column number; whitespace ignored):
  - 66: (5)
  - 67: (5)
  - 68: (2), (5)
  - 69: (5)
  - 70: (3), (5)
  - 71: (5)
  - 72: (2), (5)
  - 73: (5)
  - 74: (5)
  - 75: (5)
  - 76: (5)
  - 77: (2), (5)
  - 78: (5)
  - 79: (2), (5)
  - 80: (2), (5)
  - 81: (5)
  - 82: (5)
  - 83: (2), (5)
  - 84: (2), (5)
  - 85: (2), (5)
  - 86: (5)
  - 87: (2), (5)
  - 88: (2), (5)
  - 89: (2), (5)
- Sl No 300 and 301: column (5) cross-references corrected ('(Sl No 301)' for '(Sl No 304)'; '(Sl No 300)' for '(Sl No 303)'); cited "(Amd. 1)", effective 2026-10-01.
- Sl No 303 and 304 deleted.

## Mapping

Column (3) phrases -> app categories: hair dye substance in (non-)oxidative hair dye products -> that hair dye category; products for colouring eyelashes (and eyebrows) -> eye products; oral products / toothpaste -> oral hygiene; hair (care) products -> hair care, hair dyes, waving/straightening; rinse-off hair products -> the same, rinse-off; leave-on hair products -> hair care, leave-on; leave-on / rinse-off products -> that product type; nail products -> nail products and artificial nails; artificial nail systems; depilatories; hair waving or straightening / hair straighteners; antiperspirants / deodorants -> deodorants and antiperspirants; antidandruff shampoos -> hair care, rinse-off; other products / other uses -> fallback limit. 'All cosmetic products, with the exception of oral products' and 'Not to be used in oral products' -> excluded from oral hygiene. Any other phrase keeps the whole entry as text.

## Kept as text (WARN): 128

- 1 Thioglycollic acid and its salts: limit not a plain percent: 1) 8 percent; and 2) 11 percent
- 4 Ammonia: limit calculated as NH 3
- 12 Hydrogen peroxide: limit not a plain percent: 12 percent of H O (40 2 2 volumes), present or released
- 14 Potassium hydroxide: limit not a plain percent: 1) 2 percent  2) 4.5 percent
- 15a Potassium hydroxide: field not mapped: Callosity softner/remover
- 16 Lithium hydroxide: limit not a plain percent: 1) 2 percent  2) 4.5 percent
- 17 Calcium hydroxide: field not mapped: Hair straighteners containing two components: Calcium hydrox
- 19 Sodium nitrite: field not mapped: Rust inhibitor
- 20 Nitromethane: field not mapped: Rust inhibitor
- 24 Water-soluble zinc salts: limit calculated as zinc
- 45 Benzyl alcohol: preservative footnote (Part 3 governs preservative use)
- 51 Oxyquinoline sulphate: field not mapped: Stabilizer for hydrogen peroxide in rinse-off hairs products
- 52 Methyl alcohol: field not mapped: Denaturant for ethanol and isopropyl alcohol
- 53 Etidronic acid: field not mapped: Soap
- 54 Phenoxyisopropanol: preservative footnote (Part 3 governs preservative use)
- 56 Strontium chloride: field not mapped: Shampoo and face products
- 58 Talc: field not mapped: Powdery products intended to be used for children under thre
- 59 Fatty acid dialkylamides and dialkanolamides: limit not a plain percent: Maximum secondary amine content 0.5 percent
- 60 Monoalkylamines, monoalkanolamines and their salts: limit not a plain percent: Maximum secondary amine content 0.5 percent
- 61 Trialkylamines, trialkanolamines and their salts: a part without a limit beside an all-products part
- 62 Strontium hydroxide: field not mapped: pH regulator in depilatories
- 64 Benzalkonium chloride: preservative footnote (Part 3 governs preservative use)
- 65 Polyacrylamides: field not mapped: Body care leave on products
- 66 Amyl cinnamal: no field and no limit
- 67 Cinnamyl alcohol: no field and no limit
- 68 Citral: no field and no limit
- 69 Eugenol: no field and no limit
- 70 Hydroxycitronellal: a part without a limit beside an all-products limit
- 71 Isoeugenol: a part without a limit beside an all-products limit
- 72 Amylcinnamyl alcohol: no field and no limit
- 73 Benzyl Salicylate: no field and no limit
- 74 Cinnamal: no field and no limit
- 75 Coumarin: no field and no limit
- 76 Geraniol: no field and no limit
- 77 Anisyl alcohol: no field and no limit
- 78 Benzyl cinnamate: no field and no limit
- 79 Farnesol: no field and no limit
- 80 Butylphenyl methylpropional: no field and no limit
- 81 Linalool: no field and no limit
- 82 Benzyl benzoate: no field and no limit
- 83 Citronellol: no field and no limit
- 84 Hexyl cinnamaldehyde: no field and no limit
- 85 Limonene: no field and no limit
- 86 Methyl Oct-2-ynoate: limit not a plain percent: 0.01 percent when used alone. When present in combination wi
- 87 alpha-Isomethyl ionone: no field and no limit
- 88 Evernia prunastri extract: no field and no limit
- 89 Evernia furfuracea extract: no field and no limit
- 93 Musk xylene: limit not a plain percent: 1.0 percent in fine fragrance
- 94 Musk ketone: limit not a plain percent: 1.4 percent in fine fragrance
- 95 Salicylic acid: preservative footnote (Part 3 governs preservative use)
- 96 Inorganic sulfites and bisulfites: preservative footnote (Part 3 governs preservative use)
- 97 Triclocarban: preservative footnote (Part 3 governs preservative use)
- 98 Zinc pyrithione: preservative footnote (Part 3 governs preservative use)
- 99 Glyoxal: limit not a plain percent: 100 mg/kg
- 99a Methyl eugenol: field not mapped: Fine fragrance
- 100 Abies Alba Cone Oil: no field and no limit
- 101 Abies Pectinata Oil: no field and no limit
- 102 Abies Sibirica Oil: no field and no limit
- 103 Abies Balsamea Needle Oil: no field and no limit
- 104 Pinus Mugo Pumilio Twig Leaf Extract: no field and no limit
- 105 Pinus Mugo Leaf Oil: no field and no limit
- 106 Pinus Sylvestris Oil: no field and no limit
- 107 Pinus Nigra Bud/Needle Extract: no field and no limit
- 108 Pinus Palustris Leaf Extract: no field and no limit
- 109 Pinus Pinaster Twig Leaf Oil: no field and no limit
- 110 Pinus Pumila Twig Leaf Extract: no field and no limit
- 111 Pinus Strobus Bark Extract: no field and no limit
- 112 Pinus Cembra Twig Leaf Oil: no field and no limit
- 113 Pinus Cembra Twig Leaf Extract Acetylated: no field and no limit
- 114 Picea Mariana Leaf Extract: no field and no limit
- 115 Thuja Occidentalis Bark Extract: no field and no limit
- 116 3,7,7-Trimethylbicyclo[4.1.0]hept-3-ene (isodiprene): no field and no limit
- 117 Cedrus Atlantica Bark Extract: no field and no limit
- 118 Cupressus Sempervirens Leaf Oil: no field and no limit
- 119 Turpentine: no field and no limit
- 120 Turpentine oil and rectified oil: no field and no limit
- 121 Turpentine: no field and no limit
- 122 Terpene alcohols acetates: no field and no limit
- 123 Terpene hydrocarbons: no field and no limit
- 124 Terpenes and terpenoids: no field and no limit
- 125 Terpene and terpenoids: no field and no limit
- 126 alphaterpinene: no field and no limit
- 127 gammaterpinene: no field and no limit
- 128 Terpinolene: no field and no limit
- 129 Acetyl Hexamethyl indan: a part without a limit beside an all-products part
- 130 Allyl butyrate: no field and no limit
- 131 Allyl cinnamate: no field and no limit
- 132 Allyl cyclohexylacetate: no field and no limit
- 133 Allyl cyclohexylpropionate: no field and no limit
- 134 Allyl heptanoate: no field and no limit
- 135 Allyl Caproate: no field and no limit
- 136 Allyl isovalerate: no field and no limit
- 137 Allyl octanoate: no field and no limit
- 138 Allyl phenoxyacetate: no field and no limit
- 139 Allyl phenylacetate: no field and no limit
- 140 Allyl 3,5,5-trimethylhexanoate: no field and no limit
- 141 Allyl cyclohexyloxyacetate: no field and no limit
- 142 Isoamyl Allylglycolate: no field and no limit
- 143 Allyl 2-methylbutoxyacetate: no field and no limit
- 144 Allyl nonanoate: no field and no limit
- 145 Allyl propionate: no field and no limit
- 146 Allyl trimethylhexanoate: no field and no limit
- 151 Cuminum Cyminum Fruit Oil: limit not a plain percent: 0.4 percent of cumin oil
- 152 cis-Rose ketone-1: a part without a limit beside an all-products limit
- 153 trans-Rose ketone-2: a part without a limit beside an all-products limit
- 155 Rose ketone-4: a part without a limit beside an all-products limit
- 156 Rose ketone-3: a part without a limit beside an all-products limit
- 157 cis-Rose ketone-2: a part without a limit beside an all-products limit
- 158 trans-Rose ketone-1: a part without a limit beside an all-products limit
- 160 trans-Rose ketone-3: a part without a limit beside an all-products limit
- 161 trans-2-hexenal: a part without a limit beside an all-products limit
- 162 l-Limonene: no field and no limit
- 163 dl-Limonene (racemic): no field and no limit
- 164 Perillaldehyde: a part without a limit beside an all-products limit
- 168 Methyl octine carbonate: limit not a plain percent: 0.002 percent when used alone. When present in combination w
- 169 Amylvinylcarbinyl acetate: a part without a limit beside an all-products limit
- 170 Propylidenephthalide: a part without a limit beside an all-products limit
- 172 2-Hexylidene cyclopentanone: a part without a limit beside an all-products limit
- 173 Methyl heptadienone: a part without a limit beside an all-products limit
- 177 Acetyl hexamethyl tetralin: limit not a plain percent: Leave-on products: 0.1 percent except: 1) hydro alcoholic pr
- 181 Diethylene glycol (DEG): field not mapped: As traces in ingredients
- 202 Ethyl Lauroyl Arginate HCl: preservative footnote (Part 3 governs preservative use)
- 230 Allyl phenethyl ether: no field and no limit
- 266 Cetrimonium chloride: preservative footnote (Part 3 governs preservative use)
- 267 Behentrimonium chloride: preservative footnote (Part 3 governs preservative use)
- 297 Ethoxydiglycol: field not mapped: Rinse-off products other than hair dye products
- 298 Peanut oil: no field and no limit
- 299 Hydrolyzed wheat protein: no field and no limit

## Field or product type checked, % kept as text (limit counted as another moiety): 39

- 2 Thioglycollic acid esters: field checked; limit labels do not match field labels
- 8c N,N’-Bis(2-Hydroxyethyl)-2-Nitro-p-Phenylenediamine: field checked; limit not a plain percent: After mixing under oxidative conditions, the maximum concent
- 13 Hydroquinone: field checked; limit not a plain percent: 0.02 percent (after mixing for use)
- 21 Quinine: calculated as quinine base, quinine base
- 23 Alkali sulphides: calculated as sulphur, sulphur
- 26 Ammonium Monofluorophosphate: calculated as F.When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 27 Sodium Monofluorophosphate: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 28 Potassium Monofluorophosphate: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 29 Calcium Monofluorophosphate: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 30 Calcium fluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 31 Sodium fluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 32 Potassium fluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 33 Ammonium fluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent fluorine compounds permitted under this Annex, total concentration must not exceed 0.10 percent
- 34 Aluminium fluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 35 Stannous fluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 36 Cetylamine Hydrofluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 37 3-(N-Hexadecyl-N-2-hydroxyethyl ammonio) propylbis(2-hydroxyethyl) ammonium difluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 38 N,N’,N’-Tris(polyoxyethylene)-N-hexadecylpropylenediamine dihydrofluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 39 Octadecenylammonium fluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 40 Sodium fluorosilicate: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 41 Potassium Fluorosilicate: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 42 Ammonium Fluorosilicate: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 43 Magnesium Fluorosilicate: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 47 Nicomethanol Hydrofluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 50 Aluminium zirconium chloride hydroxide complexes AlxZr(OH)yClz and the aluminium zirconium chloride hydroxide glycine complexes: field checked; limit not a plain percent: 20 percent (as anhydrous aluminium zirconium chloride hydrox
- 55 Magnesium fluoride: calculated as F. When mixed with other fluorine compounds permitted under this Annex, total F concentration must not exceed 0.10 percent
- 57 Strontium acetate: calculated as strontium. When mixed with other permitted strontium compounds the total strontium content must not exceed 3.5 percent
- 63 Strontium peroxide: calculated as strontium
- 91 Dibenzoyl peroxide: field checked; limit not a plain percent: 0.7 percent (after mixing for use)
- 92 p-Hydroxyanisol: field checked; limit not a plain percent: 0.02 percent (after mixing for use)
- 197 1,3-bis-(2,4-Diaminophenoxy)propane: field checked; limit not a plain percent: 1.2 percent as free base (1.8 percent as tetrahydrochloride 
- 198 6-Methoxy-2-Methylamino-3-Aminopyridine HCl: field checked; limit not a plain percent: 0.68 percent as free base (1.0 percent as dihydrochloride)
- 211 HC Blue No 12: calculated as hydrochloride
- 212 3-Amino-2,4-dichlorophenol: calculated as hydrochloride
- 216 HC Red No 13: calculated as hydrochloride
- 233 Tetraaminopyrimidine sulfate: calculated as sulphate
- 249 HC Yellow No 9: calculated as hydrochloride
- 253 Disperse Black 9: field checked; limit not a plain percent: 0.3 percent (of the mixture in the ratio 1:1 of 2,2’-[4-(4-a
- 308 4-(3-aminopyrazolo[1,5-A]pyridin-2-yl)-1,1-dimethylpiperazin-1-ium chloride hydrochloride: field checked; limit not a plain percent: After mixing under oxi dative conditions the maximum concent

## Hair-dye entries that are also Part 1 colourants (WARN outside the hair-dye fields): 9

- India IS 4707 Part 2 Annex B/184 Acid Yellow 23 <-> India IS 4707 Part 1/44
- India IS 4707 Part 2 Annex B/186 Curry Red <-> India IS 4707 Part 1/32
- India IS 4707 Part 2 Annex B/188 Acid Red 52 <-> India IS 4707 Part 1/71
- India IS 4707 Part 2 Annex B/189 Acid Red 33 <-> India IS 4707 Part 1/37
- India IS 4707 Part 2 Annex B/190 Acid Blue 62 <-> India IS 4707 Part 1/94
- India IS 4707 Part 2 Annex B/242 Acid Yellow 1 <-> India IS 4707 Part 1/3
- India IS 4707 Part 2 Annex B/259 Acid Green 25 <-> India IS 4707 Part 1/92
- India IS 4707 Part 2 Annex B/260 Sodium, 4-[(9,10-dihydro-4-hydroxy-9,1 0-dioxo-1-anthryl)amino]toluene-3-sulphonate <-> India IS 4707 Part 1/90
- India IS 4707 Part 2 Annex B/311 Acid Orange 7 <-> India IS 4707 Part 1/21

## Same substance in several entries: fields joined, each entry's limits kept to its own fields: 2

- India IS 4707 Part 2 Annex B/8a p-Phenylenediamine (also India IS 4707 Part 2 Annex B/8b)
- India IS 4707 Part 2 Annex B/8b p-Phenylenediamine (also India IS 4707 Part 2 Annex B/8a)

## Entries without a usable quote

- none

## Rule contract (2026-12-18)

- Quotes: each card quotes its name cell and its column (4) cell (maximum concentration), so every structured limit's "N percent" is quoted.
- Subscripts the word-position reader put after the formula are read in place: Sl No 50 "AlxZr(OH)yClz" (target corrected from "... Al Zr(OH) Cl x y z ..."), Sl No 266 "C16-/C18-alkyltrimethylammonium chloride".
- Names recognised through other markets' cards (same CAS) are pinned for Sl No 162, 163, 207 and 281 (KNOWN_EXTRA), so that later edits to those cards do not change India's names; targets of 162 and 207 are pinned in TARGETS.
- Names not printed as such in the PDF text (two names of a cell glued across a footnote marker): dropped, and the cell's segments split at footnote markers taken instead when printed: 27 entries.

  - 5: dropped Tosylchloramide sodium chloramine-t
  - 7: dropped N-substituted derivatives of o-Phenylenediamine , with exception of those derivatives listed elsewhere in this Annex, and under reference 1283, 1285 and 1286 in Annex A | added N-substituted derivatives of o-Phenylenediamine
  - 9: dropped Methylphenylenediamines, their N-substituted derivatives and their salts with the exception of the substances under reference numbers 12a and 12b of this Annex and substances under reference numbers 361, 408, 1122, 1284, 1287, 1373 in Annex A
  - 12: dropped other compounds or mixtures that release hydrogen peroxide, including carbamide peroxide and zinc peroxide of the following substances in Annex II: — No 1404, 1405 and 1406
  - 54: dropped 1-Phenoxy-propan-2-ol Phenoxyisopropanol; 1-Phenoxypropan-2-ol Phenoxyisopropanol
  - 64: dropped Benzalkonium Chloride, bromide and saccharinate Benzalkonium bromide | added Benzalkonium Chloride, bromide and saccharinate; Benzalkonium bromide
  - 152: dropped cis-Rose ketone-1 (Z)-1-(2,6,6-Trimethyl-2-cyclohex-en-1-yl)-2-buten-1-one (cis-alpha-Damascone); cis-Rose ketone-1 (Z)-1-(2,6,6-Trimethyl-2-cyclohexen-1-yl)-2-buten-1-one (cisalpha-Damascone) | added (Z)-1-(2,6,6-Trimethyl-2-cyclohex-en-1-yl)-2-buten-1-one (cis-alpha-Damascone); (Z)-1-(2,6,6-Trimethyl-2-cyclohexen-1-yl)-2-buten-1-one (cisalpha-Damascone)
  - 184: dropped Trisodium 5-hydroxy-1-(4-sulphophenyl)-4-(4-sulpho-phenylazo) pyrazole -3-carboxylate and aluminium lake Acid Yellow 23; Trisodium 5-hydroxy-1-(4-sulphophenyl)-4-(4-sulphophenylazo) pyrazole -3-carboxylate and aluminium lake Acid Yellow 23
  - 185: dropped Benzenemethanaminium, N-ethyl-N-[4-[[4-[ethyl-[(3-sul-fophenyl)-methyl]-amino]-p-henyl] [2-sulfop-henyl)meth-ylene]-2,5-cyclohexadi-en-1-ylidene]-3-sulfo, inner salt, disodium salt and its ammonium and aluminium salts acid blue 9 (cas 3844-45-9) acid blue 9 ammonium salt (cas 2650-18-2) acid blue 9 aluminum lake (cas 68921-42-6) ci 42090; Benzenemethanaminium, N-ethyl-N-[4-[[4-[ethyl-[(3-sulfophenyl)-methyl]-amino]-p-henyl] [2-sulfophenyl)methylene]-2,5-cyclohexadien-1-ylidene]-3-sulfo, inner salt, disodium salt and its ammonium and aluminium salts acid blue 9 (cas 3844-45-9) acid blue 9 ammonium salt (cas 2650-18-2) acid blue 9 aluminum lake (cas 68921-42-6) ci 42090 | added Benzenemethanaminium, N-ethyl-N-[4-[[4-[ethyl-[(3-sul-fophenyl)-methyl]-amino]-p-henyl] [2-sulfop-henyl)meth-ylene]-2,5-cyclohexadi-en-1-ylidene]-3-sulfo, inner salt, disodium salt and its ammonium and aluminium salts; Benzenemethanaminium, N-ethyl-N-[4-[[4-[ethyl-[(3-sulfophenyl)-methyl]-amino]-p-henyl] [2-sulfophenyl)methylene]-2,5-cyclohexadien-1-ylidene]-3-sulfo, inner salt, disodium salt and its ammonium and aluminium salts
  - 186: dropped Disodium 6-hydroxy-5-[(2-methoxy-4-sulphonato-m-tolyl) azo]naphthalene-2-sulphonate Curry Red
  - 187: dropped Trisodium 1-(1-naphth-ylazo)-2-hydroxynaphthal-ene-4′,6,8-trisulphonate and aluminium lake Acid Red 18; Trisodium 1-(1-naphthylazo)-2-hydroxynaphthalene-4′,6,8-trisulphonate and aluminium lake Acid Red 18
  - 188: dropped Hydrogen 3,6-bis(diethyla-mino)-9-(2,4-disulphonato-phenyl) xanthylium, sodium salt Acid Red 52; Hydrogen 3,6-bis(diethylamino)-9-(2,4-disulphonatophenyl) xanthylium, sodium salt Acid Red 52
  - 189: dropped Disodium 5-amino-4-hydroxy-3-(phenylazo)nap-hthalene-2,7 disulpho-nate Acid Red 33; Disodium 5-amino-4-hydroxy-3-(phenylazo)naphthalene-2,7 disulphonate Acid Red 33
  - 190: dropped Sodium 1-amino-4-(cyclohexylamino)-9,10-di-hydro-9,10 dioxoanthra-cene-2-sulphonate acid blue 62; Sodium 1-amino-4-(cyclohexylamino)-9,10-dihydro-9,10 dioxoanthracene-2-sulphonate acid blue 62
  - 191: dropped 1-[(2’-Methoxyethyl) amino]-2-nitro-4-[di-(2’-hydroxyethyl)amino] benz ene HC Blue No 11
  - 192: dropped 1,5-Di-(ß hydroxyethylam-ino)-2-nitro-4-chlorobenze-ne 1,5-Di-(beta-hydrox-yethylamino)-2nitro-4-chl-orobenzene HC Yellow No 10; 1,5-Di-(ß hydroxyethylamino)-2-nitro-4-chlorobenzene 1,5-Di-(betahydroxyethylamino)-2nitro-4-chlorobenzene HC Yellow No 10; 1,5-Di-(ß hydroxyethylam-ino)-2-nitro-4-chlorobenze-ne 1,5-Di-(beta-hydrox-yethylamino)-2nitro-4-chl-orobenzene; 1,5-Di-(ß hydroxyethylamino)-2-nitro-4-chlorobenzene 1,5-Di-(betahydroxyethylamino)-2nitro-4-chlorobenzene | added 1,5-Di-(ß hydroxyethylam-ino)-2-nitro-4-chlorobenze-ne; 1,5-Di-(ß hydroxyethylamino)-2-nitro-4-chlorobenzene; 1,5-Di-(beta-hydrox-yethylamino)-2nitro-4-chl-orobenzene HC Yellow No 10; 1,5-Di-(betahydroxyethylamino)-2nitro-4-chlorobenzene HC Yellow No 10
  - 193: dropped 2-[3-(methylamino)-4-nitr-ophenoxy]ethanol 3-Methylamino-4-nitroph – enoxyethanol; 2-[3-(methylamino)-4-nitrophenoxy]ethanol 3-Methylamino-4-nitroph – enoxyethanol | added 2-[3-(methylamino)-4-nitr-ophenoxy]ethanol; 3-Methylamino-4-nitroph – enoxyethanol
  - 194: dropped 2,2’-[[4-[(2-hydroxyethyl)-amino]-3-nitrophenyl]im-ino]bisethanol HC Blue No 2; 2,2’-[[4-[(2-hydroxyethyl)-amino]-3-nitrophenyl]imino]bisethanol HC Blue No 2
  - 195: dropped 1-Propanol, 3-[[4-[bis(2-hydro-xyethyl)amino]-2-nitrophenyl]amino] HC Violet No 2; 1-Propanol, 3-[[4-[bis(2-hydroxyethyl)amino]-2-nitrophenyl]amino] HC Violet No 2
  - 197: dropped 4,4’-[1,3-Propanediylbis-(oxy)]-bisbenzene-1,3-diamine and its tetrahydrochloride salt 1,3-bis-(2,4-Diaminophen-oxy)-propane; 4,4’-[1,3-Propanediylbis-(oxy)]-bisbenzene-1,3-diamine and its tetrahydrochloride salt 1,3-bis-(2,4-Diaminophenoxy)-propane | added 1,3-bis-(2,4-Diaminophen-oxy)-propane; 1,3-bis-(2,4-Diaminophenoxy)-propane
  - 198: dropped 6-Methoxy-N2-methyl-2,3-pyri-dinediamine hydro-chloride and dihydrochlo-ride salt 6-Methoxy-2-methylamino-3-aminopy-ridine HCl; 6-Methoxy-N2-methyl-2,3-pyridinediamine hydrochloride and dihydrochloride salt 6-Methoxy-2-methylamino-3-aminopyridine HCl | added 6-Methoxy-2-methylamino-3-aminopy-ridine HCl
  - 199: dropped 2,3-Dihydro-1H-indole 5,6-diol and its hydrobromide salt Dihydroxyindoline
  - 200: dropped 1-Hydroxy-3-nitro-4-(3-hydroxypropylamino)benz-ene 4-Hydroxypropy-lamino-3-nitrophenol; 1-Hydroxy-3-nitro-4-(3-hydroxypropylamino)benzene 4-Hydroxypropylamino-3-nitrophenol | added 4-Hydroxypropy-lamino-3-nitrophenol
  - 256: dropped 1-Amino-2-nitro-4-(2’,3’-dihydroxypropyl)amino-5-chlorobenzene + 1,4-bis-(2’,3’-dihydroxypropyl)am-ino-2-nitro-5-chlorobenzene HC Red No 10 + HC Red No 11; 1-Amino-2-nitro-4-(2’,3’-dihydroxypropyl)amino-5-chlorobenzene + 1,4-bis-(2’,3’-dihydroxypropyl)amino-2-nitro-5-chlorobenzene HC Red No 10 + HC Red No 11
  - 274: dropped Mixture of (1), (2) and (3) in dispersing Agent (lignosul-phate): 1) 9,10-Anthracenedione-1,4-bis[(2-Hydroxyethyl) -amino] 2) 9,10-Anthracenedione-1-[(2-Hydroxyethyl)amino] -4-[(3-Hydroxypropyl) -amino] 3) 9,10-anthracenedione-1,4-bis[(3-hydroxypropyl) -amino] Disperse Blue 377 is a mixture of three dyes: 1) 1,4-bis[(2-hydroxyethyl)-amino] anthra-9,10-quinone 2) 1-[(2-hydroxyet hyl)ami-no]-4-[(3-hydroxypropyl) -amino]anthra-9,10-quinone 3)1,4-bis[(3-hydroxypro* pyl) amino]anthra-9,10-quinone; Mixture of (1), (2) and (3) in dispersing Agent (lignosulphate): 1) 9,10-Anthracenedione-1,4-bis[(2-Hydroxyethyl) -amino] 2) 9,10-Anthracenedione-1-[(2-Hydroxyethyl)amino] -4-[(3-Hydroxypropyl) -amino] 3) 9,10-anthracenedione-1,4-bis[(3-hydroxypropyl) -amino] Disperse Blue 377 is a mixture of three dyes: 1) 1,4-bis[(2-hydroxyethyl)-amino] anthra-9,10-quinone 2) 1-[(2-hydroxyet hyl)amino]-4-[(3-hydroxypropyl) -amino]anthra-9,10-quinone 3)1,4-bis[(3-hydroxypro* pyl) amino]anthra-9,10-quinone
  - 281: dropped 2-Amino-4,6-dinitrophenol and 2-amino-4,6-dinitrophe-nol, sodium salt Picramic acid and sodium picramate; 2-Amino-4,6-dinitrophenol and 2-amino-4,6-dinitrophenol, sodium salt Picramic acid and sodium picramate
  - 285: dropped Phenol, 2,2'-methylenebis[4-amino-], dihydrochloride 2,2'-methylenebis-4-aminophenol HCl
