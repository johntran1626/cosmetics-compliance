# EU 1223/2009 Annexes II-VI parse report (consolidated 2026-05-18, 02009R1223-20260518)

Cards: II 1733, III 375, IV 154, V 55, VI 34 (total 2351).

- IV ALLOWED (no column limits it): 45
- IV with a structured cap: 4
- V with a structured cap: 37
- VI with a structured cap: 34

## Rule contract (src/lib/evals/contract/markets/eu.ts)

- Quotes: each card quotes its first printed name line; Annex III/IV/V/VI cards also quote the
  lines of their maximum-concentration cell that state a number (the cell each limit is read from).
- Annex II target: an entry whose name is printed over several rows (one substance per row, each
  with its own CAS) or several lines (synonyms, a condition) has its first printed name as target.
  Every name stays an alias; the lines joined with "; " are not a printed name and are not kept as
  target or alias. The full wording stays in the card's text and condition.
- Name forms (eu.ts): Annex II aliases without the "(INN)" / "(ISO)" marker; Annex IV "CI nnnnn"
  printed as the bare number in the colour index column.
- Curated (curated-aliases.json, CosIng-verified by scripts/verify_eu_curated.py): IV/147
  "Capsanthin/capsorubin".
- Open, not changed (would change a card count): the source prints entry 345 as "345." (with a
  dot), so "Pyrethrum album L. and its galenical preparations" is read as part of II/344 and has
  no card of its own; it is an alias of II/344 (citation II/344, should be II/345).

## II deleted (25)

- 80
- 116
- 354
- 392
- 415
- 451
- 615
- 616
- 672
- 673
- 698
- 701
- 703
- 704
- 710
- 743
- 1033
- 1063
- 1110
- 1129
- 1130
- 1170
- 1171
- 1182
- 1192

## II category entries (notCovered) (4)

- 1539
- 1540
- 1541
- 1542

## II name over several rows or lines (target = first name) (57)

