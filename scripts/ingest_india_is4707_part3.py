#!/usr/bin/env python3
"""Build India (IN_CDSCO) preservative rule cards from BIS IS 4707 (Part 3) : 2025.

Source (git-ignored, copyrighted): data/sources/india/bis/is4707-part3-2025.pdf, "Classification of
Cosmetic Raw Materials and Adjuncts, Part 3 List of Preservatives Allowed in Cosmetics with
Restriction", BIS, August 2025. No amendment has been issued. Cosmetics Rules 2020 rule 39(2)-(3)
adopt IS 4707 "as amended from time to time".

The table (Annex A, Sl No i-liii, plus one unnumbered row for salicylic acid between iii and iv)
is short and its five columns wrap across each other in the PDF text, so the entries are written
out below by hand. The script checks every name and quote against the PDF text (watermark lines
removed) and that every Sl No is present, then builds the cards. Nothing from the PDF is saved.

Rules (see data/rules/india/is4707-part3-review.md; judgement calls are decision items in
data/decisions/items/india-is4707-part3.json):
  * Every entry is RESTRICTED ("allowed with restriction", the standard's own title).
  * (*) entries (note 1: other concentrations allowed for other purposes, e.g. anti-dandruff)
    are text only (WARN), never FAIL on the cap, as the Taiwan preservative list.
  * "(acid)" / "(as acid)" caps are checked on the free acid only; its salts and esters get a
    card with the scope but no % check (WARN). Caps "of Hg" and "as chlorhexidine" likewise.
  * Category words: "mucous membranes" = lip, eye and oral products; "oral products" = oral
    hygiene; "eye products" (thiomersal, phenylmercuric salts) = only eye products.
  * Conditions the checker cannot see (children under 3, sprays, nitrosamines, pH, purity,
    label wording) are written as "Other limitations:" / "Label warnings:" in the card text.

Run: python3 -I scripts/ingest_india_is4707_part3.py
"""
import json
import pathlib
import re
import subprocess
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
PDF = ROOT / "data/sources/india/bis/is4707-part3-2025.pdf"
OUT = ROOT / "data/rules/india"
CITE = "India IS 4707 Part 3"
TITLE = "IS 4707 Part 3, List of Preservatives Allowed in Cosmetics with Restriction"
URL = "https://standardsbis.bsbedge.com/BIS_SearchStandard.aspx?Standard_Number=IS+4707&id=0"
EFFECTIVE = "2025-08-01"  # printed "August 2025" (no day)
VERIFIED = "2026-12-18"
ROMAN = ("i ii iii iv v vi vii viii ix x xi xii xiii xiv xv xvi xvii xviii xix xx xxi xxii xxiii xxiv xxv "
         "xxvi xxvii xxviii xxix xxx xxxi xxxii xxxiii xxxiv xxxv xxxvi xxxvii xxxviii xxxix xl xli xlii "
         "xliii xliv xlv xlvi xlvii xlviii xlix l li lii liii").split()
MUCOSA = ["EYE_PRODUCT", "LIP_PRODUCT", "ORAL_HYGIENE"]
DUAL_NOTE = ("Marked (*): it may also be used at other concentrations for other purposes apparent from the "
             "product (for example anti-dandruff in shampoos), so the cap is not checked here.")
NOTE_1 = ("The substances marked with the symbol (*) may also be added to cosmetic products in concentration other "
          "than those laid down in this Annex for other specific purposes apparent from the presentation of the products")
ACID_NOTE = ("The cap is counted as the {basis}: this salt or ester's own % is not checked against it.")


def watermark_free_text() -> str:
    """pdftotext -raw without the per-page download watermark (two lines: the notice and the
    downloader's details)."""
    raw = subprocess.run(["pdftotext", "-raw", str(PDF), "-"], capture_output=True, text=True, check=True).stdout
    notice = re.compile(r"BSB\s+Edge|provided\s+by\s+BIS")
    details = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\b\d{1,3}(\.\d{1,3}){3}\b")
    out = [line for line in raw.split("\n") if not notice.search(line) and not details.search(line)]
    return "\n".join(out)


def flat(t: str) -> str:
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", t))


def E(sl, target, names, limit, *, quotes, mode="cap", limits=None, fields=None, excluded=None,
      product_types=None, ptype=None, cond=None, label=None, basis=None, suffix="", note=None, printed=None):
    """One card. names: other names printed in the entry (aliases). quotes: verbatim fragments.
    mode: cap (structured limits), dual ((*) entry: text only), scope (cap counted as another
    moiety: product scope only, no % check). printed: names that need a line-break hyphen
    removed (checked in their printed form)."""
    return dict(sl=sl, target=target, names=names, limit=limit, quotes=quotes, mode=mode, limits=limits or [],
                fields=fields or [], excluded=excluded or [], product_types=product_types or [], ptype=ptype,
                cond=cond, label=label, basis=basis, suffix=suffix, note=note, printed=printed or {})


RO, LO = "RINSE_OFF", "LEAVE_ON"
BENZOIC_SCOPE = "a) Rinse-off products except oral products; b) Oral products; and c) Leave on products"
SAL_COND = ("a) Salicylic acid: Not to be used in products for children under 3 years of age. Not to be used in oral "
            "products. Not to be used in applications that may lead to exposure of the end-user's lungs by "
            "inhalation. b) Salicylic acid salts: Not to be used in products for children under 3 years of age, "
            "except for shampoos")
