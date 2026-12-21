/**
 * Market registry: every jurisdiction the checker knows about, how it inherits
 * rules from a regional base, and how it treats ingredients the rule set doesn't list.
 *
 * Only ACTIVE markets are accepted as input. A PLANNED market has no verified rule
 * data yet, so checking against it would return a false PASS.
 */

import type { CertificateType, ProductCategory } from "@/lib/schemas/compliance";

export const MARKET_IDS = [
  "US_FDA",
  "EU_1223",
  "ASEAN_ACD",
  "SG_HSA",
  "MY_NPRA",
  "TH_FDA",
  "ID_BPOM",
  "PH_FDA",
  "VN_DAV",
  "BN_MOH",
  "KH_MOH",
  "LA_FDD",
  "MM_FDA",
  "CN_NMPA",
  "JP_MHLW",
  "KR_MFDS",
  "TW_TFDA",
  "IN_CDSCO",
  "TR_TITCK",
  "SA_SFDA",
  "AE_MOIAT",
] as const;

export type MarketId = (typeof MARKET_IDS)[number];

export type Region =
  | "NORTH_AMERICA"
  | "EUROPE"
  | "SOUTHEAST_ASIA"
  | "EAST_ASIA"
  | "SOUTH_ASIA"
  | "MIDDLE_EAST";

/**
 * What happens to an ingredient that matches no rule card in the market:
 * - PASS: negative-list market (anything not banned/restricted is allowed)
 * - WARN: rule set known to be partial; flag for manual review
 * - FAIL: positive-list market (anything not listed needs separate approval)
 */
export type UnlistedIngredientPolicy = "PASS" | "WARN" | "FAIL";

/** US, EU and ASEAN (with its members) went live in the first commit, 44e2937. */
const ASEAN_LAUNCHED_AT = "2026-12-18T11:14:42-08:00";

export interface MarketDefinition {
  id: MarketId;
  name: string;
  region: Region;
  /** Regional base whose rule cards this market inherits (e.g. ASEAN for member states). */
  parent?: MarketId;
  status: "ACTIVE" | "PLANNED";
  /**
   * When the market was switched to ACTIVE (the switching commit's time). Decision items
   * raised before this must all be decided: a launch gate test checks it.
   */
  launchedAt?: string;
  unlistedIngredient: UnlistedIngredientPolicy;
  /** Citation used on findings for unlisted ingredients (WARN/FAIL policies). */
  unlistedCitation?: string;
  /** Requirements this checker does not evaluate, shown on every verdict. */
  notCovered: string[];
  /**
   * Positive lists for one kind of ingredient inside a negative-list market: an ingredient
   * whose name has this form but matches no rule card FAILs (or WARNs, see `outcome`).
   * Inherited by member markets.
   */
  positiveLists?: PositiveList[];
  /**
   * Certificates the law requires for every cosmetic sold here (e.g. halal in Indonesia).
   * Not inherited. With a certificate entered: PASS, shown in the result; without one: WARN.
   */
  requiredCertificates?: RequiredCertificate[];
}

export interface RequiredCertificate {
  type: CertificateType;
  /** Exact citation of the requirement. */
  citation: string;
  /** Plain-English statement of the requirement, shown when no certificate is entered. */
  requirement: string;
}

export interface PositiveList {
  /** Which ingredient names belong to the list's kind (e.g. colour index numbers). */
  namePattern: RegExp;
  /** What the list covers, used in the finding message. */
  description: string;
  citation: string;
  /** Product categories the list does not apply to (e.g. Japan: hair dyes may use any tar color). */
  exemptCategories?: ProductCategory[];
  /**
   * FAIL (default) when the law says in plain words that unlisted ones are banned. WARN when the
   * list is called "allowed" but no readable text bans the rest (Saudi Arabia, decided 2026-12-20).
   */
  outcome?: "FAIL" | "WARN";
  /** For WARN: what the user should do, appended to the finding message. */
  warnAdvice?: string;
}

