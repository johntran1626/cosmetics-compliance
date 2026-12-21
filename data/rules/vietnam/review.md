# Vietnam (VN_DAV): national overlay review

Reviewed 2026-12-18. Result: **no national overlay cards**. VN_DAV inherits every ASEAN Cosmetic
Directive card (data/rules/asean/*) unchanged.

## Sources (official, Government of Vietnam legal-documents portal, vanban.chinhphu.vn)
- `data/sources/vietnam/tt-06-2011-tt-byt.doc`: Circular 06/2011/TT-BYT of the Minister of Health
  on cosmetics management, signed 25 January 2011, in force 1 April 2011 (Art. 53).
  Page: https://vanban.chinhphu.vn/default.aspx?pageid=27160&docid=99376
  File: https://datafiles.chinhphu.vn/cpp/files/vbpq/2011/03/104896_tt6byt.doc
  `tt-06-2011-tt-byt.txt` is its text, made by `scripts/vietnam_tcvn3.py`: the Word file is typed in
  the legacy TCVN3 (ABC) font encoding, which the script maps to Unicode (lines already in Unicode
  are kept).
- `data/sources/vietnam/tt-34-2025-tt-byt.pdf` (+ `.txt`, pdftotext -layout): Circular
  34/2025/TT-BYT amending Circular 06/2011, in force 18 August 2025 (Art. 3). It is the latest
  amendment.
  Page: https://vanban.chinhphu.vn/?pageid=27160&docid=214428
  File: https://datafiles.chinhphu.vn/cpp/files/vbpq/2025/7/34-byt.pdf
- Other amendments: Circular 29/2020/TT-BYT (amends Art. 4(4) and form 01-MP; it also repealed
  Circular 32/2019/TT-BYT). Its official text was not reachable here (phapluat.gov.vn blocked the
  request; the DAV consolidated text 09/VBHN-BYT of 23 July 2025 is on dav.gov.vn, which did not
  answer), so that scope comes from document listings. None of the listings show Art. 13 or 14 as
  amended.
- Not in force: the draft Government Decree on cosmetics management (versions of February to May
  2026) has not been issued, so Circular 06/2011 as amended is still the governing text.

## Why there is no overlay
- Art. 13: "Thành phần công thức mỹ phẩm phải đáp ứng theo các Phụ lục (Annexes) - bản mới nhất của
  Hiệp định mỹ phẩm ASEAN" (cosmetic formulas must meet the latest version of the ASEAN annexes).
- Art. 14 bans and restricts ingredients only by reference to ASEAN Annexes II, III, IV, VI and VII,
  then: "Quy định về việc sử dụng các chất nằm trong các Phụ lục (Annexes) nêu trên có thể thay đổi
  theo quyết định của Hội đồng mỹ phẩm ASEAN. Các quy định này sẽ tự động được cập nhật và có giá trị
  tại Việt Nam." (ASEAN Cosmetic Committee changes apply in Vietnam automatically.)
- Art. 50(1): "Mọi quyết định về quản lý mỹ phẩm được thông qua bởi Hội đồng mỹ phẩm ASEAN được áp
  dụng tại Việt Nam." (Every ASEAN Cosmetic Committee decision applies in Vietnam.)
- Circular 34/2025 rewrites Art. 48(1) and keeps the duty that products on the market meet "tất cả
  các yêu cầu của Hiệp định mỹ phẩm ASEAN và các Phụ lục kèm theo".
- The ASEAN annex file (data/sources/asean/annexes-2026-06.txt, version 2026-1 of 22 June 2026)
  prints no Vietnam exception. `scripts/ingest_vietnam_overlay.py` stops if one ever appears.
- DAV implements each ACC meeting by an official letter (Công văn), e.g. 647/QLD-MP (25 February
  2026, ACC 42) and 2502/QLD-MP (1 July 2026, ACC 43). They restate the ASEAN entries and dates
  (Annex II/1725-1728, III/345, III/346, IV CI 45430, deletion of VI chlorophene and
  2-chloroacetamide); all are already in the ASEAN 2026-1 annexes and the ASEAN cards. These letters
  could not be saved: dav.gov.vn did not answer from here (curl and Firecrawl both failed to
  connect), so they are named for reference only and no card rests on them.

## Differences from ASEAN
None in force on 2026-12-18.
- Expired: the 40th ACC (November 2024) agreed that "Vietnam specifically will allow a grace period
  of 12 months for its 3 notified products containing Barium Peroxide - Effective 19 November 2025"
  (ACD Annex II/46). Source: Philippine FDA Circular 2026-0001, page 7
  (data/sources/philippines/fda-circular-2026-0001.pdf, the official record of the 40th-42nd ACC
  decisions saved by the Philippines agent). That date has passed, so II/46 applies in Vietnam as in
  the rest of ASEAN.

## Golden cases
src/lib/evals/vietnam.cases.ts (13 cases) and src/lib/evals/vietnam.test.ts. Every case expects the
plain ASEAN entry, including barium peroxide (Vietnam's expired grace period), miconazole (the entry
Vietnam raised at the 42nd ACC) and cases where another member differs (Malaysia phenacetin, Lao PDR
formaldehyde, Indonesia HC Red No 7, isobutylparaben, wheat protein, genistein). The test also checks
that each case gives the same verdict for VN_DAV as for ASEAN_ACD, that no card is written for
Vietnam alone, and that common ingredients (and barium sulfate, which II/46 exempts) raise nothing.

## Not covered (ASEAN-wide, not Vietnamese)
Art. 13 also requires the ASEAN heavy-metal and microbial limits (form 06-MP). These are product
test limits, not ingredient rules; the ASEAN market's notCovered list does not mention them yet.