SAL_LABEL = ("Salicylic acid: Not to be used for children under 3 years of age (solely for products which might be "
             "used for children under 3 years of age). Salicylic acid salts: Not to be used for children under 3 "
             "years of age (solely for such products which remain in prolonged contact with the skin)")
PARABEN_A_LIMIT = "a) 0.4 percent (as acid) for single ester, 0.8 percent (as acid) for mixtures of esters"
PARABEN_B_LIMIT = ("b) 0.14 percent (as acid) for sum of the individual concentration, 0.8 percent (as acid) for "
                   "mixtures of substances mentioned in entry 11a and b, where the sum of the individual "
                   "concentrations of butyl and propyl paraben and their salts does not exceed 0.14 percent")
PARABEN_B_COND = ("Not to be used in leave-on products designed for application on the nappy area of children under "
                  "three years of age")
PARABEN_B_LABEL = "For leave-on products designed for children under three years of age: \"Do not use on the nappy area.\""
HG_LIMIT = ("0.007 percent (of Hg). If mixed with other mercurial compounds authorised by this Standard, the "
            "maximum concentration of Hg remains fixed at 0.007 percent")
IPBC_COND = ("Not to be used in oral and lip products. a) Rinse-off products: not to be used in products for children "
             "under 3 years of age, except in bath products/shower gels and shampoo. b) Leave-on products: not to "
             "be used in body lotion and body cream (any products aimed to be applied on a large part of the body). "
             "b) and c) Not to be used in products for children under 3 years of age")
IPBC_LABEL = ("a) Not to be used for children under 3 years of age (products other than bath products/shower gels "
              "and shampoo which might be used for children under 3). b) and c) Not to be used in products for "
              "children under 3 years of age")
MIT_EXCLUSIVE = ("Methylisothiazolinone alone (entry l) and the mixture Methylchloroisothiazolinone (and) "
                 "Methylisothiazolinone (entry xxxiv) are mutually exclusive: they may not both be used in the same product")

