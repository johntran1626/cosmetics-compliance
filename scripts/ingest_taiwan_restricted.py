#!/usr/bin/env python3
"""Build Taiwan (TW_TFDA) restricted-ingredient rule cards (化粧品成分使用限制表).

Sources (data/sources/taiwan/):
  restricted-2024.pdf   version in force: MOHW notice 衛授食字第1131602014號 (2024-05-30,
                        in force 2024-07-01), entries 1–186.
  restricted-2025.pdf   amendment 衛授食字第1141616549號 (2025-11-06, in force 2027-10-01),
                        entries 1–219. Products made or imported before 2027-10-01 may be sold
                        until their labelled expiry date.

Columns: 編號 / 成分名 / INCI 名 / CAS No. / 產品類型/使用範圍 / 限量標準 / 限制規定 / 應刊載之注意事項.

Rules (see data/rules/taiwan/restricted-review.md):
  * Entries marked 註 (preservative use follows the preservative table) stay as text until
    that table is loaded.
  * Every entry is RESTRICTED. Limits are structured only when each product-type group maps to
    the app's categories and has exactly one percentage; otherwise the card keeps the official
    text and gives WARN.
  * "其他產品" (other products) is the fallback limit; "立即沖洗"/"沖洗" products map to
    rinse-off, "非立即沖洗"/"非沖洗" to leave-on.
  * Names: 成分名 and INCI 名 as printed (both split on "/"), plus the CAS bridge to the ASEAN
    and China cards, as for the prohibited list. Words broken across lines keep a hyphen in
    the PDF ("hydroxyben-zene"); both spellings are kept as aliases.
  * 2025 amendment: an entry whose limits or conditions change, or that is new, gets a card
    effective 2027-10-01 (WARN until then); the 2024 card it replaces is superseded that day.
    Unchanged entries keep one card with the 2024 citation.

Run: python3 -I scripts/ingest_taiwan_restricted.py
"""
import json
import pathlib
import re
import sys
import unicodedata

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from taiwan_pdf_tables import (  # noqa: E402
    BRIDGE_SOURCES, TAIWAN_SOURCES, SourceNames, limit_quotes, printed_aliases, raw_flat, read_rows,
)
from ingest_taiwan_prohibited import bridged, cas_bridge, GENERIC, NOT_A_NAME  # noqa: E402

SRC = ROOT / "data/sources/taiwan"
OUT = ROOT / "data/rules/taiwan"
CITE = "Taiwan TFDA Restricted List"
CITE_2025 = "Taiwan TFDA Restricted List (2027)"
URL_2024 = "https://cosmeticregulation.fda.gov.tw/rules_info.php?ms=ZXFfSUQ9MzQ0"
URL_2025 = "https://cosmeticregulation.fda.gov.tw/rules_info.php?ms=ZXFfSUQ9Mzc5"
IN_FORCE_2025 = "2027-10-01"
VERIFIED = "2026-12-18"
CAS_RE = re.compile(r"\b\d{2,7}-\d{2}-\d\b")
DYES = ["HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"]
WAVING = ["HAIR_WAVING_STRAIGHTENING"]
HAIR = ["HAIR_CARE"]
FACE = ["SKIN_CARE", "MAKEUP"]
ORAL = ["ORAL_HYGIENE"]
NAIL = ["NAIL_PRODUCT", "ARTIFICIAL_NAIL_SYSTEM"]
DEO = ["DEODORANT_ANTIPERSPIRANT"]
PRESERVATIVE_NOTE = ("Footnote 註: when used as a preservative, the preservative table "
                     "(化粧品防腐劑成分名稱及使用限制表) applies instead.")


def nfkc(s: str) -> str:
    # \uf061 / \uf062 are alpha / beta in the PDF's Symbol font.
    s = (s or "").replace("\uf061", "α").replace("\uf062", "β")
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s)).strip()


def tight(s: str) -> str:
    return re.sub(r"\s+", "", nfkc(s))


