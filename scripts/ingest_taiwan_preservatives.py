#!/usr/bin/env python3
"""Build Taiwan (TW_TFDA) preservative rule cards (化粧品防腐劑成分名稱及使用限制表).

Source (data/sources/taiwan/): preservatives-2019.pdf, MOHW notice 衛授食字第1081609206號
(2019-12-05, in force 2020-07-01), entries 1–57, plus the notice and platform page.

Same columns and parsing as the restricted list (scripts/ingest_taiwan_restricted.py).
Rules (see data/rules/taiwan/preservatives-review.md):
  * Every entry is RESTRICTED with the cap structured where the columns map cleanly.
  * Footnote (1)/(3) entries ("for non-preservative use see the restricted / specific-purpose
    table") never FAIL on the preservative cap: kept as text (WARN), as ASEAN Annex VI.
  * "以 acid 計" / "以 phenol 計": the cap is checked on the free acid (phenol) only; its salts
    and esters get a separate card with the scope but no % check.
  * Unlabelled conditions "不得使用於 … 口腔/唇部/眼部/接觸黏膜部位 … 產品" bar those categories
    (mucosa = lip, eye and oral, as approved for Japan). Conditions about children, sprays,
    pH or purity stay as text.
  * Not a positive list: preservatives not in the table are allowed at the strictest EU/US/Japan
    limit (※ note), which this app does not check (registry notCovered).

Run: python3 -I scripts/ingest_taiwan_preservatives.py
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
from ingest_taiwan_restricted import (  # noqa: E402
    CAS_RE, VERIFIED, join_merged, joined, nfkc, split_names, structure, variants,
)

SRC = ROOT / "data/sources/taiwan"
OUT = ROOT / "data/rules/taiwan"
CITE = "Taiwan TFDA Preservative List"
URL = "https://cosmeticregulation.fda.gov.tw/rules_info.php?ms=ZXFfSUQ9Mjg3"
MARK = re.compile(r"\s*\(\s*([123])\s*\)")
NON_PRESERVATIVE = {"1", "3"}
BAR = {"口腔": ["ORAL_HYGIENE"], "唇部": ["LIP_PRODUCT"], "眼部": ["EYE_PRODUCT"],
       "接觸黏膜部位": ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"]}


def barred(cond: str):
    """Categories an unlabelled condition bars, e.g. "不得使用於口腔與眼部產品。"."""
    out = set()
    for sentence in re.split(r"[。;；]", nfkc(cond)):
        if "不得使用於" not in sentence or re.search(r"孩童|兒童|\([a-z]\)|噴霧", sentence):
            continue
        for word, cats in BAR.items():
            if word in sentence:
                out.update(cats)
    return sorted(out)


def read():
    rows, _ = read_rows(str(SRC / "preservatives-2019.pdf"))
    out = []
    for r in rows:
        keep = [i for i, c in enumerate(r["cells"]) if not re.match(r"^\(\d\)|^※", c.get(0, ""))]
        bands = [r["cells"][i] for i in keep]
        col = {k: " ".join(c.get(k, "") for c in bands if c.get(k)).strip() for k in range(8)}
        out.append({"n": r["n"], "col": col, "bands": bands, "lines": [r["lines"][i] for i in keep]})
    join_merged(out)
    return out


def main():
    entries = read()
    assert [e["n"] for e in entries] == list(range(1, 58)), "expected entries 1–57"
    bridge = cas_bridge()
    review = {"text": [], "split": [], "scope_only": [], "barred": [], "bridged": 0}
    cards = []
    for e in entries:
        n, col = e["n"], e["col"]
        marks = set(MARK.findall(col[1] + " " + col[2]))
        chem = split_names(MARK.sub("", col[1]))
        inci = split_names(MARK.sub("", col[2]))
        target = joined(inci[0] if inci else chem[0])
        cas = sorted(set(CAS_RE.findall(col[3])))
        names = set()
        for nm in inci + chem:
            names |= variants(nm)
        group = bool(re.search(r"\b(salts?|esters?)\b", col[1], re.I))
        extra = {x for x in bridged(bridge, cas, group) if not NOT_A_NAME.match(x) and not GENERIC.match(x)
                 and not re.search(r"\band its compounds\b", x)}
        garbled = lambda x: re.search(r"\(\s*[A-Z]?\s*\)", x)  # subscripts lost: "(C )"
        names = {x for x in names if not garbled(x)}
        extra = {x for x in extra if not garbled(x)}
        if extra - names:
            review["bridged"] += 1
        use = " ".join(x for x in [col[4] and f"產品類型/使用範圍: {nfkc(col[4])};", f"限量標準: {nfkc(col[5]) or '—'}"] if x)
        parts = [f"{target}{' (CAS ' + ', '.join(cas) + ')' if cas else ''} is a preservative restricted in "
                 f"cosmetics in Taiwan ({CITE} #{n}). {use}."]
        if col[6]:
            parts.append(f"限制規定 (conditions): {nfkc(col[6])}")
        if col[7]:
            parts.append(f"應刊載之注意事項 (required label warning): {nfkc(col[7])}")
        if marks & NON_PRESERVATIVE:
            parts.append("Footnote: for non-preservative use, the restricted list applies instead.")
        base = {
            "markets": ["TW_TFDA"],
            "kind": "INGREDIENT",
            "ruleStatus": "RESTRICTED",
            "citation": f"{CITE}/{n}",
            "text": " ".join(parts),
            "sourceUrl": URL,
            "effectiveDate": "2020-07-01",
            "lastVerified": VERIFIED,
            "sourceQuotes": [q for b in e["bands"] if b.get(1) for q in [nfkc(b[1])]],
            "_entry": e,
        }
        s = None if marks & NON_PRESERVATIVE else structure(col[4], col[5])
        bar = barred(col[6])
        if s is None:
            review["text"].append((n, target, "footnote (%s)" % ",".join(sorted(marks)) if marks & NON_PRESERVATIVE else nfkc(col[5])))
            card = dict(base, id=f"tw-preservative-{n}", target=target,
                        aliases=sorted({x for x in names | extra if x.lower() != target.lower()}, key=lambda x: (x.lower(), x)))
            if bar:
                card["excludedFields"] = bar
                review["barred"].append((n, target, bar))
            cards.append(card)
            continue
        s.pop("_rinse_only")
        if bar:
            s["excludedFields"] = sorted(set(s["excludedFields"]) | set(bar))
            review["barred"].append((n, target, bar))
        basis = {b.strip().lower() for b in re.findall(r"以\s*([^計]+?)\s*計", nfkc(col[5]))}
        all_names = names | extra
        if basis and basis <= {"acid", "phenol"}:
            # The cap counts the free acid (phenol): check it on that name; salts/esters keep scope only.
            bare = lambda x: re.sub(r"\s*\([^()]*\)", "", x).strip()
            own = {x for x in all_names if re.search(r"(acid|-2-ol|phenol)$", bare(x), re.I)
                   and not re.search(r"salt|ester|\bits\b", x, re.I)}
            if not own:  # only salts and esters listed (e.g. #4): scope only, no % check
                pts = {l.get("appliesTo") for l in s["limits"]}
                s["productTypes"] = sorted(pts) if len(pts) == 1 and None not in pts else []
                s["limits"] = []
                card = dict(base, id=f"tw-preservative-{n}", target=target,
                            aliases=sorted({x for x in all_names if x.lower() != target.lower()}, key=lambda x: (x.lower(), x)))
                card.update({k: v for k, v in s.items() if v})
                cards.append(card)
                review["scope_only"].append((n, target, "acid (salts and esters only)"))
                continue
            acid_target = joined(sorted(own, key=lambda x: (len(x), x))[0])
            rest = all_names - own
            acid = dict(base, id=f"tw-preservative-{n}", target=acid_target,
                        aliases=sorted({x for x in own if x.lower() != acid_target.lower()}, key=lambda x: (x.lower(), x)))
            acid.update({k: v for k, v in s.items() if v})
            cards.append(acid)
            if rest:
                salt_target = joined(sorted(rest, key=lambda x: (len(x), x))[0])
                salts = dict(base, id=f"tw-preservative-{n}-salts", target=salt_target,
                             aliases=sorted({x for x in rest if x.lower() != salt_target.lower()}, key=lambda x: (x.lower(), x)))
                pts = {l.get("appliesTo") for l in s["limits"]}
                salts.update({k: v for k, v in s.items() if v and k != "limits"})
                if len(pts) == 1 and None not in pts:
                    salts["productTypes"] = sorted(pts)
                cards.append(salts)
            review["split"].append((n, acid_target, len(rest)))
            continue
        if basis and not all(b.replace(" ", "") in {x.lower().replace(" ", "") for x in all_names} for b in basis):
            review["scope_only"].append((n, target, ", ".join(sorted(basis))))
            pts = {l.get("appliesTo") for l in s["limits"]}
            s["productTypes"] = sorted(pts) if len(pts) == 1 and None not in pts else []
            s["limits"] = []
        card = dict(base, id=f"tw-preservative-{n}", target=target,
                    aliases=sorted({x for x in all_names if x.lower() != target.lower()}, key=lambda x: (x.lower(), x)))
        card.update({k: v for k, v in s.items() if v})
        cards.append(card)
    # Rule contract: quote the cell stating each % and keep only aliases printed in the saved
    # sources (this list, or the ASEAN/China lists of the CAS bridge).
    index = SourceNames(TAIWAN_SOURCES + BRIDGE_SOURCES)
    review["dropped"], review["unquoted"] = [], []
    for c in cards:
        e = c.pop("_entry")
        pcts = sorted({lim["maxPct"] for lim in c.get("limits", [])})
        quotes, missing = limit_quotes(e["lines"], pcts, raw_flat("data/sources/taiwan/preservatives-2019.pdf"))
        c["sourceQuotes"] = c["sourceQuotes"] + [q for q in quotes if q not in c["sourceQuotes"]]
        review["unquoted"] += [(c["id"], p) for p in missing]
        printed_aliases(c, index, review["dropped"])
        # A country note from the ASEAN bridge, not a name (user decision 2026-12-21).
        c["aliases"] = [a for a in c.get("aliases", []) if not a.startswith("Singapore:")]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "preservatives.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# Taiwan preservative list: review notes",
        "",
        f"Source: {CITE} (化粧品防腐劑成分名稱及使用限制表, 衛授食字第1081609206號, 2019-12-05, in force 2020-07-01), "
        f"entries 1–57, {len(cards)} cards. Not a positive list: unlisted preservatives are allowed at the strictest "
        "EU/US/Japan limit (※ note), not checked.",
        "",
        f"## Kept as text (WARN): {len(review['text'])}",
        "",
        *[f"- #{n} {t}: {why}" for n, t, why in review["text"]],
        "",
        f"## Cap counted as the acid (phenol): checked on the free acid only; salts/esters scope only: {len(review['split'])}",
        "",
        *[f"- #{n} {t} (+{k} salt/ester names)" for n, t, k in review["split"]],
        "",
        f"## Cap counted as another moiety: scope only: {len(review['scope_only'])}",
        "",
        *[f"- #{n} {t}: as {b}" for n, t, b in review["scope_only"]],
        "",
        f"## Categories barred by the conditions column: {len(review['barred'])}",
        "",
        *[f"- #{n} {t}: {', '.join(b)}" for n, t, b in review["barred"]],
        "",
        "## Provenance (rule contract)",
        "",
        "Each card quotes its name cell and, for every % limit, the limit cell (with the product-type cell "
        "beside it where the PDF text keeps them together), verbatim from the list's PDF.",
        f"Limits with no quotable cell: {len(review['unquoted'])}",
        *[f"- {cid}: {p}%" for cid, p in review["unquoted"]],
        "",
        "Aliases must be printed in the saved sources: this list, or for names taken over by the CAS bridge "
        "the ASEAN Annexes (data/sources/asean/annexes-2026-06.pdf) and China STSC 2015 "
        "(data/sources/china/stsc-2015.pdf). Names the PDF reader or the bridged cards derived are dropped:",
        f"Dropped: {len(review['dropped'])}",
        *[f"- {cid}: {name}" for cid, name in review["dropped"]],
        "",
    ]
    (OUT / "preservatives-review.md").write_text("\n".join(lines))
    print(f"{len(cards)} cards; text {len(review['text'])}; split {len(review['split'])}; "
          f"scope-only {len(review['scope_only'])}; barred {len(review['barred'])}; bridged {review['bridged']}")


if __name__ == "__main__":
    main()
