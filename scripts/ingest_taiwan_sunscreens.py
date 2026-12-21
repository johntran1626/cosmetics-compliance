#!/usr/bin/env python3
"""Build Taiwan (TW_TFDA) sunscreen (UV filter) rule cards (化粧品防曬劑成分使用限制表).

Source (data/sources/taiwan/): sunscreen-2024.pdf, MOHW notice 衛授食字第1131602015號
(2024-05-30, in force 2024-07-01), entries 1–27, plus the notice and platform page.

Rules (see data/rules/taiwan/sunscreens-review.md):
  * Every entry is RESTRICTED with its cap as an upper bound in every product, as ASEAN
    Annex VII. A lower cap for another purpose ("作為保護劑用途，限量≤0.5%") stays in the text.
  * "以 acid 計": the cap is checked on the free acid only; salts get the card without a %.
  * Zinc oxide and titanium dioxide are also colorants: never FAIL on the UV-filter cap (text,
    WARN), as approved for ASEAN.
  * Note 1: UV filters not in the table are allowed only as the EU, US or Japan permit them;
    not checked (registry notCovered).

Run: python3 -I scripts/ingest_taiwan_sunscreens.py
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from taiwan_pdf_tables import (  # noqa: E402
    BRIDGE_SOURCES, TAIWAN_SOURCES, SourceNames, limit_quotes, printed_aliases, raw_flat, read_rows,
)
from ingest_taiwan_prohibited import GENERIC, NOT_A_NAME, bridged, cas_bridge  # noqa: E402
from ingest_taiwan_restricted import CAS_RE, VERIFIED, nfkc, split_names  # noqa: E402

SRC = ROOT / "data/sources/taiwan"
OUT = ROOT / "data/rules/taiwan"
CITE = "Taiwan TFDA Sunscreen List"
URL = "https://cosmeticregulation.fda.gov.tw/rules_info.php?ms=ZXFfSUQ9MzQz"
ALSO_COLORANT = {"zinc oxide", "titanium dioxide"}
PCT = re.compile(r"(\d+(?:\.\d+)?)\s*%")
# Words the PDF breaks across lines, with or without a hyphen, rejoined as the same name is
# printed unbroken elsewhere (layout repair only: hyphens that are part of a name are kept).
LINE_BREAKS = [
    ("benzo-ate", "benzoate"), ("methoxybe nzophenone", "methoxybenzophenone"),
    ("trimeth ylcyclohexyl", "trimethylcyclohexyl"), ("methox-y", "methoxy"),
    ("Phenylbenzimidaz-ole", "Phenylbenzimidazole"), ("-5 -sulfonic", "-5-sulfonic"),
    ("po-tassium", "potassium"), ("tri-ethanolamine", "triethanolamine"), ("pro-pane", "propane"),
    ("Phenylenedimet hylene", "Phenylenedimethylene"), ("(7, 7-", "(7,7-"),
    ("methanes ulfonic", "methanesulfonic"), ("diphenylacr ylic", "diphenylacrylic"),
    ("Phe-nol", "Phenol"), ("benzotriazol-2 -yl", "benzotriazol-2-yl"), ("methy l-3", "methyl-3"),
    ("tetramethyl-1 -(", "tetramethyl-1-("), ("disil oxanyl", "disiloxanyl"), ("(2 H-", "(2H-"),
    ("tet-ramethylbutylphenol", "tetramethylbutylphenol"), ("hexyloxyph enol", "hexyloxyphenol"),
    ("ben-zalmalonate", "benzalmalonate"), ("1,3, 5-triazine", "1,3,5-triazine"),
    ("hy droxybenzoyl", "hydroxybenzoyl"), ("hy-droxybenzoyl", "hydroxybenzoyl"), ("cam-phor", "camphor"),
    ("al-pha", "alpha"), ("yliden e", "ylidene"), ("ben-zalkonium", "benzalkonium"),
    ("meth-osulfate", "methosulfate"), ("2-ox oborn", "2-oxoborn"), ("dimeth ylethyl", "dimethylethyl"),
    ("phe-nyl", "phenyl"), ("triazine -2,4", "triazine-2,4"), ("bu-tamido", "butamido"),
    ("dis ulfonic", "disulfonic"), ("Isopen-tyl", "Isopentyl"), ("Polyacrylamidome-thyl", "Polyacrylamidomethyl"),
    ("tria-zine", "triazine"),
]
# ASEAN Annex VII names that are run together or cut there, not names of their own.
BRIDGE_JUNK = {"Terephthalylidene", "Dicamphor Sulfonic Acid", "Oxybenzone Benzophenone-3",
               "Tris-biphenyl triazine Tris-biphenyl triazine (nano)"}
# Salt names of an entry whose cap is counted as the acid. Benzophenone-5 is the INCI name of
# the sodium salt the entry names ("…sulfonic acid and its sodium salt").
SALT = re.compile(r"salt|sodium|potassium|triethanolamine|^Benzophenone-5$", re.I)
GROUP = re.compile(r"\band its .*salts?$", re.I)


def repaired(text: str) -> str:
    text = nfkc(text)
    for broken, whole in LINE_BREAKS:
        text = text.replace(broken, whole)
    return text


def main():
    rows, _ = read_rows(str(SRC / "sunscreen-2024.pdf"))
    assert [r["n"] for r in rows] == list(range(1, 28)), "expected entries 1–27"
    bridge = cas_bridge()
    review = {"text": [], "salts": [], "purpose": [], "bridged": 0}
    cards = []
    for r in rows:
        n = r["n"]
        # The last row's bands also hold the table notes ("1.除本表所列成分…"): keep its own band.
        bands = [r["cells"][0]] if n == 27 else r["cells"]
        lines = [r["lines"][0]] if n == 27 else r["lines"]
        col = {k: " ".join(c.get(k, "") for c in bands if c.get(k)).strip() for k in range(8)}
        if n == 27:
            col = {k: re.split(r"\s+\d\.|曬劑成分", v)[0].strip() if k in (1, 2, 4) else v for k, v in col.items()}
        chem = split_names(repaired(col[1]))
        inci = split_names(repaired(col[2]))
        target = inci[0] if inci else chem[0]
        cas = sorted(set(CAS_RE.findall(re.sub(r"-\s+(\d)\b", r"-\1", col[3]))))
        names = set(inci + chem)
        extra = {x for x in bridged(bridge, cas, bool(re.search(r"salts?\b", col[1], re.I)))
                 if not NOT_A_NAME.match(x) and not GENERIC.match(x) and x not in BRIDGE_JUNK}
        if extra - names:
            review["bridged"] += 1
        limit_text = nfkc(col[5])
        main_text = re.sub(r"\([^()]*用途[^()]*\)", "", limit_text)
        if main_text != limit_text:
            review["purpose"].append((n, target, limit_text))
        pcts = PCT.findall(main_text)
        parts = [f"{target}{' (CAS ' + ', '.join(cas) + ')' if cas else ''} is a UV filter restricted in cosmetics "
                 f"in Taiwan ({CITE} #{n}). 限量標準: {limit_text}."]
        if col[6]:
            parts.append(f"限制規定 (conditions): {nfkc(col[6])}")
        if col[7]:
            parts.append(f"應刊載之注意事項 (required label warning): {nfkc(col[7])}")
        base = {
            "markets": ["TW_TFDA"], "kind": "INGREDIENT", "ruleStatus": "RESTRICTED",
            "citation": f"{CITE}/{n}", "text": " ".join(parts), "sourceUrl": URL,
            "effectiveDate": "2024-07-01", "lastVerified": VERIFIED,
            "sourceQuotes": [nfkc(c[1]) for c in bands if c.get(1)] if n != 27 else ["Titanium dioxide"],
            "_lines": lines,
        }
        all_names = names | extra
        alias = lambda ns, t: sorted({x for x in ns if x.lower() != t.lower()}, key=lambda x: (x.lower(), x))
        if target.lower() in ALSO_COLORANT or len(pcts) != 1:
            review["text"].append((n, target, "also a colorant" if target.lower() in ALSO_COLORANT else limit_text))
            cards.append(dict(base, id=f"tw-sunscreen-{n}", target=target, aliases=alias(all_names, target)))
            continue
        cap = [{"maxPct": float(pcts[0])}]
        if re.search(r"以\s*acid\s*計", main_text):
            # "X and its salts" describes the group; it is not a name a label would carry.
            group = {x for x in all_names if GROUP.search(x)}
            salts = {x for x in all_names - group if SALT.search(x)}
            acid = all_names - group - salts
            if acid:
                acid_target = target if target in acid else sorted(acid, key=len)[0]
                cards.append(dict(base, id=f"tw-sunscreen-{n}", target=acid_target,
                                  aliases=alias(acid, acid_target), limits=cap))
            if salts:
                st = target if target in salts else sorted(salts, key=len)[0]
                cards.append(dict(base, id=f"tw-sunscreen-{n}-salts" if acid else f"tw-sunscreen-{n}",
                                  target=st, aliases=alias(salts, st)))
            review["salts"].append((n, target, sorted(salts), sorted(group)))
            continue
        cards.append(dict(base, id=f"tw-sunscreen-{n}", target=target, aliases=alias(all_names, target), limits=cap))
    # Rule contract: quote the cell stating each % and keep only aliases printed in the saved
    # sources (this list, or the ASEAN/China lists of the CAS bridge).
    index = SourceNames(TAIWAN_SOURCES + BRIDGE_SOURCES)
    review["dropped"], review["unquoted"] = [], []
    for c in cards:
        lines = c.pop("_lines")
        pcts = sorted({lim["maxPct"] for lim in c.get("limits", [])})
        quotes, missing = limit_quotes(lines, pcts, raw_flat("data/sources/taiwan/sunscreen-2024.pdf"))
        c["sourceQuotes"] = c["sourceQuotes"] + [q for q in quotes if q not in c["sourceQuotes"]]
        review["unquoted"] += [(c["id"], p) for p in missing]
        printed_aliases(c, index, review["dropped"])
    (OUT / "sunscreens.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# Taiwan sunscreen list: review notes", "",
        f"Source: {CITE} (化粧品防曬劑成分使用限制表, 衛授食字第1131602015號, 2024-05-30, in force 2024-07-01), "
        f"entries 1–27, {len(cards)} cards. Each cap is an upper bound in every product. UV filters not in the table "
        "are allowed only as the EU, US or Japan permit them (note 1): not checked.", "",
        f"## Kept as text (WARN): {len(review['text'])}", "",
        *[f"- #{n} {t}: {why}" for n, t, why in review["text"]], "",
        f"## Lower cap for another purpose, kept in the text (the headline cap is checked): {len(review['purpose'])}", "",
        *[f"- #{n} {t}: {lt}" for n, t, lt in review["purpose"]], "",
        f"## Cap counted as the acid (以 acid 計): checked on the free acid; salts get a card without a %: "
        f"{len(review['salts'])}", "",
        *[f"- #{n} {t}: salt names {', '.join(s) or 'none listed (salts are not matched by name)'}"
          + (f"; group wording not used as a name: {'; '.join(g)}" if g else "") for n, t, s, g in review["salts"]],
        "", f"## ASEAN Annex VII names not used (run together or cut in that list): {len(BRIDGE_JUNK)}", "",
        *[f"- {x}" for x in sorted(BRIDGE_JUNK)], "",
        "## Provenance (rule contract)", "",
        "Each card quotes its name cell and, for every % limit, the limit cell, verbatim from the list's PDF.",
        f"Limits with no quotable cell: {len(review['unquoted'])}",
        *[f"- {cid}: {p}%" for cid, p in review["unquoted"]], "",
        "Aliases must be printed in the saved sources: this list, or for names taken over by the CAS bridge "
        "the ASEAN Annexes (data/sources/asean/annexes-2026-06.pdf) and China STSC 2015 "
        "(data/sources/china/stsc-2015.pdf). Names rejoined from line breaks that the PDF prints only broken, "
        "or derived by the bridged cards, are dropped:",
        f"Dropped: {len(review['dropped'])}",
        *[f"- {cid}: {name}" for cid, name in review["dropped"]], "",
    ]
    (OUT / "sunscreens-review.md").write_text("\n".join(lines))
    print(f"{len(cards)} cards; text {len(review['text'])}; purpose {len(review['purpose'])}; "
          f"salt cards {len(review['salts'])}; bridged {review['bridged']}")


if __name__ == "__main__":
    main()