def product_scope(text: str):
    """One product-type group -> (categories or [] for any, product type, otherwise) or None.
    Order matters: the more specific wording is tested first."""
    t = tight(text)
    rinse = None
    if re.search(r"非(立即)?沖洗", t):
        rinse = "LEAVE_ON"
    elif re.search(r"(立即)?沖洗", t):
        rinse = "RINSE_OFF"
    body = re.sub(r"非?(立即)?沖洗之?", "", t)
    table = [
        (r"^其他產品$", ([], None, True)),
        (r"^非氧化性染髮產品$", (["HAIR_DYE_NON_OXIDATIVE"], None, False)),
        (r"^氧化性染髮產品$", (["HAIR_DYE_OXIDATIVE"], None, False)),
        (r"^染髮、燙髮產品$", (DYES + WAVING, None, False)),
        (r"^染髮產品$", (DYES, None, False)),
        (r"^脫色、脫染產品$", (DYES, None, False)),
        (r"^燙髮產品(二劑)?$", (WAVING, None, False)),
        (r"^髮類產品$", (HAIR + DYES + WAVING, None, False)),
        (r"^髮用產品$", (HAIR, None, False)),
        (r"^髮用乳\(液\)及洗髮產品$", (HAIR, None, False)),
        (r"^抗頭皮屑洗髮產品$", (HAIR, "RINSE_OFF", False)),
        (r"^臉部產品$", (FACE, None, False)),
        (r"^臉部及手部產品$", (FACE, None, False)),
        (r"^眼部化粧品$", (["EYE_PRODUCT"], None, False)),
        (r"^指甲用產品$", (NAIL, None, False)),
        (r"^指甲角質劑$", (["NAIL_PRODUCT"], None, False)),
        (r"^(口腔製劑|非藥用牙膏及漱口水|非藥用牙膏|居家使用之牙齒美白劑及牙膏)$", (ORAL, None, False)),
        (r"^(止汗制臭產品|抗菌制臭產品|止汗劑及制臭劑)$", (DEO, None, False)),
        (r"^產品$", ([], None, False)),  # "立即沖洗產品": any rinse-off product
        (r"^產品\(口腔製劑除外\)$", ([], None, False)),
    ]
    for pat, (cats, pt, other) in table:
        if re.match(pat, body):
            return cats, rinse or pt, other
    return None


def labelled(text: str):
    """'(a)X(b)Y' -> [('a','X'),('b','Y')]; unlabelled text -> [(None, text)]."""
    t = nfkc(text)
    parts = re.split(r"\(([a-z]\d?)\)", t)
    if len(parts) == 1:
        return [(None, t)] if t else []
    return [(parts[i], parts[i + 1].strip()) for i in range(1, len(parts) - 1, 2)]


PCT = re.compile(r"(\d+(?:\.\d+)?)\s*%")


