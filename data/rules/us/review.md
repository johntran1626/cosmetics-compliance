# US rule cards: what was read and how it was mapped

Source: eCFR Title 21, version 2026-12-17 (XML from the eCFR API, saved in data/sources/us/).

- Part 700 Subpart B and 21 CFR 250.250(e): 10 cards, hand-written with verbatim quotes.
- Color additives listed for cosmetics: Part 73 Subpart C (exempt from certification) and Part 74 Subpart C (certified): 68 cards.
- Lakes (21 CFR 82.51, 82.1051, 82.2051) are named '<color> <radical> Lake' and match the color's card.

## Names (rule contract, 2026-12-18)

- Inline aliases are printed in the saved sources. Exceptions are documented as `nameForms` in
  src/lib/evals/contract/markets/us.ts: dibromsalan's chemical name (700.15(a) prints '4′5-' without the comma),
  'Mechanically separated beef' (700.27 prints 'mechanically separated (MS) (Beef)'), and the '<color> lakes other
  than aluminum' card targets (checked as the listed color name).
- CFC chemical names and numbers (Trichlorofluoromethane / CFC-11, Dichlorodifluoromethane / CFC-12,
  Dichlorotetrafluoroethane / CFC-114): bridge 700.23 -> 21 CFR 2.125(a) (ODS = class I substance in 40 CFR part 82,
  appendix A to subpart A) -> 40 CFR part 82 subpart A, appendices A and F. Both saved in data/sources/us/ (eCFR 2026-12-17).
- INCI / EU annex names the CFR does not print are in curated-aliases.json, each checked against EU CosIng
  (`python3 -I scripts/ingest_us_cfr.py --verify-curated`; the CFR gives no CAS, so exact name + substance marker).
- Dropped (no CFR text, no CosIng record under that exact name): Phenylmercuric nitrate, Phenylmercuric borate,
  Phenylmercuric benzoate, Mercuric chloride, Mercurous chloride, Ammoniated mercury, Calomel, Zirconium oxide,
  Chlorofluorocarbon 11 / 12 / 114, Carmine (cochineal), Black iron oxide, Yellow iron oxide, Ultramarine violet /
  pink / green. 'Phenylmercuric acetate' became the CosIng INCI spelling 'Phenyl Mercuric Acetate'.
- Short label names of certified colors ('Red 7', 'Blue 1', in namePatterns): FDA, Color Additives and Cosmetics:
  Fact Sheet (content current as of 06/28/2022, saved in data/sources/us/): "Certified colors also may be identified in
  cosmetic ingredient declarations by color and number alone, without a prefix (such as "Yellow 5")." Lake names with
  the radical ('Red 40 Calcium Lake') follow 82.51(b) / 82.1051(b) / 82.2051(b) (D&C for lakes of FD&C colors: 82.1051(b)(1)).
  A lake name without its radical ('Red 7 Lake') has no official basis found; it is kept because the golden case
  us-red-7-lake-label depends on it (open for review).
- Limits: each limit is quoted from the restriction paragraph that states it (e.g. 73.2110(c)(1) '2.0 percent (w/v)').
- Field mapping: 'externally applied' excludes lips and mucous membranes (21 CFR 70.3(v)); no eye-area wording excludes eye products (21 CFR 70.5(a)).

