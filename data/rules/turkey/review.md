# Turkey (TR_TITCK): Cosmetic Products Regulation Annexes II-VI, review notes

Status: PLANNED (approved as a new market 2026-12-18). Built 2026-12-18 by
`scripts/ingest_turkey_annexes.py` (+ `scripts/turkey_docx_tables.py`); generated details are in
`parse-report.md` next to this file.

## Source (official, saved in `data/sources/turkey/`)

| File | What it is | From |
|---|---|---|
| `kozmetik-urunler-yonetmeligi-7.5.40405.pdf` | Kozmetik Ürünler Yönetmeliği, consolidated articles | mevzuat.gov.tr `MevzuatMetin/yonetmelik/7.5.40405.pdf` |
| `kozmetik-urunler-yonetmeligi-ekleri-7.5.40405-Ek.docx` | Its annexes (Ek I-IX), consolidated (file dated 5 March 2024) | mevzuat.gov.tr `MevzuatMetin/yonetmelik/7.5.40405-Ek.docx` |
| `rg-2024-03-05-32480.htm`, `rg-2024-03-05-32480-ek.pdf` | The amending regulation and its annex as published (windows-1254 original) | resmigazete.gov.tr `eskiler/2024/03/20240305-4.htm`, `-4-1.pdf` |

- Regulation: RG 8/5/2023 No. 32184 (Mükerrer), in force 8/11/2023 (Article 39: six months after
  publication). It repealed the 2005 Kozmetik Yönetmeliği. Article 37: prepared in line with EU 1223/2009.
- Only amendment: RG 5/3/2024 No. 32480, in force on publication (its Article 6). It changed Annex II
  row 1024, added II 1695-1724, repealed III 125, 126, 158, 160-163, 165, 167, 168, changed 17 Annex III
  rows and added III 327-371 (fragrance allergens). mevzuat.gov.tr lists no later amendment, and TİTCK's
  own allergen-labelling guideline of June 2026 cites this one as the latest. A further amendment was
  put out as a draft on 9/10/2024 (TİTCK announcement); no published version appears on mevzuat.gov.tr or in TİTCK's announcements.
- Card dates: `effectiveDate` 2024-03-05 (the consolidated text), `lastVerified` 2026-12-18,
  `sourceUrl` the mevzuat.gov.tr page (MevzuatNo 40405), which TİTCK's cosmetics legislation page links.

## Cards

II 1,686 · III 360 · IV 154 · V 54 · VI 34 (total 2,288). Not carded: II 1539-1542 (petroleum/coal-tar
contaminant categories, as for the EU: in notCovered) and the 10 Annex III rows repealed in 2024.

How each entry is read (method in the script's docstring):
- Read as the EU entry with the same number (the EU's approved reading reused), when the EU row was not
  changed after Turkey's 2024 update and CAS numbers and printed percentages agree: II all, III 353,
  IV 152, V 51, VI 32.
- Read from the Turkish text only, everything else (listed in parse-report.md):
  - Kept as text, WARN: III/1a, 1b (boric acid, borates), 24 (zinc salts), 70 (citral), 75 (benzyl
    salicylate), 287 (behentrimonium: Turkey prints 3% and 3%, the EU now also 5%), 311 (TPO);
    V/7 (o-phenylphenol), V/25 (triclosan).
  - Cap only (one plain % in the Turkish maximum column): V/23 (triclocarban), VI/18 (4-MBC), VI/28 (DHHB).
  - IV/142 (CI 77820, silver) and IV/59 (CI 42045, see decision item) read from the Turkish field wording.
- Annex II exceptions (WARN "banned with exception"): 529. The EU wording is used only for an unchanged
  entry; Turkish wording (hariç, dışında, kullanıldığında, içerirse, ise ...) is also read. Both readings
  agree on every entry. II/1597 (silver zinc zeolite) is a plain ban in Turkey: the EU added its
  exception (Annex V/61) later.
- Text: an English frame with the Turkish conditions as printed, under "Field of application",
  "Maximum concentration", "Other limitations", "Label warnings", then the citation.

## Differences from the EU annexes (EU consolidated 18 May 2026)

Turkey has not adopted EU Regulations 2024/858, 2024/996, 2025/877, 2026/78 and 2026/909:
- Not banned in Turkey (EU Annex II 1725-1767, 43 entries): nano styrene/acrylates copolymer, copper,
  silver, gold and platinum (1725-1729), 4-methylbenzylidene camphor (1730), TPO (1731), TBBPA,
  transfluthrin, clothianidin, dibutyltin compounds, bisphenol AF, 4-methylimidazole, triphenyl
  phosphate and the other 2025-2026 CMR substances.
- Borates: the EU bans them in Annex II 1394-1397; Turkey still restricts them in Annex III 1a and 1b.
- Still allowed in Turkey with limits: 4-MBC (VI/18, 4%), TPO (III/311, 5%, artificial nails,
  professional use).
- No Turkish rule (EU Annex III 372-386): hydroxyapatite (nano), genistein, daidzein, kojic acid,
  retinol/vitamin A, alpha-arbutin, arbutin, silver, hexyl salicylate, aluminium-containing ingredients,
  acetylated vetiver, HC Blue 18, hydroxypropyl-p-phenylenediamine, HC Yellow 16, HC Red 18. EU V/61
  (ammonium silver zinc aluminium silicate) is not in Turkey's Annex V.
- Older Turkish wording where the EU changed the entry later: III/24, 70, 75, V/7, 23, 25, VI/28,
  IV/142 (read from the Turkish text, above). III/287 differs (limits).
- II/1137 (isobutyl nitrite): Turkey prints CAS 542-56-3, the EU 542-56-2; no English name is bridged.
- IV/59 (CI 42045): the Turkish field wording lacks "Mukoz membrana" (decision item).

## Names

- Turkish names as printed, cell by cell (footnote numbers dropped; line-break soft hyphens removed).
  Annex III/V/VI also print INCI names (column c), used first.
- English names by CAS bridge to the saved EU text (`data/sources/eu`, listed as a source in
  `src/lib/evals/contract/markets/turkey.ts`): the EU entry with the same number and overlapping CAS
  numbers (or neither has one), else the one EU entry with exactly the same CAS set (this links
  III/1a to EU II/1395, III/311 to EU II/1731, VI/18 to EU II/1730). Names the contract can't find in
  the saved sources are dropped (34). Name forms: the EU contract's "(INN)"/"(ISO)" and "; " forms
  (for names bridged from EU Annex II cards) and the bare colour index number in Annex IV.
- Turkish names only (no CAS bridge): II/1137, III/1b. No curated aliases were needed.

## Rule contract

QUOTES and NAMES_IN_SOURCE pass for all five files with no gaps. LIMIT_IN_QUOTE is a recorded gap for
III-VI: Turkish prints the percent sign before the number ("% 0,5"), which `statesLimit()` does not
read. Every limit is quoted from its own cell; all 103 pass once a leading "%" is accepted (checked
with a copy of the rule). Core change requested; then remove the gaps.

## Decision items (`data/decisions/items/turkey.json`)

- `tr-q-colorant-positive-list`: unlisted CI numbers FAIL (Article 17(1)(c)); already set in the registry.
- `tr-q-preservative-uv-positive-lists`: unlisted preservatives/UV filters not checked (Article 17(1)(ç), (d)).
- `tr-q-eu-changes-not-adopted`: follow Turkey's text for 4-MBC, borates, TPO.
- `tr-q-iv-59-mucous-wording`: read IV/59 as "not on mucous membranes".