def structure(types: str, limits: str):
    """-> dict(fields, limits, productTypes, excludedFields) or None (keep as text)."""
    tsegs = labelled(types)
    lsegs = labelled(limits)
    if any(lab and len(lab) > 1 for lab, _ in lsegs):  # (a1)/(a2): professional-use variants
        return None
    lim_by = {}
    if not lsegs:
        return None
    if len(lsegs) == 1 and lsegs[0][0] is None:
        pcts = PCT.findall(lsegs[0][1])
        if len(tsegs) > 1 and len(pcts) == len(tsegs):  # "10% 5%" against (a)(b)
            lim_by = {lab: float(p) for (lab, _), p in zip(tsegs, pcts)}
        elif len(pcts) == 1:
            lim_by = {lab: float(pcts[0]) for lab, _ in (tsegs or [(None, "")])}
        else:
            return None
    else:
        for lab, txt in lsegs:
            pcts = PCT.findall(txt)
            if len(pcts) != 1:
                return None
            lim_by[lab] = float(pcts[0])
        if {lab for lab, _ in tsegs} != set(lim_by):
            return None
    if not tsegs:
        if set(lim_by) != {None}:
            return None
        return {"fields": [], "limits": [{"maxPct": lim_by[None]}], "productTypes": [], "excludedFields": [],
                "_rinse_only": False}
    scopes = []
    for lab, txt in tsegs:
        sc = product_scope(txt)
        if sc is None or lab not in lim_by:
            return None
        scopes.append((sc, lim_by[lab], txt))
    out_limits, fields, any_cat = [], set(), False
    # "(口腔製劑除外)" bars oral products unless another group of the entry allows them.
    oral_allowed = any("ORAL_HYGIENE" in cats for (cats, _, _), _, _ in scopes)
    excluded = ORAL if any("口腔製劑除外" in tight(t) for _, _, t in scopes) and not oral_allowed else []
    single = len(scopes) == 1
    for (cats, pt, other), pct, _ in scopes:
        if other or not cats:
            any_cat = True
        fields.update(cats)
        if single or not cats or other:
            lim = {"maxPct": pct}
            if pt:
                lim["appliesTo"] = pt
            if other:
                lim["otherwise"] = True
            out_limits.append(lim)
        else:
            for c in cats:
                lim = {"maxPct": pct, "whenCategory": c}
                if pt:
                    lim["appliesTo"] = pt
                out_limits.append(lim)
    # Two limits for the same category and product type cannot be told apart: keep as text.
    keys = [(l.get("whenCategory"), l.get("appliesTo"), l.get("otherwise")) for l in out_limits]
    if len(keys) != len(set(keys)):
        return None
    pts = {l.get("appliesTo") for l in out_limits}
    return {
        "fields": [] if any_cat else sorted(fields),
        "limits": out_limits,
        "productTypes": [],
        "excludedFields": excluded,
        "_rinse_only": pts == {"RINSE_OFF"},
    }


# Cells that list several INCI names without "/".
MULTI_INCI = {
    "Retinol Retinyl Acetate Retinyl Palmitate": ["Retinol", "Retinyl Acetate", "Retinyl Palmitate"],
}


def split_names(cell: str):
    cell = nfkc(cell)
    if cell in MULTI_INCI:
        return MULTI_INCI[cell]
    if cell in ("", "-", "‐", "˗"):
        return []
    return [p.strip(" ;,") for p in re.split(r"\s*/\s*", cell) if p.strip(" ;,")]


def joined(name: str) -> str:
    """Undo line breaks inside words: "hydroxyben-zene" -> "hydroxybenzene",
    "Toluene-2,5- diamine" -> "Toluene-2,5-diamine"."""
    name = re.sub(r"(?<=\w)- (?=\w)(?!and\b|or\b)", "-", name)
    return re.sub(r"(?<=[a-z]{2})-(?=[a-z]{2})", "", name)


def variants(name: str):
    """A word broken across lines keeps its hyphen in the PDF: keep both spellings."""
    return {name, joined(name)}


def read(year):
    rows, _ = read_rows(str(SRC / f"restricted-{year}.pdf"))
    out = []
    for r in rows:
        col = {k: " ".join(c.get(k, "") for c in r["cells"] if c.get(k)).strip() for k in range(8)}
        if r["n"] == max(x["n"] for x in rows):
            # The table's "※" footnotes share the last row's bands.
            bands = [c for c in r["cells"] if not c.get(0, "").startswith("※")]
            col = {k: " ".join(c.get(k, "") for c in bands if c.get(k)).strip() for k in range(8)}
        keep = [i for i, c in enumerate(r["cells"]) if not c.get(0, "").startswith("※")]
        out.append({"n": r["n"], "col": col, "bands": [r["cells"][i] for i in keep],
                     "lines": [r["lines"][i] for i in keep]})
    join_merged(out)
    return out