const ASEAN_NOT_COVERED = [
  "Product notification to the national regulator before sale",
  "Product Information File (PIF) held by the local responsible person",
  "Labeling content and language requirements",
  "Sodium and potassium hydroxide: the limits by use and pH in ASEAN Annex III/15a (cuticle solvent, hair straightener, depilatory, pH adjuster) are not checked; potassium hydroxide is matched only to the callosity-remover entry 15d",
  "Marketing claims: the 20 example claims in the ASEAN Cosmetic Claim Guideline §3 and claims to treat, cure or prevent a named disease are matched; other claims need manual review",
  "Petroleum, coal-tar and natural-gas derived ingredients: benzene (0.1%) and benzo[a]pyrene (0.005%) contaminant limits, ASEAN Annex II 1539–1542 (check supplier certificates)",
];

function aseanMember(
  id: MarketId,
  name: string,
  extraNotCovered: string[] = []
): MarketDefinition {
  return {
    id,
    name,
    region: "SOUTHEAST_ASIA",
    parent: "ASEAN_ACD",
    status: "ACTIVE",
    launchedAt: ASEAN_LAUNCHED_AT,
    unlistedIngredient: "PASS",
    notCovered: [...ASEAN_NOT_COVERED, ...extraNotCovered],
  };
}

export const MARKETS: Record<MarketId, MarketDefinition> = {
  US_FDA: {
    id: "US_FDA",
    name: "United States (FDA / MoCRA)",
    region: "NORTH_AMERICA",
    status: "ACTIVE",
    launchedAt: ASEAN_LAUNCHED_AT,
    unlistedIngredient: "PASS",
    notCovered: [
      "MoCRA facility registration and product listing",
      "Safety substantiation records and adverse event reporting",
      "Labeling requirements (21 CFR 701)",
      "Sunscreen products are OTC drugs (monograph M020): active ingredient limits not checked",
      "Color additive purity specifications and FDA batch certification",
      "Marketing claims: only a few drug-claim examples are matched (e.g. \"cures eczema\"); other treatment or prevention claims need manual review",
    ],
  },
  EU_1223: {
    id: "EU_1223",
    name: "European Union (Regulation 1223/2009)",
    region: "EUROPE",
    status: "ACTIVE",
    launchedAt: ASEAN_LAUNCHED_AT,
    unlistedIngredient: "PASS",
    notCovered: [
      "CPNP notification and EU Responsible Person",
      "Cosmetic Product Safety Report and Product Information File",
      "Labeling requirements (Article 19)",
      "Sodium and potassium hydroxide: the limits by use and pH in Annex III/15a (cuticle solvent, hair straightener, depilatory, pH adjuster) are not checked; potassium hydroxide is matched only to the callosity-remover entry 15d",
      "Marketing claims: only claims to treat, cure or prevent a named disease are matched; other claims (Article 20 and the common criteria of Regulation 655/2013) need manual review",
      "Petroleum, coal, tar and natural-gas derived ingredients: benzene and benzo[a]pyrene contaminant limits, Annex II 1539–1542 (check supplier certificates)",
      "Nanomaterial characteristics required for (nano) UV filters and colorants (Annex IV/VI conditions are shown, not checked)",
    ],
    positiveLists: [
      {
        // Article 14(1)(c): colorants not listed in Annex IV are prohibited, except in hair colouring products.
        namePattern: /^ci ?\d{5}$/i,
        description: "Annex IV, the list of colorants allowed in cosmetic products",
        citation: "EU 1223/2009 Annex IV (not listed)",
        exemptCategories: ["HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"],
      },
    ],
  },
  ASEAN_ACD: {
    id: "ASEAN_ACD",
    name: "ASEAN Cosmetic Directive (regional base)",
    region: "SOUTHEAST_ASIA",
    status: "ACTIVE",
    launchedAt: ASEAN_LAUNCHED_AT,
    unlistedIngredient: "PASS",
    notCovered: ASEAN_NOT_COVERED,
    positiveLists: [
      {
        // Plain colour index numbers only; "CI 77266 (nano)" and lake suffixes are left to manual review.
        namePattern: /^ci ?\d{5}$/i,
        description: "Annex IV, the list of colouring agents allowed in cosmetic products",
        citation: "ASEAN Cosmetic Directive Annex IV (not listed)",
      },
    ],
  },
  SG_HSA: aseanMember("SG_HSA", "Singapore (HSA)"),
  MY_NPRA: aseanMember("MY_NPRA", "Malaysia (NPRA)"),
  TH_FDA: aseanMember("TH_FDA", "Thailand (Thai FDA)", [
    "Thai impurity tolerances in finished products (prohibited-substances list: arsenic 5 ppm, cadmium 3 ppm, mercury 1 ppm, lead 20 ppm, 1,4-dioxane 10 ppm, acrylamide 0.1/0.5 ppm, D4 0.1%): check supplier certificates",
    "Thai rules on alcohol hand-sanitising cosmetics (MoPH notification B.E. 2563)",
    "Plastic microbeads are only detected when listed by name, not from polymer INCI names",
  ]),
  ID_BPOM: {
    ...aseanMember("ID_BPOM", "Indonesia (BPOM)", [
      "Halal: the certificate entered is not verified with BPJPH; the halal label and the phase-in dates for cosmetics (Government Regulation 42/2024 as amended by 40/2026) are not checked. Products made from haram materials are exempt from certification but must say they are not halal (Law 33/2014 Art. 26)",
    ]),
    // Law 33/2014 Art. 1(1): "Produk" includes cosmetics ("kosmetik"); Art. 4: "Produk yang masuk,
    // beredar, dan diperdagangkan di wilayah Indonesia wajib bersertifikat halal." Source saved in
    // data/sources/indonesia/halal/. Behaviour (certificate entered → PASS, none → WARN) set by the user 2026-12-21.
    requiredCertificates: [
      {
        type: "HALAL",
        citation: "Indonesia Law 33/2014 on Halal Product Assurance Art. 4",
        requirement:
          "Products, including cosmetics, that enter, circulate and are traded in Indonesia must be halal certified",
      },
    ],
  },
  PH_FDA: aseanMember("PH_FDA", "Philippines (FDA)"),
  VN_DAV: aseanMember("VN_DAV", "Vietnam (DAV)"),
  BN_MOH: aseanMember("BN_MOH", "Brunei (MOH)"),
  KH_MOH: aseanMember("KH_MOH", "Cambodia (MOH)"),
  LA_FDD: aseanMember("LA_FDD", "Laos (FDD)"),
  MM_FDA: aseanMember("MM_FDA", "Myanmar (FDA)"),
  CN_NMPA: {
    id: "CN_NMPA",
    name: "China (NMPA / CSAR)",
    region: "EAST_ASIA",
    status: "ACTIVE",
    launchedAt: "2026-12-18T12:52:06-08:00",
    unlistedIngredient: "FAIL",
    unlistedCitation:
      "Inventory of Existing Cosmetic Ingredients in China (IECIC): not listed",
    notCovered: [
      "Product registration (special cosmetics) or filing (general cosmetics)",
      "Efficacy claim substantiation summary",
      "Domestic responsible person and Chinese-language labeling",
      "Finished-product limits checked by testing, not by the ingredient list: microbes, and harmful substances such as mercury (1 mg/kg), lead, arsenic, dioxane, and unavoidable impurities (benzene 2 mg/kg, D4 below 0.1%)",
      "Banned materials with no label name to match: bovine/ovine tissues (STSC Table 1 #883) and vaccines, toxins and serums (#1247); check sourcing by hand",
      "Function-dependent limits: an ingredient listed both as a preservative (Table 4) and for other uses (Table 3), or as UV filter (Table 5) and colorant (Table 6), is checked against its highest cap only; confirm the limit for its actual function",
      "Claim combinations by user group and body site: infant and child products may claim only the efficacies listed in Classification Catalogue Table 3; whitening and depilatory claims not for lips, sunscreen not for hair (Table 2)",
      "Products that are not cosmetics by type rather than claim: false eyelashes, artificial nails (Table 1/12 note), shaving tools (Table 1/26 note)",
      "Claim wording rules that need human judgment: Labeling Measures Art.19(3)-(8), (11), (12), e.g. invented concepts, unverifiable data, ingredient functions implying unclaimed efficacy",
    ],
  },
  JP_MHLW: {
    id: "JP_MHLW",
    name: "Japan (MHLW Standards for Cosmetics)",
    region: "EAST_ASIA",
    status: "ACTIVE",
    launchedAt: "2026-12-19T02:06:41Z",
    unlistedIngredient: "PASS",
    notCovered: [
      "Marketing authorization holder license and product notification",
      "Japanese-language labeling",
      "Function-based positive lists: preservatives must be in Standards Appendix 3 and UV filters in Appendix 4; an unlisted ingredient used for either purpose is not detected, because the label does not state function",
      "Quasi-drugs (医薬部外品: e.g. whitening, anti-acne, hair dyes, medicated products) are approved separately: quasi-drug claims WARN, but whether the product holds that approval is not checked",
      "Claims: only known quasi-drug efficacies and the wording the Advertising Standards bar are matched; other wording outside the 56 cosmetic efficacies, before/after images, testimonials, speed-of-effect and comparative claims need manual review",
      "Drug ingredients (Standards §2), ingredients failing the Standards for Biological Materials, and Class I/II Specified Chemical Substances: no full list loaded",
      "Units not checked automatically: estradiol/estrone/ethinylestradiol limits in international units; borax only as beeswax emulsifier at no more than half the beeswax; zirconium and IPBC in aerosols",
      "Glycerin purity (diethylene glycol below 0.1 g per 100 g glycerin) and tar color specifications: check supplier certificates",
      "Japanese label names (表示名称) are matched only where they equal the Standards' names or curated INCI names",
    ],
    positiveLists: [
      {
        // Japanese tar color names: "Red 202", "Red No.104 (1)", "赤色202号", "赤202", optionally a lake.
        namePattern:
          /^((red|yellow|orange|green|blue|brown|purple|violet|black)( no\.?)? ?\d{1,3}( ?\(\d\)|-\d)?|(赤|黄|橙|だいだい|緑|青|褐|紫|黒)(色)?\d{1,3}(号)?(の?\(\d\))?)( ?(aluminum|barium|zirconium) lake|(アルミニウム|バリウム|ジルコニウム)レーキ)?$/i,
        description: "the Ministerial Ordinance on tar colors (MHW Ordinance No.30 of 1966, Art.3)",
        citation: "Japan Tar Color Ordinance: not listed",
        // Ordinance Art.3 proviso: cosmetics for washing or coloring hair may use any tar color.
        exemptCategories: ["HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"],
      },
    ],
  },
  KR_MFDS: {
    id: "KR_MFDS",
    name: "South Korea (MFDS Cosmetics Act)",
    region: "EAST_ASIA",
    status: "ACTIVE",
    launchedAt: "2026-12-20T21:00:26Z",
    unlistedIngredient: "PASS",
    positiveLists: [
      {
        // Korean colorant names ("적색 202 호", "황색 202 호의 (2)", optionally a lake) and CI numbers.
        namePattern:
          /^((녹|등|자|적|청|황|흑|갈)\s*색\s*\d{1,3}\s*호(\s*의?\s*\(\d\))?(\s*\S+\s*레이크)?|c\.?\s?i\.?\s?\d{5}(:\d)?)$/i,
        description: "Annex 1 of the MFDS Colorant Notice (MFDS Notice 2023-61), the list of colorants allowed in cosmetics",
        citation: "Korea MFDS Colorant Notice: not listed",
      },
    ],
    notCovered: [
      "Responsible seller registration",
      "Functional cosmetics review or report: functional claims (Enforcement Rule Art.2) WARN, but whether the product was reviewed or reported is not checked",
      "Claims needing substantiation (MFDS advertising guideline Annex 2) are not checked for evidence; comparative and superlative claims, natural/organic and ISO 16128 claims, and AI-generated expert endorsements need manual review",
      "Korean-language labeling",
      "Colorants named by English tar-color numbers ('Red 202') or US names ('D&C Red 7') are not matched to the Korean list; use the Korean name or the CI number",
      "Colorant purity specifications (Colorant Notice Annex 2) and the soap-only and children's-product limits on colorants (kept as text)",
      "Titanium dioxide and zinc oxide: the Annex 2 caps apply to UV-filter use only, so they WARN instead of applying the cap",
      "Annex 2 conditions kept as text (WARN): aerosol and spray bans, children under 3, amine/nitrosamine and pH conditions, salt limits stated as the parent acid, and 38 entries with multi-part limits",
      "Annex 1 quality bans (asbestos in talc, peroxide value of terpenes, secondary-amine and petroleum impurity limits) WARN: the checker cannot test raw-material quality",
      "Ingredients named only in Korean or by INCI names not linked by CAS number or the curated list may not match",
    ],
  },
  TW_TFDA: {
    id: "TW_TFDA",
    name: "Taiwan (TFDA Cosmetic Hygiene and Safety Act)",
    region: "EAST_ASIA",
    status: "ACTIVE",
    launchedAt: "2026-12-18T16:34:26-08:00",
    unlistedIngredient: "PASS",
    notCovered: [
      "Product registration and Product Information File",
      "Traditional Chinese labeling",
      "Colorants not on the colorant list (allowed as the EU, US or Japan permit them, except the 19 of note 2; not checked); lakes named in words (e.g. 'Red 7 Lake') are not matched; colorant conditions other than use category, hair-dye bar and % (ppm caps, lip-only caps, nano grade) are text",
      "Claims: overall impression of images, sound and product names read together (Criteria Art.2); untrue or unsupported claims beyond the listed wording (Art.3(1)-(3)); whether test data exist for Annex 2 *1 and Annex 3 claims; the '配合正確刷牙習慣' note on toothpaste claims",
      "UV filters not on the sunscreen list (allowed only as the EU, US or Japan permit them; not checked); sunscreen-list conditions other than the headline % (lower caps for other uses, no sprays for #26); SPF claims need supporting data in the PIF",
      "Preservatives not in the preservative list, which Taiwan allows at the strictest EU, US or Japan limit",
      "Preservative caps apply to preservative use; dual-use entries (footnotes 1 and 3) are shown as text, and the formaldehyde-releaser 1,000 ppm total is not checked",
      "Restricted list: conditions other than a % (pH, age limits, professional use only, no sprays), label warnings, and hair-dye limits that apply after mixing; shown as text",
      "Restricted list: limits counted as another moiety (以 X 計, e.g. fluoride as F) and limits split by face/body or by professional use are not checked by %; shown as text (WARN)",
      "Unapproved drug ingredients, including controlled drugs, which the prohibited list bars without naming them",
      "Bovine and ovine material from BSE-affected countries (prohibited list #646): a sourcing rule, not checked by name",
      "Residue limits for unavoidable traces (heavy metals, phthalates, dioxane, methanol and others): need test data",
      "Exceptions in conditional entries (e.g. sodium borate for beeswax, hydrogen peroxide as an oxidizer, exosomes approved case by case): flagged, not decided",
    ],
  },
  IN_CDSCO: {
    id: "IN_CDSCO",
    name: "India (CDSCO Cosmetics Rules 2020)",
    region: "SOUTH_ASIA",
    status: "ACTIVE",
    launchedAt: "2026-12-20T21:54:17Z",
    unlistedIngredient: "PASS",
    notCovered: [
      "Import registration or manufacturing license",
      "BIS standard conformity and labeling",
      "Marketing claims: only claims to treat, cure or prevent a named disease are matched; other claims need manual review",
      "Preservatives not on IS 4707 Part 3 and UV filters not on IS 4707 Part 4 Table 1: the label does not say which ingredient is used for that purpose, and the standard does not say in words that others are banned",
      "Purity of raw materials (colourant purity criteria, impurity caps): check the supplier's specification",
      "Animal testing bans (rules 18(4), 39(7)), heavy-metal limits in colours (rule 39(3)), soap colours (Tenth Schedule Part II), country-of-origin standards for products outside the Ninth Schedule (rule 39(1))",
      "Mercury and fluoride limits are counted as the metal or fluoride: a compound's % is not checked against them",
    ],
  },
  // Owned by the Turkey agent (2026-12-18): only this block.
  TR_TITCK: {
    id: "TR_TITCK",
    name: "Turkey (TİTCK Cosmetic Products Regulation)",
    region: "EUROPE",
    status: "ACTIVE",
    launchedAt: "2026-12-20T21:06:36Z",
    unlistedIngredient: "PASS",
    notCovered: [
      "Product notification (ÜTS) and responsible person",
      "Product safety report and product information file",
      "Labeling requirements (Article 22), including fragrance allergen labeling",
      "Sodium and potassium hydroxide: the limits by use and pH in Annex III/15a (cuticle solvent, hair straightener, depilatory, pH adjuster) are not checked; potassium hydroxide is matched only to the callosity-remover entry 15d",
      "Marketing claims: only claims to treat, cure or prevent a named disease are matched; other claims need manual review",
      "EU changes since July 2023 that Turkey has not adopted (its annexes were last amended on 5 March 2024): newer EU bans and limits (e.g. 4-methylbenzylidene camphor, retinol, alpha-arbutin, triclosan) are not applied unless Turkey's own text has them",
      "Petroleum, coal-tar and natural-gas derived ingredients: benzene and benzo[a]pyrene contaminant limits, Annex II 1539–1542 (check supplier certificates)",
      "Preservatives and UV filters not in Annexes V and VI (Article 17(1)(ç), (d)): the label does not say which ingredient is used for that purpose",
      "Nanomaterial notification and the specifications required for (nano) colorants and UV filters (conditions are shown, not checked)",
      "Ingredients named only in Turkish: English names come from the EU annexes by CAS number; an entry with no CAS match matches only its Turkish name",
    ],
    positiveLists: [
      {
        // Article 17(1)(c)(1): colorants not listed in Annex IV are prohibited, except in hair colouring products (Article 17(2)).
        namePattern: /^ci ?\d{5}$/i,
        description: "Annex IV, the list of colorants allowed in cosmetic products",
        citation: "Turkey Cosmetics Regulation Annex IV (not listed)",
        exemptCategories: ["HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"],
      },
    ],
  },
  SA_SFDA: {
    id: "SA_SFDA",
    name: "Saudi Arabia (SFDA)",
    region: "MIDDLE_EAST",
    status: "ACTIVE",
    launchedAt: "2026-12-20T21:13:12Z",
    unlistedIngredient: "PASS",
    notCovered: [
      "Product notification and listing with SFDA before sale, and the local representative",
      "Labeling requirements, including Arabic labeling",
      "Sodium and potassium hydroxide: the limits by use and pH in restricted list entry 15a (cuticle solvent, hair straightener, depilatory, pH adjuster) are not checked; potassium hydroxide is matched only to the callosity-remover entry 15d",
      "Marketing claims: only claims to treat, cure or prevent a named disease are matched; other claims need manual review",
      "Halal requirements: ingredients derived from animals that are Haram (SFDA prohibited list 1752) can't be told from ingredient names (check supplier certificates)",
      "SFDA.CO/GSO 1943 (safety requirements of cosmetics) and SFDA circulars beyond the published ingredient lists",
      "Preservatives and UV filters that are not on SFDA's allowed lists: the label does not say which ingredient is used for that purpose (unlisted colorants WARN)",
      "Petroleum, coal, tar and natural-gas derived ingredients: benzene, 1,3-butadiene and benzo[a]pyrene contaminant limits, prohibited list 1539-1542 (check supplier certificates)",
      "Limits SFDA prints as a bare number with no unit (e.g. \"0.06\"): shown, not checked",
    ],
    positiveLists: [
      {
        // The list is titled "allowed", but no Saudi text we can read bans unlisted colorants
        // (GSO 1943 may; it is a paid standard). Decided 2026-12-20: WARN, not FAIL.
        namePattern: /^ci ?\d{5}$/i,
        description: "SFDA's list of allowed colorants",
        citation: "Saudi Arabia SFDA Allowed Colorants List (not listed)",
        outcome: "WARN",
        warnAdvice: "check with SFDA whether it may be used.",
      },
    ],
  },
  AE_MOIAT: {
    id: "AE_MOIAT",
    name: "United Arab Emirates (MoIAT)",
    region: "MIDDLE_EAST",
    status: "PLANNED",
    unlistedIngredient: "PASS",
    notCovered: [
      // Blocked 2026-12-18 (data/rules/uae/review.md): the ingredient annexes are only in UAE.S GSO 1943:2024,
      // a paid standard (not bought, by decision), and moiat.gov.ae did not load from any route we tried.
      "Ingredient lists: not loaded. They are set by UAE.S GSO 1943:2024, which is not freely available",
    ],
  },
};

/** Return the market's definition. */
export function getMarket(id: MarketId): MarketDefinition {
  return MARKETS[id];
}

/** Return the market followed by its ancestors, e.g. ID_BPOM → [ID_BPOM, ASEAN_ACD]. */
export function marketLineage(id: MarketId): MarketId[] {
  const lineage: MarketId[] = [];
  let current: MarketId | undefined = id;
  while (current && !lineage.includes(current)) {
    lineage.push(current);
    current = MARKETS[current].parent;
  }
  return lineage;
}

/** Markets that have verified rule data and can be checked against. */
export function activeMarkets(): MarketDefinition[] {
  return MARKET_IDS.map((id) => MARKETS[id]).filter(
    (m) => m.status === "ACTIVE"
  );
}