ENTRIES = [
    E("i", "Benzoic acid", ["Benzoic acid and its sodium salts"], "a) 2.5 percent (acid); b) 1.7 percent (acid); c) 0.5 percent (acid)",
      quotes=["Benzoic acid and its sodium salts", "a) 2.5 percent (acid);", "b) 1.7 percent (acid); and",
              "a) Rinse-off products except oral products;"],
      limits=[{"maxPct": 2.5, "appliesTo": RO}, {"maxPct": 1.7, "whenCategory": "ORAL_HYGIENE"}, {"maxPct": 0.5, "appliesTo": LO}],
      ptype=BENZOIC_SCOPE),
    E("i", "Sodium Benzoate", [], "a) 2.5 percent (acid); b) 1.7 percent (acid); c) 0.5 percent (acid)",
      quotes=["Benzoic acid and its sodium salts", "Sodium Benzoate"], mode="scope", basis="acid", ptype=BENZOIC_SCOPE,
      suffix="-salts"),
    E("ii", "Potassium benzoate",
      ["Salts of benzoic acid other than listed under reference No.1 and esters of benzoic acid", "Ammonium benzoate",
       "Calcium benzoate", "Magnesium benzoate", "MEA-benzoate", "Methyl benzoate", "Ethyl benzoate", "Propyl benzoate",
       "Butyl benzoate", "Isobutyl benzoate", "Isopropyl benzoate", "Phenyl benzoate"],
      "0.5 percent (acid)",
      quotes=["Salts of benzoic acid other than listed under reference No.1 and esters of benzoic acid"],
      mode="scope", basis="acid"),
    E("iii", "Propionic acid", ["Propionic acid and its salts"], "2 percent (acid)",
      quotes=["Propionic acid and its salts", "2 percent (acid)"], limits=[{"maxPct": 2.0}]),
    E("iii", "Sodium propionate", ["Ammonium propionate", "Calcium propionate", "Magnesium propionate", "Potassium propionate"],
      "2 percent (acid)", quotes=["Propionic acid and its salts", "Sodium propionate"], mode="scope", basis="acid",
      suffix="-salts"),
    E("unnumbered", "Salicylic acid",
      ["Salicylic acid and its salts", "Calcium salicylate", "Magnesium salicylate", "MEA-salicylate", "Sodium salicylate",
       "Potassium salicylate", "TEA-salicylate"],
      "a) Salicylic acid: 0.5 percent (acid); b) Salicylic acid salts: 0.5 percent (acid)",
      quotes=["Salicylic acid and its salts (*)", "a) Salicylic acid: 0.5 percent (acid); and"],
      mode="dual", cond=SAL_COND, label=SAL_LABEL,
      note="This row has no Sl No in the standard; it is printed between iii and iv."),
    E("iv", "Sorbic acid", ["Hexa-2,4-dienoic acid and its salts"], "0.6 percent (acid)",
      quotes=["Hexa-2,4-dienoic acid and its salts", "0.6 percent (acid)"], limits=[{"maxPct": 0.6}]),
    E("iv", "Potassium sorbate", ["Calcium sorbate", "Sodium sorbate"], "0.6 percent (acid)",
      quotes=["Hexa-2,4-dienoic acid and its salts", "Potassium sorbate"], mode="scope", basis="acid", suffix="-salts"),
    E("v", "o-Phenylphenol", ["Biphenyl-2-ol"], "a) 0.2 percent (as phenol); b) 0.15 percent (as phenol)",
      quotes=["Biphenyl-2-ol,", "o-Phenylphenol", "a) 0.2 percent (as phenol); and", "b) 0.15 percent (as phenol)."],
      limits=[{"maxPct": 0.2, "appliesTo": RO}, {"maxPct": 0.15, "appliesTo": LO}],
      ptype="a) Rinse-off products; and b) Leave-on products", label="Avoid contact with eyes"),
    E("vi", "Zinc pyrithione", ["Pyrithione zinc"], "a) 1.0 percent; b) 0.5 percent",
      quotes=["Pyrithione zinc (*)", "Zinc pyrithione"], mode="dual",
      ptype="a) Hair products; and b) Other products", cond="Only in rinse-off products. Not to be used in oral products"),
    E("vii", "Sodium sulfite",
      ["Inorganic sulphites and hydrogen-sulphites", "Ammonium bisulfite", "Ammonium sulfite", "Potassium sulfite",
       "Potassium hydrogen sulfite", "Sodium bisulfite", "Sodium metabisulfite", "Potassium metabisulfite"],
      "0.2 percent (as free SO2)", quotes=["Inorganic sulphites and hydrogen-sulphites (*)", "0.2 percent (as free SO2)"],
      mode="dual"),
    E("viii", "Chlorobutanol", [], "0.5 percent", quotes=["Chlorobutanol", "Not to be used in aerosol dispensers (sprays)."],
      limits=[{"maxPct": 0.5}], cond="Not to be used in aerosol dispensers (sprays)", label="Contains Chlorobutanol"),
    E("ix", "4-Hydroxybenzoic acid", ["4-Hydroxybenzoic acid and its Methyl- and Ethyl- esters, and their salts"], PARABEN_A_LIMIT,
      quotes=["a) 4-Hydroxybenzoic acid and its Methyl- and Ethyl- esters, and their salts",
              "a) 0.4 percent (as acid) for single ester, 0.8 percent (as acid) for mixtures of esters"],
      limits=[{"maxPct": 0.4}], suffix="-a"),
    E("ix", "Methylparaben",
      ["Ethylparaben", "Potassium ethylparaben", "Potassium paraben", "Sodium methylparaben", "Sodium ethylparaben",
       "Sodium paraben", "Potassium methylparaben", "Calcium paraben"],
      PARABEN_A_LIMIT,
      quotes=["a) 4-Hydroxybenzoic acid and its Methyl- and Ethyl- esters, and their salts", "Methylparaben"],
      mode="scope", basis="acid (and 0.8 percent for a mixture of esters)", suffix="-a-esters"),
    E("ix", "Propylparaben",
      ["Butylparaben", "Butyl 4-hydroxybenzoate and its salts", "Propyl 4-hydroxybenzoate and its salts",
       "Sodium propylparaben", "Sodium butylparaben", "Potassium butylparaben", "Potassium propylparaben"],
      PARABEN_B_LIMIT,
      quotes=["b) Butyl 4-hydroxybenzoate and its salts, Propyl 4-hydroxybenzoate and its salts",
              "b) 0.14 percent (as acid) for sum of the individual concentration"],
      mode="scope", basis="acid, summed over butyl- and propylparaben and their salts",
      cond=PARABEN_B_COND, label=PARABEN_B_LABEL, suffix="-b",
      printed={"Propyl 4-hydroxybenzoate and its salts": "Propyl 4- hydroxybenzoate and its salts"}),
    E("x", "Dehydroacetic acid", ["3-Acetyl-6-methylpyran-2,4(3H)-dione and its salts"], "0.6 percent (as acid)",
      quotes=["3-Acetyl-6-methylpyran-2,4 (3H)-dione and its salts", "Dehydroacetic acid", "0.6 percent (as acid)"],
      limits=[{"maxPct": 0.6}], cond="Not to be used in aerosol dispensers (sprays)",
      printed={"3-Acetyl-6-methylpyran-2,4(3H)-dione and its salts": "3-Acetyl-6-methylpyran-2,4 (3H)-dione and its salts"}),
    E("x", "Sodium dehydroacetate", [], "0.6 percent (as acid)",
      quotes=["3-Acetyl-6-methylpyran-2,4 (3H)-dione and its salts", "Sodium dehydroacetate"], mode="scope", basis="acid",
      cond="Not to be used in aerosol dispensers (sprays)", suffix="-salts"),
    E("xi", "Formic acid", ["Formic acid and its sodium salt"], "0.5 percent (as acid)",
      quotes=["Formic acid and its sodium salt", "0.5 percent (as acid)"], limits=[{"maxPct": 0.5}]),
    E("xi", "Sodium formate", [], "0.5 percent (as acid)", quotes=["Formic acid and its sodium salt", "Sodium formate"],
      mode="scope", basis="acid", suffix="-salts"),
    E("xii", "Dibromohexamidine Isethionate", [], "0.1 percent",
      quotes=["3,3'-Dibromo-4,4' hexamethy- lenedioxydibenzamidine and its salts (including isethionate)",
              "Dibromohexamidine Isethionate"], limits=[{"maxPct": 0.1}]),
    E("xiii", "Thiomersal", ["Thimerosal"], HG_LIMIT, quotes=["Thiomersal", "Thimerosal", "0.007 percent (of Hg)"],
      mode="scope", basis="mercury (Hg)", fields=["EYE_PRODUCT"], ptype="Eye products", label="Contains thiomersal"),
    E("xiv", "Phenyl Mercuric Acetate", ["Phenylmercuric salts (including borate)", "Phenyl Mercuric Benzoate"], HG_LIMIT,
      quotes=["Phenylmercuric salts (including borate)", "Phenyl Mercuric Acetate", "Phenyl Mercuric Benzoate"],
      mode="scope", basis="mercury (Hg)", fields=["EYE_PRODUCT"], ptype="Eye products",
      label="Contains phenylmercuric compounds"),
    E("xv", "Undecylenic acid", ["Undec-10-enoic acid and its salts"], "0.2 percent (as acid)",
      quotes=["Undec-10-enoic acid and its salts", "Undecylenic acid", "0.2 percent (as acid)"], limits=[{"maxPct": 0.2}]),
    E("xv", "Sodium undecylenate",
      ["Potassium undecylenate", "Calcium undecylenate", "TEA-undecylenate", "MEA-undecylenate"], "0.2 percent (as acid)",
      quotes=["Undec-10-enoic acid and its salts", "sodium undecylenate"], mode="scope", basis="acid", suffix="-salts"),
    E("xvi", "Hexetidine", [], "0.1 percent", quotes=["Hexetidine"], limits=[{"maxPct": 0.1}]),
    E("xvii", "5-Bromo-5-nitro-1,3-dioxane", [], "0.1 percent",
      quotes=["5-Bromo-5-nitro-1,3-dioxane", "Rinse-off products avoid formation of nitrosamines"],
      limits=[{"maxPct": 0.1, "appliesTo": RO}], ptype="Rinse-off products", cond="Avoid formation of nitrosamines"),
    E("xviii", "Bronopol", ["2-Bromo-2-nitropropane-1,3-diol"], "0.1 percent",
      quotes=["Bronopol", "2-Bromo-2-nitropropane-1,3-diol", "Avoid formation of nitrosamines"],
      limits=[{"maxPct": 0.1}], cond="Avoid formation of nitrosamines"),
    E("xix", "Dichlorobenzyl Alcohol", ["2,4-Dichlorobenzyl alcohol"], "0.15 percent",
      quotes=["2,4-Dichlorobenzyl alcohol", "Dichlorobenzyl Alcohol", "0.15 percent"], limits=[{"maxPct": 0.15}]),
    E("xx", "Triclocarban", ["1-(4-Chlorophenyl)-3-(3,4-dichlorophenyl) urea"], "0.2 percent",
      quotes=["1-(4-Chlorophenyl)-3-(3,4-dichlorophenyl) urea (*)", "Triclocarban"], mode="dual",
      cond="Purity criteria: 3,3',4,4'-Tetrachloroazobenzene < 1 ppm; 3,3',4,4'-Tetrachloroazoxybenzene < 1 ppm"),
    E("xxi", "Chlorocresol", ["p-Chloro-m-Cresol"], "0.2 percent",
      quotes=["Chlorocresol", "p-Chloro-m-Cresol", "Not to be used in products applied on mucous membranes"],
      limits=[{"maxPct": 0.2}], excluded=MUCOSA, cond="Not to be used in products applied on mucous membranes",
      note="The CAS number is printed as 59-50-60."),
    E("xxii", "Triclosan", ["5-Chloro-2-(2,4-dichlorophenoxy) phenol"], "a) 0.3 percent; b) 0.2 percent",
      quotes=["Triclosan", "(a) 0.3 percent", "(b) 0.2 percent", "b) Mouthwashes."], mode="text",
      cond=("Only in: a) toothpastes, hand soaps, body soaps/shower gels, deodorants (non-spray), face powders and "
            "blemish concealers, nail products for cleaning the fingernails and toenails before the application of "
            "artificial nail systems (0.3 percent); b) mouthwashes (0.2 percent)"),
      printed={"5-Chloro-2-(2,4-dichlorophenoxy) phenol": "5-Chloro-2- (2,4-dichlorophenoxy) phenol"}),
    E("xxiii", "Chloroxylenol", ["Chloro-xylenol"], "0.5 percent", quotes=["Chloro-xylenol", "Chloroxylenol"],
      limits=[{"maxPct": 0.5}]),
    E("xxiv", "Imidazolidinyl urea", [], "0.6 percent", quotes=["Imidazolidinyl urea"], limits=[{"maxPct": 0.6}]),
    E("xxv", "Polyaminopropyl biguanide", ["Poly hexamethylenebiguanide hydrochloride"], "0.1 percent",
      quotes=["Poly hexamethylenebiguanide hydrochloride", "Polyaminopropyl biguanide",
              "Not to be used in applications that may lead to exposure of the end-user's lungs by inhalation"],
      limits=[{"maxPct": 0.1}],
      cond="Not to be used in applications that may lead to exposure of the end-user's lungs by inhalation"),
    E("xxvi", "Phenoxyethanol", ["2-Phenoxyethanol"], "1.0 percent", quotes=["2-Phenoxyethanol", "Phenoxyethanol"],
      limits=[{"maxPct": 1.0}]),
    E("xxvii", "Methenamine", [], "0.15 percent", quotes=["Methenamine"], limits=[{"maxPct": 0.15}]),
    E("xxviii", "Climbazole", ["1-(4-Chlorophenoxy)-1(imidazol-1-yl)-3,3-dimethylbutan-2-one"],
      "a) 0.2 percent; b) 0.2 percent; c) 0.2 percent; d) 0.5 percent",
      quotes=["Climbazole (*)", "a) Hair lotions;", "b) Face creams;", "c) Foot care products; and", "d) Rinse-off shampoo"],
      mode="dual", ptype="a) Hair lotions; b) Face creams; c) Foot care products; d) Rinse-off shampoo",
      printed={"1-(4-Chlorophenoxy)-1(imidazol-1-yl)-3,3-dimethylbutan-2-one":
               "1-(4-Chlorophenoxy)-1 (imidazol-1-yl)-3,3- dimethylbutan-2-one"}),
    E("xxix", "DMDM Hydantoin", ["1,3-Bis(hydroxymethyl)-5,5-dimethylimidazolidine-2,4-dione"], "0.6 percent",
      quotes=["DMDM Hydantoin"], limits=[{"maxPct": 0.6}],
      printed={"1,3-Bis(hydroxymethyl)-5,5-dimethylimidazolidine-2,4-dione":
               "1,3-Bis (hydroxymethyl)-5,5- dimethylimidazolidine-2,4- dione"}),
    E("xxx", "Benzyl alcohol", [], "1.0 percent", quotes=["Benzyl alcohol (*)"], mode="dual"),
    E("xxxi", "Piroctone Olamine", ["1-Hydroxy-4-methyl-6(2,4,4-trimethylpentyl)2-pyridon"],
      "a) 1.0 percent; b) 0.5 percent",
      quotes=["Piroctone Olamine", "a) Rinse-off products; and", "b) others products."],
      limits=[{"maxPct": 1.0, "appliesTo": RO}, {"maxPct": 0.5, "appliesTo": LO}],
      ptype="a) Rinse-off products; b) others products",
      printed={"1-Hydroxy-4-methyl-6(2,4,4-trimethylpentyl)2-pyridon": "1-Hydroxy-4-methyl-6 (2,4,4- trimethylpentyl) 2-pyridon"}),
    E("xxxii", "Bromochlorophene", [], "0.1 percent", quotes=["Bromochlorophene"], limits=[{"maxPct": 0.1}]),
    E("xxxiii", "o-Cymen-5-ol", ["4-Isopropyl-m-cresol"], "0.1 percent", quotes=["4-Isopropyl-m-cresol", "o-Cymen-5-ol"],
      limits=[{"maxPct": 0.1}]),
    E("xxxiv", "Methylchloroisothiazolinone and Methylisothiazolinone",
      ["Methylchloroisothiazolinone (and) Methylisothiazolinone", "Methylchloroisothiazolinone"],
      "0.0015 percent (of a mixture in the ratio 3 : 1 of 5-chloro-2-methylisothiazol-3(2H)-one and "
      "2-methylisothiazol-3(2H)-one)",
      quotes=["Methylchloroisothiazolinone and Methylisothiazolinone", "0.0015 percent (of a mixture in the ratio 3 : 1"],
      limits=[{"maxPct": 0.0015, "appliesTo": RO}], ptype="Rinse-off products", cond=MIT_EXCLUSIVE),
    E("xxxv", "Chlorhexidine", [], "0.3 percent (as chlorhexidine)",
      quotes=["Chlorhexidine", "0.3 percent (as chlorhexidine)"], limits=[{"maxPct": 0.3}]),
    E("xxxv", "Chlorhexidine Digluconate", ["Chlorhexidine Diacetate", "Chlorhexidine Dihydrochloride"],
      "0.3 percent (as chlorhexidine)", quotes=["Chlorhexidine Digluconate", "0.3 percent (as chlorhexidine)"],
      mode="scope", basis="chlorhexidine", suffix="-salts"),
    E("xxxvi", "Phenoxyisopropanol", ["1-Phenoxypropan-2-ol"], "1.0 percent",
      quotes=["1-Phenoxypropan-2-ol (*)", "Phenoxyisopropanol", "Only for rinse-off products"], mode="dual",
      ptype="Only for rinse-off products"),
    E("xxxvii", "Cetrimonium bromide",
      ["Alkyl (C12-22) trimethyl ammonium bromide and chloride", "Laurtrimonium bromide", "Laurtrimonium chloride",
       "Steartrimonium bromide"],
      "0.1 percent", quotes=["Alkyl (C 12-22) trimethyl ammonium bromide and chloride", "Cetrimonium bromide",
                             "Laurtrimonium chloride"],
      limits=[{"maxPct": 0.1}],
      printed={"Alkyl (C12-22) trimethyl ammonium bromide and chloride": "Alkyl (C 12-22) trimethyl ammonium bromide and chloride"}),
    E("xxxvii", "Cetrimonium chloride", ["Behentrimonium Chloride", "Steartrimonium chloride"], "0.1 percent",
      quotes=["Behentrimonium Chloride (*)", "Cetrimonium chloride (*)", "Steartrimonium chloride (*)"],
      mode="dual", suffix="-star"),
    E("xxxviii", "Dimethyl Oxazolidine", ["4,4-Dimethyl-1,3-oxazolidine"], "0.1 percent",
      quotes=["4,4-Dimethyl-1,3-oxazolidine", "Dimethyl Oxazolidine", "0.1 percent pH > 6"], limits=[{"maxPct": 0.1}],
      cond="pH > 6"),
    E("xxxix", "Diazolidinyl Urea", [], "0.5 percent", quotes=["Diazolidinyl Urea"], limits=[{"maxPct": 0.5}]),
    E("xl", "Hexamidine", ["Hexamidine diisethionate", "Hexamidine paraben", "Hexamidine diparaben"], "0.1 percent",
      quotes=["(including isethionate and p-hydroxybenzoate)", "Hexamidine diisethionate", "Hexamidine paraben/ Hexamidine diparaben"],
      limits=[{"maxPct": 0.1}]),
    E("xli", "Glutaral", ["Glutaraldehyde", "Glutaraldehyde (Pentane-1,5-dial)"], "0.1 percent",
      quotes=["Glutaraldehyde (Pentane-1,5-dial)", "Glutaral", "Not to be used in aerosols (sprays)."],
      limits=[{"maxPct": 0.1}], cond="Not to be used in aerosols (sprays)",
      label="Contains glutaral (only if the concentration exceeds 0.05 percent)"),
    E("xlii", "7-Ethylbicyclooxazolidine", [], "0.3 percent",
      quotes=["7-Ethylbicyclooxazolidine", "Not to be used in oral products and in products applied on mucous membranes"],
      limits=[{"maxPct": 0.3}], excluded=MUCOSA,
      cond="Not to be used in oral products and in products applied on mucous membranes"),
    E("xliii", "Chlorphenesin", [], "0.3 percent", quotes=["Chlorphenesin"], limits=[{"maxPct": 0.3}]),
    E("xliv", "Sodium Hydroxymethylglycinate", ["Sodium hydroxymethylamino acetate"], "0.5 percent",
      quotes=["Sodium hydroxymethylamino acetate", "Sodium Hydroxymethylglycinate",
              "Not to be used unless it can be shown that the maximum theore-tical concentration of releasable formaldehyde"],
      limits=[{"maxPct": 0.5}],
      cond=("Not to be used unless it can be shown that the maximum theoretical concentration of releasable "
            "formaldehyde, irrespective of the source, in the mixture as placed on the market is < 0.1 % w/w")),
    E("xlv", "Silver chloride", ["Silver chloride deposited on titanium dioxide"], "0.004 percent (as AgCl)",
      quotes=["Silver chloride deposited on titanium dioxide", "0.004 percent (as AgCl)",
              "Not to be used in products for children under 3 years of age, in oral products and in eye and lip products"],
      limits=[{"maxPct": 0.004}], excluded=MUCOSA,
      cond=("20 percent AgCl (w/w) on TiO2. Not to be used in products for children under 3 years of age, in oral "
            "products and in eye and lip products")),
    E("xlvi", "Benzethonium Chloride", [], "0.1 percent",
      quotes=["Benzethonium Chloride", "(b) Leave-on products other than oral products"], limits=[{"maxPct": 0.1}],
      ptype="(a) Rinse-off products; (b) Leave-on products other than oral products",
      cond="Leave-on oral products are not allowed"),
    E("xlvii", "Benzalkonium chloride", ["Benzalkonium bromide", "Benzalkonium saccharinate"],
      "0.1 percent (as Benzalkonium chloride)",
      quotes=["Benzalkonium chloride, bromide and saccharinate (*)", "0.1 percent (as Benzalkonium chloride)"],
      mode="dual", label="Avoid contact with eyes"),
    E("xlviii", "Benzylhemiformal", ["Methanol, (phenylmethoxy-)"], "0.15 percent",
      quotes=["Methanol, (phenylmethoxy-)", "Benzylhemiformal", "0.15 percent Rinse-off products"],
      limits=[{"maxPct": 0.15, "appliesTo": RO}], ptype="Rinse-off products"),
    E("xlix", "Iodopropynyl butylcarbamate", ["3-Iodo-2-propynylbutylcarbamate"],
      "a) 0.02 percent; b) 0.01 percent; c) 0.0075 percent",
      quotes=["Iodopropynyl butylcarbamate", "a) 0.02 percent;", "b) 0.01 percent; and", "c) 0.0075 percent.",
              "Not to be used in oral and lip products", "c) Deodorants/Anti-perspirants."],
      limits=[{"maxPct": 0.02, "appliesTo": RO}, {"maxPct": 0.01, "appliesTo": LO},
              {"maxPct": 0.0075, "whenCategory": "DEODORANT_ANTIPERSPIRANT"}],
      excluded=["LIP_PRODUCT", "ORAL_HYGIENE"],
      ptype="a) Rinse-off products; b) Leave-on products; c) Deodorants/Anti-perspirants", cond=IPBC_COND, label=IPBC_LABEL),
    E("l", "Methylisothiazolinone", ["2-Methyl-2H-isothiazol-3-one"], "0.0015 percent",
      quotes=["2-Methyl-2H-isothiazol-3-one", "Methylisothiazolinone7)", "0.0015 percent Rinse-off products"],
      limits=[{"maxPct": 0.0015, "appliesTo": RO}], ptype="Rinse-off products", cond=MIT_EXCLUSIVE),
    E("li", "Ethyl Lauroyl Arginate HCl", ["Ethyl-N-alpha-dodecanoyl-L-arginate hydrochloride"],
      "a) 0.15 percent; b) 0.4 percent",
      quotes=["Ethyl-N-alpha-dodecanoyl-L-arginate hydrochloride (*)", "Ethyl Lauroyl Arginate HCl"], mode="dual",
      ptype="a) Mouthwashes; b) Other products",
      cond=("a) Mouthwashes: not to be used in preparations for children under 10 years of age. b) Other products: not "
            "to be used in lip products, oral products (other than mouth washes), and spray products"),
      label="a) Not to be used in preparations for children under 10 years of age"),
    E("lii", "Citric acid (and) Silver citrate", [], "0.2 percent, corresponding to 0.0024 percent of silver",
      quotes=["Citric acid (and) Silver citrate", "Not to be used in oral products and eye products"],
      limits=[{"maxPct": 0.2}], excluded=["EYE_PRODUCT", "ORAL_HYGIENE"],
      cond="Not to be used in oral products and eye products"),
    E("liii", "Hydroxyethoxyphenyl Butanone", ["4-(3-ethoxy-4-hydroxyphenyl)butan-2-one"], "0.7 percent",
      quotes=["Hydroxyethoxy- phenyl Butanone", "0.7 percent"], limits=[{"maxPct": 0.7}],
      printed={"Hydroxyethoxyphenyl Butanone": "Hydroxyethoxy- phenyl Butanone"}),
]


