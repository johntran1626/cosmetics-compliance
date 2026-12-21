# Philippines (PH_FDA): national overlay review

Reviewed 2026-12-18. Result: **no national overlay cards**. PH_FDA inherits every ASEAN Cosmetic
Directive card (data/rules/asean/*) unchanged.

## Sources (official, Philippine FDA, fda.gov.ph)
- `data/sources/philippines/fda-circular-2026-0001.pdf`: FDA Circular No. 2026-0001, "Consolidated
  Amendments to the ASEAN Cosmetic Directive (ACD) as Adopted during the 40th to 42nd ACC Meeting and
  Their Related Meetings", signed 22 April 2026, in force 15 days after publication.
  https://www.fda.gov.ph/wp-content/uploads/2026/05/FDA-Circular-No.2026-0001.pdf
  The PDF is a scan with no text layer; no text file was extracted. The passages below were read
  from the page images.
- `data/sources/philippines/acc43-announcement-annex-a.pdf` (+ `.txt`, pdftotext -layout): Annex A of
  the FDA announcement of 23 November 2026 on the 43rd ACC amendments. The announcement says it is a
  "prior notification" that an FDA Circular will follow.
  https://www.fda.gov.ph/wp-content/uploads/2026/11/Annex-A-Amendments-to-the-ASEAN-Cosmetic-Directive-ACD-Ingredient-Annexes.pdf

## Why there is no overlay
- Circular 2026-0001, section I: the FDA "adopted and implemented the ... ASEAN Cosmetic Directive
  (ACD) ... through Administrative Orders No. 2005-0015 and 2005-0025".
- Section IV.A: "Only grace periods specific to the Philippines will be applied locally, otherwise,
  all cosmetic products to be placed or are in the Philippine market must be compliant with the
  standards set in the ACD, including the updates included in this Circular."
- The only Philippine-specific point in the circular is zinc pyrithione (ACD Annex III/101 and
  Annex VI/8): "The Philippines agreed to adopt and align with the grace period of the ASEAN, with
  effectivity date on 14 May 2026." That date has passed and the limits are the ASEAN ones.
- Other national notes in the circular are for other members (Thailand, Vietnam, Cambodia, Malaysia,
  Brunei, Indonesia, Lao PDR). The Philippines asked for barium peroxide to be named in Annex II/46;
  that wording is already in the ASEAN annex card asean-ii-46.
- The ASEAN annex file (data/sources/asean/annexes-2026-06.txt) prints no "Philippines" exception.
- The 43rd ACC Annex A has no Philippine-only entry (its exceptions name Thailand and Indonesia). Its
  entries (Annex II/1725-1728, deletion of II/1717, III/343, III/345, III/346, deletion of VI/40 and
  VI/41) already match the ASEAN cards.
- FDA advisories on mercury, hydroquinone and other banned ingredients cite the ACD annexes as their
  basis; they name products, not new ingredient rules.

## Differences from ASEAN
None in force on 2026-12-18.

## Golden cases
src/lib/evals/philippines.cases.ts (14 cases) and src/lib/evals/philippines.test.ts. Every case
expects the plain ASEAN entry, including cases where another member differs (Malaysia phenacetin,
Lao PDR formaldehyde, Indonesia HC Red No 7, isobutylparaben, wheat protein, genistein). The test
also checks that each case gives the same verdict for PH_FDA as for ASEAN_ACD.

## Seen while testing (ASEAN data, not Philippine)
"Mercury" and "Mercuric chloride" PASS in every ASEAN market: asean-ii-221 ("Mercury and its
compounds") has no aliases, so plain names do not match it. Reported to the ASEAN owner.