| Citation | Color | Mapping |
|---|---|---|
| 21 CFR 73.2030 | Annatto | cosmetics generally, including the eye area |
| 21 CFR 73.2085 | Caramel | cosmetics generally, including the eye area |
| 21 CFR 73.2087 | Carmine | cosmetics generally, including the eye area |
| 21 CFR 73.2095 | β-Carotene | cosmetics generally, including the eye area |
| 21 CFR 73.2110 | Bismuth citrate | hand-mapped: Only in products for colouring hair on the scalp, at most 2.0% (w/v). Other limitations: not for eyelashes, eyebrows or body hair. |
| 21 CFR 73.2120 | Disodium EDTA-copper | hand-mapped: Only for colouring shampoos. |
| 21 CFR 73.2125 | Potassium sodium copper chlorophyllin (chlorophyllin-copper complex) | hand-mapped: Only for colouring dentifrices, at most 0.1%. Other limitations: only in combination with the substances listed in 21 CFR 73.2125(b)(2). |
| 21 CFR 73.2150 | Dihydroxyacetone | externally applied cosmetics (not the eye area) |
| 21 CFR 73.2162 | Bismuth oxychloride | cosmetics generally, including the eye area |
| 21 CFR 73.2180 | Guaiazulene | externally applied cosmetics (not the eye area) |
| 21 CFR 73.2190 | Henna | hand-mapped: For colouring hair only; not for eyelashes, eyebrows or the area of the eye. |
| 21 CFR 73.2250 | Iron oxides | cosmetics generally, including the eye area |
| 21 CFR 73.2298 | Ferric ammonium ferrocyanide | externally applied cosmetics, including the eye area |
| 21 CFR 73.2299 | Ferric ferrocyanide | externally applied cosmetics, including the eye area |
| 21 CFR 73.2326 | Chromium hydroxide green | externally applied cosmetics, including the eye area |
| 21 CFR 73.2327 | Chromium oxide greens | externally applied cosmetics, including the eye area |
| 21 CFR 73.2329 | Guanine | cosmetics generally, including the eye area |
| 21 CFR 73.2400 | Pyrophyllite | externally applied cosmetics (not the eye area) |
| 21 CFR 73.2496 | Mica | cosmetics generally, including the eye area |
| 21 CFR 73.2500 | Silver | hand-mapped: Only for colouring fingernail polish, at most 1% of the final product. |
| 21 CFR 73.2550 | Silver nitrate | hand-mapped: Only in professional-use eyebrow and eyelash tints, at most 4% by weight. Other limitations: viscosity 120-180 Pa·s, not for persons under 16, and the label conditions in 21 CFR 73.2550(c)-(d). |
| 21 CFR 73.2575 | Titanium dioxide | cosmetics generally, including the eye area |
| 21 CFR 73.2645 | Aluminum powder | externally applied cosmetics, including the eye area |
| 21 CFR 73.2646 | Bronze powder | cosmetics generally, including the eye area |
| 21 CFR 73.2647 | Copper powder | cosmetics generally, including the eye area |
| 21 CFR 73.2725 | Ultramarines | externally applied cosmetics, including the eye area |
| 21 CFR 73.2775 | Manganese violet | cosmetics generally, including the eye area |
| 21 CFR 73.2991 | Zinc oxide | cosmetics generally, including the eye area |
| 21 CFR 73.2995 | Luminescent zinc sulfide | hand-mapped: Only in externally applied facial makeup (at most 10%) and nail polish. Other limitations: facial makeup with it is for occasional use only (e.g. Halloween), not daily use. |
| 21 CFR 74.2052 | D&C Black No. 2 | hand-mapped: Only in eyeliner, brush-on-brow, eye shadow, mascara, lipstick, blushers and rouge, makeup and foundation, and nail enamel. |
| 21 CFR 74.2053 | D&C Black No. 3 | hand-mapped: Only in eyeliner, eye shadow, mascara and face powder; must also comply with 21 CFR 700.27 (prohibited cattle materials). |
| 21 CFR 74.2101 | FD&C Blue No. 1 lakes (not aluminum) | not the eye area |
| 21 CFR 74.2101 | FD&C Blue No. 1 | cosmetics generally, including the eye area |
| 21 CFR 74.2104 | D&C Blue No. 4 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2151 | D&C Brown No. 1 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2203 | FD&C Green No. 3 | cosmetics generally (not the eye area) |
| 21 CFR 74.2205 | D&C Green No. 5 | cosmetics generally, including the eye area |
| 21 CFR 74.2206 | D&C Green No. 6 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2208 | D&C Green No. 8 | hand-mapped: Only in externally applied cosmetics (not lips or mucous membranes, not the eye area), at most 0.01% by weight. |
| 21 CFR 74.2254 | D&C Orange No. 4 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2255 | D&C Orange No. 5 | hand-mapped: Allowed in mouthwashes and dentifrices, in lip products at most 5.0%, and in externally applied cosmetics; not in the eye area. |
| 21 CFR 74.2260 | D&C Orange No. 10 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2261 | D&C Orange No. 11 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2304 | FD&C Red No. 4 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2306 | D&C Red No. 6 | cosmetics generally (not the eye area) |
| 21 CFR 74.2307 | D&C Red No. 7 | cosmetics generally (not the eye area) |
| 21 CFR 74.2317 | D&C Red No. 17 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2321 | D&C Red No. 21 | cosmetics generally (not the eye area) |
| 21 CFR 74.2322 | D&C Red No. 22 | cosmetics generally (not the eye area) |
| 21 CFR 74.2327 | D&C Red No. 27 | cosmetics generally (not the eye area) |
| 21 CFR 74.2328 | D&C Red No. 28 | cosmetics generally (not the eye area) |
| 21 CFR 74.2330 | D&C Red No. 30 | cosmetics generally (not the eye area) |
| 21 CFR 74.2331 | D&C Red No. 31 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2333 | D&C Red No. 33 | hand-mapped: Allowed in lip products at most 3% total color, and in mouthwashes, dentifrices and externally applied cosmetics; not in the eye area. |
| 21 CFR 74.2334 | D&C Red No. 34 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2336 | D&C Red No. 36 | hand-mapped: Allowed in lip products at most 3% total color, and in externally applied cosmetics; not in the eye area or oral products. |
| 21 CFR 74.2340 | FD&C Red No. 40 lakes (not aluminum) | not the eye area |
| 21 CFR 74.2340 | FD&C Red No. 40 | cosmetics generally, including the eye area |
| 21 CFR 74.2602 | D&C Violet No. 2 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2602a | Ext. D&C Violet No. 2 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2705 | FD&C Yellow No. 5 lakes (not aluminum) | not the eye area |
| 21 CFR 74.2705 | FD&C Yellow No. 5 | cosmetics generally, including the eye area |
| 21 CFR 74.2706 | FD&C Yellow No. 6 | cosmetics generally (not the eye area) |
| 21 CFR 74.2707 | D&C Yellow No. 7 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2707a | Ext. D&C Yellow No. 7 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2708 | D&C Yellow No. 8 | externally applied cosmetics (not the eye area) |
| 21 CFR 74.2710 | D&C Yellow No. 10 | cosmetics generally (not the eye area) |
| 21 CFR 74.2711 | D&C Yellow No. 11 | externally applied cosmetics (not the eye area) |