def spellings(v):
    """Spellings of a limit value, as the rule contract accepts them (0.1 -> 0.1, .1, 0.10, ...)."""
    out = {repr(v).rstrip("0").rstrip(".") if "." in repr(v) else repr(v)}
    out |= {f"{v:.{d}f}" for d in range(1, 7) if float(f"{v:.{d}f}") == v}
    for x in list(out):
        out.add(x.replace(".", ","))
        if x.startswith("0."):
            out.add(x[1:])
    return out


def states_limit(text, v):
    """Does the text print the value followed by "percent" (src/lib/evals/contract/source-text.ts)?"""
    return any(re.search(rf"(?<![\d.,]){re.escape(n)}(?!\d)\s*(%|percent|per\s*cent)", text, re.I) for n in spellings(v))


def limit_quotes(e, source):
    """The column (3) cell stating each capped limit ("a) 1.0 percent", "0.1 percent"), when no quote
    of the entry states it yet. Taken from the entry's limit as printed, checked against the PDF."""
    out = []
    for lim in e["limits"]:
        if any(states_limit(q, lim["maxPct"]) for q in e["quotes"] + out):
            continue
        cells = [m.group(0).strip() for m in re.finditer(r"(?:\(?[a-d]\)\s*)?\d+(?:\.\d+)?\s*percent", e["limit"])]
        hit = next((c for c in cells if states_limit(c, lim["maxPct"]) and flat(c) in source), None)
        assert hit, (e["sl"], lim)
        out.append(hit)
    return out