def join_merged(entries):
    """A condition cell merged across rows (e.g. the fluoride group's total-fluorine rule) is
    split between those rows by the reader: give the whole text to every row of the group.
    A group is a run of rows with the same use and limit whose first condition is cut off."""
    i = 0
    while i < len(entries):
        j = i + 1
        same = lambda a, b: tight(a["col"][4]) == tight(b["col"][4]) and tight(a["col"][5]) == tight(b["col"][5])
        while j < len(entries) and same(entries[i], entries[j]):
            j += 1
        for k in (6, 7):
            first = entries[i]["col"][k]
            if j - i > 1 and first and not re.search(r"[。)）]$", first.strip()):
                parts = []
                for e in entries[i:j]:
                    if e["col"][k] and e["col"][k] not in parts:
                        parts.append(e["col"][k])
                whole = "".join(parts)
                for e in entries[i:j]:
                    e["col"][k] = whole
        i = j


def name_key(e):
    return re.sub(r"[-‐‑–˗\s註]", "", nfkc(e["col"][1])).lower()


def entry_key(e):
    return frozenset(CAS_RE.findall(e["col"][3])) or name_key(e)


def fixed_inci(e):
    """The PDF drops a Greek letter that starts an INCI name ("-Arbutin")."""
    names = split_names(e["col"][2])
    zh = e["col"][1]
    fixed = []
    for nm in names:
        if nm[:1] in "-‐‑–˗":
            greek = "α" if "alpha" in zh.lower() else "β" if "beta" in zh.lower() else ""
            nm = (greek + "-" + nm[1:]) if greek else nm[1:]
        fixed.append(nm)
    return fixed


def build_card(e, year, bridge, review):
    n, col = e["n"], e["col"]
    inci = fixed_inci(e)
    chem = [x for x in split_names(re.sub(r"\s*註\s*", " ", col[1]))]
    if n_is_mixture(col):
        inci = [nfkc(col[2].split(" is a mixture")[0])]
    target_raw = inci[0] if inci else (chem[0] if chem else nfkc(col[1]))
    target = joined(target_raw)
    cas = sorted(set(CAS_RE.findall(col[3])))
    names = set()
    for nm in inci + chem:
        names |= variants(nm)
    group = bool(re.search(r"\b(its|their|and)\b.*\b(salts?|esters?|compounds)\b|\bsalts\b|\besters\b", col[1], re.I))
    extra = {x for x in bridged(bridge, cas, group) if not NOT_A_NAME.match(x) and not GENERIC.match(x)}
    if extra - names:
        review["bridged"] += 1
    aliases = sorted({x for x in names | extra if x.lower() != target.lower()}, key=lambda x: (x.lower(), x))
    # 註: as a preservative the preservative table applies, which is not loaded yet; a
    # structured scope here could fail a permitted preservative use, so keep the text.
    s = None if "註" in col[1] else structure(col[4], col[5])
    cite = f"{CITE}/{n}" if year == 2024 else f"{CITE_2025}/{n}"
    use = " ".join(x for x in [col[4] and f"產品類型/使用範圍: {nfkc(col[4])};", f"限量標準: {nfkc(col[5]) or '—'}"] if x)
    parts = [f"{target}{' (CAS ' + ', '.join(cas) + ')' if cas else ''} is restricted in cosmetics in Taiwan "
             f"({CITE if year == 2024 else CITE_2025} #{n}). {use}."]
    if col[6]:
        parts.append(f"限制規定 (conditions): {nfkc(col[6])}")
    if col[7]:
        parts.append(f"應刊載之注意事項 (required label warning): {nfkc(col[7])}")
    if "註" in col[1]:
        parts.append(PRESERVATIVE_NOTE)
    card = {
        "id": f"tw-restricted-{year}-{n}",
        "markets": ["TW_TFDA"],
        "kind": "INGREDIENT",
        "target": target,
        "aliases": aliases,
        "ruleStatus": "RESTRICTED",
        "citation": cite,
        "text": " ".join(parts),
        "sourceUrl": URL_2024 if year == 2024 else URL_2025,
        "lastVerified": VERIFIED,
        # Name cells only (limit cells put subscripts on their own line). A cell holding several
        # names in sub-rows (retinol and its esters) is quoted name by name.
        "sourceQuotes": [q for b in e["bands"] if b.get(1) for q in re.split(r"\s(?=\[\()", nfkc(b[1]))],
        "_entry": (year, e),
    }
    basis = [b for b in re.findall(r"以\s*([^計]+?)\s*計", nfkc(col[5])) if b]
    flat = lambda x: re.sub(r"[-\s]", "", x.lower())
    own = {flat(x) for x in [target, *names]}

    def same(b):
        """The basis is the ingredient itself (or its anhydrous form / solution)."""
        if b in ("無水物", "水溶液") or flat(b) in own:
            return True
        if b == "NH" and "ammonia" in own:  # "以 NH3 計", subscript on its own line
            return True
        salt = flat(b)
        if salt in ("sulfate", "sulphate") and re.search(r"sul(f|ph)ate$", target, re.I):
            return True  # a sulfate counted as the sulfate
        if salt in ("hydrochloride", "tetrahydrochloride") and re.search(r"(HCl|hydrochloride)$", target, re.I):
            return True
        return b == "free base" and not re.search(r"HCl|sulfate|sulphate|hydrochloride|acetate|salt", target, re.I)

    foreign = [b for b in basis if not same(b)]
    if s and foreign:
        # "以 X 計": the limit is counted as another moiety (fluorine, zinc, free base...); the
        # ingredient's own % cannot be compared with it. Keep the product scope only.
        pts = {l.get("appliesTo") for l in s["limits"]}
        s["productTypes"] = sorted(pts) if len(pts) == 1 and None not in pts else []
        s["limits"] = []
        review["scope_only"].append((year, n, target, ", ".join(sorted(set(foreign)))))
    if s:
        rinse_only = s.pop("_rinse_only")
        for k, v in s.items():
            if v:
                card[k] = v
        review["structured"] += 1
        if rinse_only and not s["fields"]:
            review["rinse_only"].append(n)
    else:
        review["text_only"].append((year, n, target, nfkc(col[4]), nfkc(col[5])))
    return card