- 358: Furocoumarines (e. g. trioxysalen (INN), 8-methoxypsoralen, 5-methoxypsoralen) except for normal content in natural essences used.
- 360: Safrole except for normal content in the natural essences used and provided the concentration does not exceed:
- 380: Colouring agent CI 42555 (Basic Violet 3)
- 687: 2,4-Dinitrotoluene
- 1144: Diaminotoluene, technical product -mixture of [4-methyl-m-phenylenediamine] (4) and [2-methyl-m-phenylenediamine]
- 1151: 1,2-Benzenedicarboxylic acid, dipentylester, branched and linear
- 1158: 2,4,5-Trimethylaniline
- 1168: Nonylphenol
- 1188: Malachite green hydrochloride
- 1195: 5-Nitro-o-toluidine
- 1243: N,N′-dihexadecyl-N,N′-bis(2-hydroxyethyl)propanediamide
- 1374: Isopropyl 4-hydroxybenzoate (INCI: Isopropylparaben)
- 1375: Isobutyl 4-hydroxybenzoate (INCI: Isobutylparaben)
- 1383: Tagetes erecta flower extract
- 1395: Boric acid
- 1396: Borates, tetraborates, octaborates and boric acid salts and esters, including:
- 1397: Perboric acid (H3BO2(O2)), monosodium salt trihydrate
- 1420: Nickel dinitrate
- 1425: Nickel dipotassium bis(sulfate)
- 1428: Nickel diformate
- 1429: Nickel di(acetate)
- 1435: Nickel difluoride
- 1438: Nickel hydrogen phosphate
- 1442: Nickel(II) silicate
- 1445: Nickel oxalate
- 1449: Cobalt nickel gray periclase; C.I. Pigment Black 25; C.I. 77332
- 1457: Nickel diarsenide
- 1459: Nickel dichlorate
- 1460: Nickel(II) trifluoroacetate
- 1461: Nickel(II) sulfite
- 1462: Nickel boride (NiB)
- 1463: Dialuminium nickel tetraoxide
- 1493: Perfluorooctane sulfonic acid; heptadecafluorooctane-1-sulfonic acid
- 1506: Hydroxylammonium chloride; hydroxylamine hydrochloride
- 1509: Hydroxylammonium hydrogensulfate; hydroxylamine sulfate(1:1)
- 1512: Piperazine hydrochloride
- 1533: 4,4′-Methylenediphenyl diisocyanate; diphenylmethane-4,4′-diisocyanate
- 1546: Hexabromocyclododecane
- 1548: Abamectin (combination of avermectin B1a and avermectin B1b) (ISO)
- 1580: cymoxanil (ISO); 2-cyano-N-[(ethylamino)carbonyl]-2-(methoxyimino)acetamide
- 1604: Nonadecafluorodecanoic acid
- 1605: N,N′-Methylenedimorpholine; N,N′-methylenebismorpholine; [formaldehyde released from N,N′-Methylenebismorpholine]; [MBM]
- 1606: Reaction products of paraformaldehyde with 2-hydroxypropylamine (3:2); [formaldehyde released from 3,3′-methylenebis[5–methyloxazolidine]; [formaldehyde released from oxazolidin]; [MBO]
- 1607: Reaction products of paraformaldehyde with 2-hydroxypropylamine (1:1)); [formaldehyde released from α,α,α-trimethyl-1,3,5-triazine-1,3,5(2H,4H,6H)-triethanol]; [HPT]
- 1612: Phosmet (ISO); S-[(1,3-dioxo-1,3-dihydro-2H- isoindol-2-yl)methyl]-O,O-dimethyl phosphorodithioate
- 1615: Quizalofop-p-tefuryl (ISO)
- 1618: Tetramethrin (ISO)
- 1620: Spirodiclofen (ISO)
- 1626: Phenol, dodecyl-, branched
- 1636: Perfluorononan-1-oic acid
- 1655: Metaflumizone (ISO)
- 1660: Dioctyltin dilaurate
- 1725: Styrene/Acrylates copolymer (nano) [INCI]
- 1727: Silver (nano) [1 nm < particle diameter ≤ 100 nm]
- 1728: Gold (nano) [INCI] (11), Colloidal Gold (nano) [INCI]
- 1729: Platinum (nano) [INCI] (11), Colloidal Platinum (nano) [INCI]
- 1730: 3-(4'-methylbenzylidene)-camphor (12)

## II aliases dropped (6)

- 234: 3,4-Dihydro-2-methoxy-2-methyl-4-phenyl-2H,5H-pyrano [3,2-c]- benzopyran-5-one ("[1]" here is part of the chemical name ("[3,2-c][1]benzopyran"), not a CAS link)
- 234: 3,4-Dihydro-2-methoxy-2-methyl-4-phenyl-2H,5H-pyrano [3,2-c]- benzopyran-5-one (cyclocoumarol) ("[1]" here is part of the chemical name ("[3,2-c][1]benzopyran"), not a CAS link)
- 358: Furocoumarines (e. g. trioxysalen, 8-methoxypsoralen, 5-methoxypsoralen) (removing "(INN)" inside the list of examples gives a name not printed)
- 1623: Amisulbrom3-(3-bromo-6-fluoro-2-methylindol-1-ylsulfonyl)-N,N-dimethyl-1H-1,2,4-triazole-1-sulfonamide (the source prints "Amisulbrom (ISO)3-(..." with no space; without the marker two names run together)
- 1636: and ammonium salts ("and its sodium [2]" / "and ammonium [3] salts" are fragments of one name printed over three rows)
- 1636: and its sodium ("and its sodium [2]" / "and ammonium [3] salts" are fragments of one name printed over three rows)

## III deleted (7)

- 10
- 19
- 20
- 55
- 68
- 104
- 120

## IV deleted (0)


## IV field kept as text (1)

- 142 (CI 77820): (a) Lip products (b) Eye shadow

## IV limit kept as text (3)

- 67 (CI 42520): 5ppm
- 77 (CI 45396): 1 %, when used in lip products
- 142 (CI 77820): For (a) and (b): 0,2 %

## V deleted (3)

- 6
- 10
- 36

## VI deleted (2)

- 1
- 5

## V no name (0)


## VI no name (0)


## V purpose-dependent (no cap) (9)

- 3
- 9
- 23
- 32
- 34
- 43
- 44
- 54
- 58

## VI purpose-dependent (no cap) (0)


## V also a colorant (cap in sunscreens only) (0)


## VI also a colorant (cap in sunscreens only) (4)

- 27
- 27a
- 30
- 30a

## V limit kept as text (9)

- 7 (o-Phenylphenol): (a) 0,2 % (as phenol (b) 0,15 % (as phenol)
- 12 (4-Hydroxybenzoic acid): 0,4 % (as acid) for single ester 0,8 % (as acid) for mixtures of esters
- 12a (Butylparaben): 0,14 % (as acid) for the sum of the individual concentrations 0,8 % (as acid) fo
- 16 (Thimerosal): 0,007 % (of Hg) If mixed with other mercurial compounds authorised by this Regul
- 17 (Phenyl Mercuric Acetate): 0,007 % (of Hg) If mixed with other mercurial compounds authorised by this Regul
- 39 (Methylchloroisothiazolinone (and) Methylisothiazolinone): 0,0015 % (of a mixture in the ratio 3:1 of 5-chloro-2-methylisothiazol 3(2H)-one
- 56 (Iodopropynyl butylcarbamate): (a) 0,02 % (b) 0,01 %, (c) 0,0075 %
- 59 (Citric acid (and) Silver citrate): 0,2 %, corresponding to 0,0024 % of silver
- 61 (Ammonium Silver Zinc Aluminium Silicate): (a) and (b) 1 %

## VI limit kept as text (0)


## New, in force from a future date (3)

- II/1767: 2027-01-01
- III/381: 2027-01-01
- III/382: 2027-01-01

## Rewritten, new wording from a future date (previous wording until then) (4)

- III/24: 2027-01-01
- III/70: 2027-01-01
- III/75: 2027-01-01
- VI/28: 2027-01-01

## II conditional (WARN) (530)


## III structured (29)


## III with fields (145)