def build(e):
    sl = e["sl"]
    sl_id = "salicylic-acid" if sl == "unnumbered" else sl
    citation = f"{CITE}/{sl}" if sl != "unnumbered" else f"{CITE}/unnumbered (Salicylic acid)"
    parts = [f"{e['target']} is a preservative allowed in cosmetics in India only within the limits of {TITLE}. Maximum authorised concentration: {e['limit']}."]
    if e["ptype"]:
        parts.append(f"Product type: {e['ptype']}.")
    if e["cond"]:
        parts.append(f"Other limitations: {e['cond']}.")
    if e["label"]:
        parts.append(f"Label warnings: {e['label']}.")
    if e["mode"] == "dual":
        parts.append(DUAL_NOTE)
    if e["mode"] == "scope":
        parts.append(ACID_NOTE.format(basis=e["basis"]))
    if e["note"]:
        parts.append(e["note"])
    parts.append(f"({citation})")
    card = {
        "id": f"in-is4707-p3-{sl_id}{e['suffix']}",
        "markets": ["IN_CDSCO"],
        "kind": "INGREDIENT",
        "target": e["target"],
        "aliases": sorted({n for n in e["names"] if n.lower() != e["target"].lower()}, key=lambda x: (x.lower(), x)),
        "ruleStatus": "RESTRICTED",
        "citation": citation,
        "text": " ".join(parts),
        "sourceUrl": URL,
        "effectiveDate": EFFECTIVE,
        "lastVerified": VERIFIED,
        "sourceQuotes": e["quotes"] + ([NOTE_1] if e["mode"] == "dual" else []),
    }
    if e["mode"] == "cap":
        card["limits"] = e["limits"]
    if e["mode"] in ("cap", "scope"):
        if e["fields"]:
            card["fields"] = e["fields"]
        if e["excluded"]:
            card["excludedFields"] = e["excluded"]
        if e["product_types"]:
            card["productTypes"] = e["product_types"]
    return card