def n_is_mixture(col):
    return " is a mixture" in col[2]


def split_photosensitizers(card, e):
    """The photosensitizing-dyes entry lists four INCI names with one limit each."""
    names = split_names(e["col"][2].replace(" Quaternium", "/Quaternium"))
    pcts = PCT.findall(e["col"][5])
    if len(names) != len(pcts):
        return [card]
    out = []
    for nm, p in zip(names, pcts):
        c = dict(card)
        c["id"] = f"{card['id']}-{re.sub(r'[^a-z0-9]+', '-', nm.lower()).strip('-')}"
        c["target"] = nm
        c["aliases"] = sorted(variants(nm) - {nm})
        c["limits"] = [{"maxPct": float(p)}]
        c["text"] = card["text"].replace(card["target"], nm, 1) + f" Limit for {nm}: {p}%."
        out.append(c)
    return out


def comparable(card):
    return (tuple(card.get("fields", [])), json.dumps(card.get("limits", []), sort_keys=True),
            tuple(card.get("excludedFields", [])))


def same_rule(a, b):
    """Same limits, product scope and conditions, ignoring wording changes the 2025 text made
    throughout ("立即沖洗" -> "沖洗") and line-wrap hyphens."""
    editorial = [("亞硝基化劑", "亞硝化劑"), ("亞硝基酸鹽", "亞硝酸鹽"), ("microgram", "μg"), ("孩童", "兒童")]

    def norm(s):
        s = re.sub(r"立即|-", "", tight(s))
        for a, b in editorial:
            s = s.replace(a, b)
        return s
    return all(norm(a["col"][k]) == norm(b["col"][k]) for k in (4, 5, 6))


