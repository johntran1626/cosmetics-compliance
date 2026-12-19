import type { MarketContract, NameForm } from "../types";

/**
 * Tar color label names (approved 2026-12-18, docs/DECISIONS.md, Japan: "US-style names (Red 6,
 * Yellow 5) are read with Japanese numbering"). The Ordinance prints each color once, as
 * 赤色202号 or 赤色104号の(1); labels write the same color as "Red 202" / "Red No. 202" /
 * "Red 104 (1)" (English hue + Japanese number) or as the short Japanese display name 赤202.
 * Lakes are listed by item number ("1から11までに掲げるもののアルミニウムレーキ"), so a lake's name
 * is the listed color's printed name plus the lake word printed in that item.
 * Each rule rewrites one hue to the printed form; the number is kept, so an unlisted number
 * ("Red 299" -> 赤色299号) is still not in the source.
 */
const HUES: [en: string, short: string, printed: string][] = [
  ["Red", "赤", "赤色"],
  ["Yellow", "黄", "黄色"],
  ["Orange", "橙", "だいだい色"],
  ["Green", "緑", "緑色"],
  ["Blue", "青", "青色"],
  ["Brown", "褐", "褐色"],
  ["Purple|Violet", "紫", "紫色"],
  ["Black", "黒", "黒色"],
];
const LAKE_EN = String.raw`(?: (?:Aluminum|Barium|Zirconium) Lake)?`;
const LAKE_JA = "(?:アルミニウムレーキ|バリウムレーキ|ジルコニウムレーキ)?";
const WHY_EN =
  "Tar colors: labels use the English hue with the Japanese number (approved 2026-12-18, DECISIONS.md Japan); the Ordinance prints the color as <hue>色<n>号, and a lake as that color plus the lake word of its item";
const WHY_JA =
  "Tar colors: the Japanese display name drops 色 and 号 (赤202 for 赤色202号) and joins the lake word; the Ordinance prints the color as <hue>色<n>号 and lists its lakes by item number";
const TAR_NAME_FORMS: NameForm[] = HUES.flatMap(([en, short, printed]) => [
  { from: new RegExp(String.raw`^(?:${en}) (?:No\. ?)?(\d+)${LAKE_EN}$`), to: `${printed}$1号`, why: WHY_EN },
  { from: new RegExp(String.raw`^(?:${en}) (?:No\. ?)?(\d+)(?: ?\((\d)\)|-(\d))${LAKE_EN}$`), to: `${printed}$1号の($2$3)`, why: WHY_EN },
  { from: new RegExp(`^(?:${short}|${printed})(\\d+)号?${LAKE_JA}$`), to: `${printed}$1号`, why: WHY_JA },
  { from: new RegExp(`^(?:${short}|${printed})(\\d+)号?の?\\((\\d)\\)${LAKE_JA}$`), to: `${printed}$1号の($2)`, why: WHY_JA },
]);

/** Japan Standards for Cosmetics, Tar Color Ordinance and claims rules. Owned by the japan agent: fix the gaps, then remove them from the lists below. */
export const contract: MarketContract = {
  market: "JP_MHLW",
  curatedAliasFiles: ["data/rules/japan/curated-aliases.json"],
  entries: [
    // LIMIT_IN_QUOTE stays open: Appendix 2-3, 3 and 4 print the unit only in the column header
    // "100g中の最大配合量(g)"; their amount cells are bare numbers (each card quotes its row and the header).
    { file: "data/rules/japan/standards.json", markets: ["JP_MHLW"], sources: ["data/sources/japan"], citationPrefixes: ["Japan Standards for Cosmetics"],
      gaps: [],
      limitUnitHeader: {
        quote: "100g中の最大配合量(g)",
        why: "Appendices 2-3, 3 and 4 print the unit (g per 100 g, i.e. %) only in this column heading; the cells are bare numbers",
      },
    },
    { file: "data/rules/japan/tar-colors.json", markets: ["JP_MHLW"], sources: ["data/sources/japan"], citationPrefixes: ["Japan Tar Color Ordinance"], gaps: [], nameForms: TAR_NAME_FORMS },
    { file: "data/rules/japan/claims.json", markets: ["JP_MHLW"], sources: ["data/sources/japan"], citationPrefixes: ["Japan MHLW"], gaps: [] },
  ],
};