def main():
    text = watermark_free_text()
    assert not re.search(r"BSB\s+Edge", text)
    source = flat(text)
    found = set(re.findall(r"(?:^|\s)([ivxl]+)\)", text))
    missing_sl = [r for r in ROMAN if r not in found]
    assert not missing_sl, f"Sl No not found in the PDF: {missing_sl}"
    assert {e["sl"] for e in ENTRIES} == set(ROMAN) | {"unnumbered"}, "an entry is missing from ENTRIES"
    problems = []
    for e in ENTRIES:
        for q in e["quotes"] + [NOTE_1]:
            if flat(q) not in source:
                problems.append(f"{e['sl']}: quote {q!r}")
        for n in [e["target"], *e["names"]]:
            if flat(e["printed"].get(n, n)).lower() not in source.lower():  # case as printed may differ
                problems.append(f"{e['sl']}: name {n!r}")
    assert not problems, "not in the PDF text:\n" + "\n".join(problems)
    for e in ENTRIES:
        if e["mode"] == "cap":
            e["quotes"] = e["quotes"] + limit_quotes(e, source)
    cards = [build(e) for e in ENTRIES]
    ids = [c["id"] for c in cards]
    assert len(ids) == len(set(ids)), "duplicate card ids"
    blob = json.dumps(cards, ensure_ascii=False)
    assert not re.search(r"BSB\s+Edge|@|\b\d{1,3}(\.\d{1,3}){3}\b", blob)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "is4707-part3-preservatives.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    write_review(cards)
    by = lambda m: [e for e in ENTRIES if e["mode"] == m]
    print(f"{len(ROMAN) + 1} entries; {len(cards)} cards; capped {len(by('cap'))}; scope-only {len(by('scope'))}; "
          f"dual-use text {len(by('dual'))}; text {len(by('text'))}")