def main():
    bridge = cas_bridge()
    old, new = read(2024), read(2025)
    assert [e["n"] for e in old] == list(range(1, 187)), "expected 2024 entries 1–186"
    assert [e["n"] for e in new] == list(range(1, 220)), "expected 2025 entries 1–219"
    review = {"bridged": 0, "structured": 0, "text_only": [], "rinse_only": [], "scope_only": [],
              "changed": [], "added": [], "removed": []}
    new_by = {}
    for e in new:
        new_by.setdefault(entry_key(e), []).append(e)
        if entry_key(e) != name_key(e):
            new_by.setdefault(name_key(e), []).append(e)
    cards, matched = [], set()
    for e in old:
        c = build_card(e, 2024, bridge, review)
        twins = new_by.get(entry_key(e), []) or new_by.get(name_key(e), [])
        twin = twins[0] if len(twins) == 1 else None
        group = split_photosensitizers(c, e) if "Photosensitizing" in e["col"][1] else [c]
        if twin is not None:
            matched.add(twin["n"])
        if twin is not None and same_rule(e, twin):
            cards.extend(group)
            continue
        for g in group:
            g["supersededOn"] = IN_FORCE_2025
        cards.extend(group)
        if twin is None:
            review["removed"].append((e["n"], c["target"]))
        else:
            nc = build_card(twin, 2025, bridge, review)
            ngroup = split_photosensitizers(nc, twin) if "Photosensitizing" in twin["col"][1] else [nc]
            for g in ngroup:
                g["effectiveDate"] = IN_FORCE_2025
            cards.extend(ngroup)
            review["changed"].append((e["n"], twin["n"], c["target"]))
    for e in new:
        if e["n"] in matched:
            continue
        nc = build_card(e, 2025, bridge, review)
        nc["effectiveDate"] = IN_FORCE_2025
        cards.append(nc)
        review["added"].append((e["n"], nc["target"]))
    OUT.mkdir(parents=True, exist_ok=True)
    colorant_overlap(cards, review)
    provenance(cards, review)
    (OUT / "restricted.json").write_text(json.dumps(cards, ensure_ascii=False, indent=2) + "\n")
    write_review(cards, review)
    print(f"{len(cards)} cards; structured {review['structured']}; text-only {len(review['text_only'])}; "
          f"changed {len(review['changed'])}; added {len(review['added'])}; removed {len(review['removed'])}; "
          f"bridged {review['bridged']}")


def provenance(cards, review):
    """Rule contract: add the limit cell that states each % to the quotes, and keep only the
    aliases printed in the saved sources (this list, or the ASEAN/China lists of the CAS bridge)."""
    index = SourceNames(TAIWAN_SOURCES + BRIDGE_SOURCES)
    review["dropped"], review["unquoted"] = [], []
    for c in cards:
        year, e = c.pop("_entry")
        pcts = sorted({lim["maxPct"] for lim in c.get("limits", [])})
        quotes, missing = limit_quotes(e["lines"], pcts, raw_flat(f"data/sources/taiwan/restricted-{year}.pdf"))
        c["sourceQuotes"] += [q for q in quotes if q not in c["sourceQuotes"]]
        review["unquoted"] += [(c["id"], p) for p in missing]
        printed_aliases(c, index, review["dropped"])


HAIR_DYES = {"HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"}


