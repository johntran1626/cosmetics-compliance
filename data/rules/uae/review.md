# UAE (AE_MOIAT): source review, 2026-12-18

Status: BLOCKED. No rule cards built; AE_MOIAT stays PLANNED with an empty rules.json.

## Where the UAE ingredient rules live
- The UAE control scheme for cosmetics (Cabinet Resolution 18/2014; replacement draft Cabinet Decision
  of 2025 notified to the WTO as G/TBT/N/ARE/666 on 13 Aug 2025) sets no ingredient lists of its own.
  Article 3(a)(1) of the draft requires suppliers to meet the mandatory technical regulation
  UAE.S GSO 1943, which Annex 1 of the draft lists as "Cosmetic Products – Safety Requirements of
  Cosmetics and Personal Care Products". Saved: data/sources/uae/wto-G-TBT-N-ARE-666-draft-cabinet-decision-2025.pdf
  (from members.wto.org/crnattachments/2025/TBT/ARE/25_05278_00_x.pdf). Adoption not confirmed: no
  WTO addendum found.
- GSO 1943:2024 (Edition 4, 01/05/2024) holds the lists: Annex 2 prohibited, Annex 3 restricted,
  Annexes 4-6 colorants, preservatives and UV filters, Annex 8 modifications. It is a copyrighted GSO
  standard sold through GSO and national standards stores. GSO's free preview stops after clause 3.
  It shows that normative reference 2.23 is Regulation (EC) 1223/2009 with the EUR-Lex link "which
  shows all current amendment's and subsequent updates", plus a Saudi deviation. The annex wording
  isn't visible, so we can't tell from a free source whether the annexes copy the EU lists dynamically,
  freeze them at a date, or add GCC entries. A GSO 1943:2024/Cor x:2026 correction is in progress.
  The preview wasn't saved in the repo because the GSO copyright notice forbids reproduction.
- MoIAT sites (moiat.gov.ae, conformityhub.moiat.gov.ae, eservices.moiat.gov.ae) time out both
  from here and through Firecrawl, so the MoIAT "Regulation card" and "UAE Regulation for Cosmetics
  and Personal Care" PDF couldn't be fetched.
- Dubai Municipality: no binding ingredient list found. The Lilial page (19 Dec 2022) is a public
  notice, not a rule.

## To unblock (needs a decision)
1. Buy or obtain a licensed copy of UAE.S GSO 1943:2024 (costs money; needs approval), or
2. Fetch the MoIAT regulation card / regulation PDF from a network that can reach moiat.gov.ae and
   check whether it states the EU-annex adoption in plain words, or
3. Approve treating the dynamic EU reference (GSO 1943 clause 2.23) as adoption of the current EU
   annexes. This is a regulatory reading, not verbatim text, so it would ship as a verdict.