def write_review(cards):
    by = lambda m: [e for e in ENTRIES if e["mode"] == m]
    sl_name = lambda e: f"{e['sl']} {e['target']}" + (e["suffix"] and f" ({e['suffix'].strip('-')})")
    split = {}
    for e in ENTRIES:
        split.setdefault(e["sl"], []).append(e)
    lines = [
        "# India IS 4707 Part 3 (preservatives): review notes",
        "",
        "Source: IS 4707 (Part 3) : 2025, \"List of Preservatives Allowed in Cosmetics with Restriction\" (BIS, "
        f"August 2025; effectiveDate {EFFECTIVE} as no day is printed). No amendment issued. Annex A rows i-liii plus "
        f"one unnumbered row (salicylic acid, printed between iii and iv): {len(ROMAN) + 1} entries, {len(cards)} cards. "
        "Built by scripts/ingest_india_is4707_part3.py; every name and quote is checked against the PDF text.",
        "",
        "Every card is RESTRICTED (the standard's title: \"allowed with restriction\"). Whether a preservative that "
        "is not on this list may be used at all (positive list) is a decision item, not encoded.",
        "",
        f"## Capped and checked: {len(by('cap'))}",
        "",
        *[f"- {sl_name(e)}: {e['limit']}" + (f"; {e['ptype']}" if e["ptype"] else "") +
          (f"; barred: {', '.join(e['excluded'])}" if e["excluded"] else "") for e in by("cap")],
        "",
        f"## (*) entries, text only (WARN, never FAIL on the cap): {len(by('dual'))}",
        "",
        "Note 1: substances marked (*) may be used at other concentrations for other purposes apparent from the "
        "product (deodorants in soaps, anti-dandruff agents in shampoos). In entry xxxvii only three of the seven "
        "names carry (*): those three are a separate text-only card; the other four keep the 0.1 percent cap.",
        "",
        *[f"- {sl_name(e)}" for e in by("dual")],
        "",
        f"## Cap counted as another moiety: product scope only, no % check (WARN): {len(by('scope'))}",
        "",
        "\"(acid)\" / \"(as acid)\": the free acid's card is checked; salts and esters get this card. Parabens: "
        "the esters' caps are \"as acid\" and the mixture totals (0.8 percent; butyl + propyl 0.14 percent) cannot "
        "be checked per ingredient. Thiomersal and phenylmercuric salts: counted as Hg, eye products only.",
        "",
        *[f"- {sl_name(e)}: as {e['basis']}" for e in by("scope")],
        "",
        f"## Kept as text (WARN): {len(by('text'))}",
        "",
        "- xxii Triclosan: allowed only in a list of product kinds (toothpastes, hand and body soaps, non-spray "
        "deodorants, face powders, blemish concealers, nail cleaners; mouthwashes at 0.2 percent) that does not map "
        "onto the app's categories (toothpaste and mouthwash are both oral hygiene with different caps).",
        "",
        "## Entries split into several cards",
        "",
        *[f"- {sl}: " + "; ".join(c["target"] + (c["suffix"] and f" ({c['suffix'].strip('-')})") for c in es)
          for sl, es in split.items() if len(es) > 1],
        "",
        "## Category words",
        "",
        "- \"mucous membranes\" = eye, lip and oral products (xxi, xlii); \"oral products\" = oral hygiene; "
        "\"eye and lip products\" (xlv, lii, xlix) as written.",
        "- xiii, xiv \"Eye products\": only eye products (fields).",
        "- i: oral products 1.7 percent apply to oral hygiene whatever the product type; rinse-off 2.5, leave-on 0.5.",
        "- xlvi Benzethonium chloride: 0.1 percent in rinse-off and leave-on; \"leave-on other than oral\" is text.",
        "- xxxiv: the label name \"Methylchloroisothiazolinone\" alone matches the mixture entry (it is only sold "
        "in the 3:1 mixture); the cap is the mixture's.",
        "",
        "## Conditions written as text (\"Other limitations\" / \"Label warnings\")",
        "",
        "Children under 3 (salicylic acid, parabens b, IPBC, silver chloride), children under 10 (ethyl lauroyl "
        "arginate), sprays/aerosols (viii, x, xli, li), inhalation (xxv, salicylic acid), nitrosamines (xvii, xviii), "
        "pH (xxxviii), purity (xx), releasable formaldehyde (xliv), body lotions and creams (xlix), MIT vs MCI/MIT "
        "mutually exclusive (xxxiv, l), label wordings. Such a card WARNs below 80 percent of the cap.",
        "",
        "## Rule contract (2026-12-18)",
        "",
        "- Every capped card also quotes the column (3) cell stating each cap (e.g. \"0.1 percent\", "
        "\"a) 1.0 percent\"), taken from the entry's limit as printed and checked against the PDF text.",
        "",
        "## Oddities in the source",
        "",
        "- The salicylic acid row has no Sl No; its citation is \"India IS 4707 Part 3/unnumbered (Salicylic acid)\".",
        "- Cross-references use the EU Annex V numbers: parabens \"entry 11a and b\", footnote 2A \"entry 55\", "
        "footnote 7 \"entry 37 of Part 3\" (meaning xxxiv and l here).",
        "- xxi Chlorocresol: CAS printed 59-50-60 (not a valid CAS; 59-50-7 is chlorocresol). CAS not used for matching.",
        "- lii: \"0.0024s percent of silver\" (stray s).",
        "- Note 4 (formaldehyde releasers: label \"contains formaldehyde\" above 0.05 percent formaldehyde) is not on "
        "any card: it depends on the finished product's free formaldehyde.",
        "",
    ]
    (OUT / "is4707-part3-review.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