def colorant_overlap(cards, review):
    """A hair-dye entry whose substance is also on the colorant list (化粧品色素成分使用限制表):
    the restricted-list cap applies in hair dyes; outside them its use as a colorant follows the
    colorant list, so this card WARNs with its text instead of failing the product. Needs
    data/rules/taiwan/colorants.json (scripts/ingest_taiwan_colorants.py) to be built first."""
    review["colorant"] = []
    path = OUT / "colorants.json"
    if not path.exists():
        return
    by_name, by_ci = {}, {}
    for c in json.loads(path.read_text()):
        if c["ruleStatus"] == "BANNED":
            continue
        for x in [c["target"], *c["aliases"]]:
            by_name[x.lower()] = c["citation"]
        m = re.fullmatch(r"CI (\d{5})", c["target"])
        if m:
            by_ci[m.group(1)] = c["citation"]
    for c in cards:
        if not c.get("fields") or not set(c["fields"]) <= HAIR_DYES:
            continue
        names = [c["target"], *c.get("aliases", [])]
        hit = next((by_name[x.lower()] for x in names if x.lower() in by_name), None)
        if not hit:
            ci = {m for x in names for m in re.findall(r"\bCI\s*(\d{5})\b", x)}
            hit = next((by_ci[x] for x in sorted(ci) if x in by_ci), None)
        if not hit:
            continue
        fields = c.pop("fields")
        c["limits"] = [lim if lim.get("whenCategory") else dict(lim, whenCategory=f)
                       for lim in c.get("limits", []) for f in ([None] if lim.get("whenCategory") else sorted(fields))]
        c["text"] += (f" Also a permitted colorant ({hit}): outside hair dyes its use as a colorant follows "
                      "the colorant list.")
        review["colorant"].append((c["citation"], c["target"], hit))


def write_review(cards, review):
    lines = [
        "# Taiwan restricted list: review notes",
        "",
        f"Sources: {CITE} (2024-05-30, in force 2024-07-01, entries 1–186) and the amendment of 2025-11-06 "
        f"({CITE_2025}, in force {IN_FORCE_2025}, entries 1–219). {len(cards)} cards.",
        "",
        "Product types mapped to app categories: 氧化性染髮 → oxidative hair dye; 非氧化性染髮 → non-oxidative; "
        "染髮 → both hair dyes; 脫色、脫染 (bleaching, colour removal) → both hair dyes; 燙髮 → waving/straightening; "
        "髮類 → hair care, dyes and waving; 髮用 → hair care; 臉部 / 臉部及手部 → skin care and face makeup; "
        "指甲用 → nail products and artificial nails; 口腔製劑 / 牙膏 / 漱口水 / 牙齒美白 → oral hygiene; "
        "止汗制臭 / 抗菌制臭 → deodorants and antiperspirants; (非)立即沖洗 / (非)沖洗 → leave-on / rinse-off; "
        "其他產品 → fallback limit.",
        "",
        f"## Kept as text (WARN with the official text): {len(review['text_only'])}",
        "",
        *[f"- {y} #{n} {t}: {ty or '—'} | {li or '—'}" for y, n, t, ty, li in review["text_only"]],
        "",
        f"## Limit counted as another moiety (以 X 計): scope kept, no % check (WARN): {len(review['scope_only'])}",
        "",
        *[f"- {y} #{n} {t}: as {b}" for y, n, t, b in review["scope_only"]],
        "",
        f"## Hair-dye entries also on the colorant list: cap checked in hair dyes, WARN elsewhere "
        f"(colorant list governs colorant use): {len(review.get('colorant', []))}", "",
        *[f"- {cit} {t} ↔ {col}" for cit, t, col in review.get("colorant", [])], "",
        f"## Changed by the 2025 amendment (new card from {IN_FORCE_2025}): {len(review['changed'])}",
        "",
        *[f"- 2024 #{a} → 2025 #{b}: {t}" for a, b, t in review["changed"]],
        "",
        f"## Added by the 2025 amendment: {len(review['added'])}",
        "",
        *[f"- 2025 #{n}: {t}" for n, t in review["added"]],
        "",
        f"## Not in the 2025 list (2024 card ends {IN_FORCE_2025}): {len(review['removed'])}",
        "",
        *[f"- 2024 #{n}: {t}" for n, t in review["removed"]],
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
        "(data/sources/china/stsc-2015.pdf). Names the PDF reader or the bridged cards derived (rejoined "
        "line breaks, several names run together, spelling variants) are dropped:",
        f"Dropped: {len(review['dropped'])}",
        *[f"- {cid}: {name}" for cid, name in review["dropped"]],
        "",
    ]
    (OUT / "restricted-review.md").write_text("\n".join(lines))


if __name__ == "__main__":
    main()
