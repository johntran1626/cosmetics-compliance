"""Parse China's banned raw materials list (STSC 2015 Table 1, as replaced by NMPA 2021 No.74)
and the entries added or revised by later NMPA notices, into rule cards.

Usage: python3 -I scripts/ingest_china_stsc_banned.py data/sources/china \
           data/rules/china/stsc-table-1.json data/rules/china/stsc-table-1-review.md

Source text: banned-2021-74-att2.txt (macOS textutil of the official .doc). Each entry is
"<serial><Chinese name>" followed by the English name with CAS numbers. The serial runs
straight into the Chinese name, so entries are found sequentially: entry n starts on the
line that begins with "n" followed by Chinese text (or is exactly "n").
"""

import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

SOURCE_URL = "https://www.nmpa.gov.cn/directory/web/nmpa/images/1622194813433069540.doc"
CJK = re.compile(r"[一-鿿]")
CONDITION_EN = re.compile(
    r"\s*[,(;]?\s*\b(when|except|with the exception|unless|other than|if|provided|in concentrations?)\b", re.I)
CONDITION_CN = re.compile(r"除外|以外|含量大于|含量超过|作为.{0,8}时|用于")
INCLUDING = re.compile(r",?\s*including but not limited to\s*", re.I)

# Entries added or revised after 2021 No.74. Each quotes its notice attachment verbatim
# (checked by a test against the saved source text) and records when it takes effect.
AMENDMENTS = [
    {"n": 1285, "cn": "本维莫德", "en": "", "notice": "NMPA 2023 No.41", "effective": "2023-08-22",
     "file": "amendments/2023-41-att1.txt", "quote": "本维莫德"},
    {"n": 1286, "cn": "比马前列素", "en": "", "notice": "NMPA 2024 No.12", "effective": "2024-03-18",
     "file": "amendments/2024-12-att1.txt", "quote": "比马前列素"},
    {"n": 1287, "cn": "拉坦前列素", "en": "", "notice": "NMPA 2024 No.12", "effective": "2024-03-18",
     "file": "amendments/2024-12-att1.txt", "quote": "拉坦前列素"},
    {"n": 1288, "cn": "他氟前列素", "en": "", "notice": "NMPA 2024 No.12", "effective": "2024-03-18",
     "file": "amendments/2024-12-att1.txt", "quote": "他氟前列素"},
    {"n": 1289, "cn": "他氟乙酰胺", "en": "", "notice": "NMPA 2024 No.12", "effective": "2024-03-18",
     "file": "amendments/2024-12-att1.txt", "quote": "他氟乙酰胺"},
    {"n": 1290, "cn": "曲伏前列素", "en": "", "notice": "NMPA 2024 No.12", "effective": "2024-03-18",
     "file": "amendments/2024-12-att1.txt", "quote": "曲伏前列素"},
    {"n": 1291, "cn": "4-甲基苄亚基樟脑",
     "en": "3-(4'-Methylbenzylidene)-camphor (INCI: 4-Methylbenzylidene Camphor) (CAS No.36861-47-9/ CAS No.38102-62-4)",
     "notice": "NMPA 2026 No.6", "effective": "2027-01-01", "file": "amendments/2026-6-att4.txt", "quote": "1291",
     "note": "Replaces its listing as permitted UV filter (STSC Table 5 #2) from the effective date."},
    {"n": 1292, "cn": "6-氨基间甲酚", "en": "6-Amino-m-cresol (INCI) (CAS No.2835-98-5)",
     "notice": "NMPA 2026 No.6", "effective": "2027-01-01", "file": "amendments/2026-6-att5.txt", "quote": "1292",
     "note": "Replaces its listing as permitted hair dye (STSC Table 7 #34) from the effective date."},
    {"n": 1293, "cn": "丁苯基甲基丙醛",
     "en": "2-(4-tert-Butylbenzyl) propionaldehyde (INCI: Butylphenyl methylpropional) (CAS No. 80-54-6)",
     "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att6.txt", "quote": "1293"},
    {"n": 1294, "cn": "环四聚二甲基硅氧烷",
     "en": "Octamethylcyclotetrasiloxane (INCI: Cyclotetrasiloxane) (CAS No. 556-67-2)",
     "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att7.txt", "quote": "1294",
     "note": "Table 1 note (4): if technically unavoidable as an impurity, it must be below 0.1% (w/w)."},
    {"n": 1295, "cn": "全氟辛基磺酸及其盐类", "en": "Perfluorooctane sulfonic acid (CAS No. 1763-23-1) and its salts",
     "notice": "NMPA 2026 No.6", "effective": "2027-01-01", "file": "amendments/2026-6-att8.txt", "quote": "1295"},
    {"n": 1296, "cn": "全氟辛酸及其盐类", "en": "Perfluorooctanoic acid (CAS No. 335-67-1) and its salts",
     "notice": "NMPA 2026 No.6", "effective": "2027-01-01", "file": "amendments/2026-6-att9.txt", "quote": "1296"},
    {"n": 1297, "cn": "吡硫鎓锌", "en": "Pyrithione zinc (INN); Zinc pyrithione (INCI) (CAS No. 13463-41-7)",
     "notice": "NMPA 2026 No.6", "effective": "2028-01-01", "file": "amendments/2026-6-att10.txt", "quote": "1297",
     "note": "Replaces its listings as restricted substance (Table 3 #21) and preservative (Table 4 #51) from the effective date."},
    {"n": 1298, "cn": "丁基乙酰氨基丙酸乙酯", "en": "Ethyl Butylacetylaminopropionate (INCI) (CAS No.52304-36-6)",
     "notice": "NMPA 2026 No.113", "effective": "2028-12-01", "file": "amendments/2026-113-att2.txt", "quote": "1298"},
]
# Revised entries: the new text replaces the 2021 entry.
REVISIONS = {
    888: {"cn": "汞及其化合物", "en": "Mercury (CAS No. 7439-97-6) and its compounds",
          "notice": "NMPA 2026 No.48", "effective": "2026-07-01", "file": "amendments/2026-48-att4.txt",
          "quote": "Mercury（CAS No. 7439-97-6） and its compounds",
          "note": "Harmful-substance limit for mercury: 1 mg/kg. The former exception for mercury preservatives "
                  "(Table 4 #43, #47) was removed by the same notice."},
}
# Category entries with no label name to match (tissues of bovine/ovine origin; vaccines,
# toxins and serums). Kept as cards for completeness; the registry's notCovered says so.
NO_MATCH = {883, 1247}
# Table 1 notes that attach to specific entries.
ENTRY_NOTES = {
    "苯": "Table 1 note (3) (NMPA 2023 No.41): if technically unavoidable as an impurity, benzene must not exceed 2 mg/kg.",
}



# Words that start a qualifier, not a name ("..., its salts and derivatives").
_QUALIFIER = re.compile(r"^(its|their|and its|and their|and salts|salts|with|except|or)\b", re.I)


def short_english_names(quotes):
    """English names printed in a card's own quote, for cards whose name is otherwise Chinese only
    (user decision 2026-12-21). The quote prints each name followed by "（CAS No. ...）", "（INN）",
    "（ISO）" or "（EC No. ...）"; the plain text between those markers is a name. Names containing
    full-width brackets (long systematic names no label prints that way) and mixture descriptions
    are skipped."""
    names = set()
    for q in quotes:
        if not re.search(r"[A-Za-z]{4}", q) or q.startswith("A mixture") or q.startswith("A 2:1"):
            continue
        pieces = re.split(r"（[^（）]*(?:CAS|INN|ISO|EC No)[^（）]*）", q)
        # Names printed back to back with only a comma ("...phthalate,di-n-Pentyl phthalate").
        for piece in [x for p in pieces for x in re.split(r",(?=[A-Za-z]{2})", p)]:
            name = re.sub(r"^[\s,]+|[\s,]+$", "", piece)
            name = re.sub(r"^and\s+", "", name)
            name = re.split(r",\s*(?:its|their)\b", name)[0].strip()
            if (4 <= len(name) <= 50 and re.search(r"[A-Za-z]{4}", name) and "（" not in name and "）" not in name
                    and not _QUALIFIER.match(name)):
                names.add(name)
    return names

def nfkc(s):
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s)).strip()


def parse_entries(text):
    lines = [l.strip() for l in text.replace("\x07", "\n").replace("\x0c", "\n").split("\n")]
    recs, exp = [], 1
    for t in lines:
        if not t or t.startswith("——"):
            continue
        if t.startswith("注（"):
            break
        k = str(exp)
        if t == k or (t.startswith(k) and CJK.search(t[len(k):])):
            recs.append({"n": exp, "lines": [t[len(k):].strip()]})
            exp += 1
        elif recs:
            recs[-1]["lines"].append(t)
    for r in recs:
        body = " ".join(x for x in r["lines"] if x)
        last = max((i for i, c in enumerate(body) if CJK.match(c)), default=-1)
        cn, en = body[: last + 1], body[last + 1:]
        while en[:1] in ("）", ")", "]", "。", "，", "；", "：", "、"):
            cn, en = cn + en[0], en[1:]
        r["cn"], r["en"] = re.sub(r"\s+", " ", cn).strip(), nfkc(en)
    return recs


def strip_cas(s):
    return re.sub(r"\s*\(\s*CAS\s*No\.?[^()]*\)", "", s).strip()


def split_condition(name):
    m = CONDITION_EN.search(name)
    if not m or m.start() < 3:
        return name, False
    return name[: m.start()].strip(" ,;("), True


def en_aliases(en):
    """Label names from the English entry. Conditional entries match on the name before the condition."""
    e = strip_cas(en)
    names = set(m.strip() for m in re.findall(r"\(INCI:\s*([^()]+)\)", e))
    e = re.sub(r"\s*\((INN|INCI|ISO|IUPAC|BAN|USAN|INN/INCI)\)", "", e)
    e = re.sub(r"\s*\(INCI:\s*[^()]+\)", "", e)
    base, _ = split_condition(e)
    head, examples = base, []
    if INCLUDING.search(base):
        head, tail = INCLUDING.split(base, maxsplit=1)
        tail = re.sub(r"\s*and (its|their) (salts|esters)", "", tail)
        examples = [x.strip() for x in re.split(r",\s*|\s+and\s+|\s+etc\.?", tail) if x.strip()]
        names.update(x for x in examples if len(x) > 3 and not re.search(r"^(and|or)\b", x))
        return sorted(n for n in names if len(n) > 2), head.strip()
    for part in re.split(r";\s*", base):
        part = re.sub(r"\s+and (its|their) (salts|esters|compounds)( and (salts|esters))?$", "", part.strip()).strip(" ,")
        if not part or re.search(r"\b(mixture|reaction mass)\b", part, re.I):
            continue
        names.add(part)
        m = re.match(r"^(.*?)\s+\(([^()]+)\)\s*$", part)
        if m:
            names.add(m.group(1).strip())
            inner = m.group(2).strip()
            if len(inner) > 3 and not re.fullmatch(r"[\d\s,.\-]+", inner):
                for x in re.split(r",\s*", inner):
                    if len(x) > 3:
                        names.add(x.strip())
    return sorted(n for n in names if len(n) > 2), None


def cn_aliases(cn):
    if "包括但不限于" in cn:  # group entry: the named examples are the label names
        tail = cn.split("包括但不限于", 1)[1]
        parts = [re.sub(r"(及其盐类)?等?$", "", x.strip()) for x in re.split(r"[、，,]", tail)]
        return sorted(x for x in parts if len(x) > 1)
    names = {cn}
    base = re.sub(r"[（(][^（）()]*除外[）)]", "", cn).strip()
    names.add(base)
    for suffix in ("及其盐类和酯类", "及其盐类", "及其酯类", "及其盐", "和酯类"):
        if base.endswith(suffix):
            names.add(base[: -len(suffix)])
    m = re.match(r"^(.*?)[（(]([^（）()]+)[）)]$", base)
    if m:
        names.update({m.group(1), *re.split(r"[,，、]\s*", m.group(2))})
    return sorted(n.strip() for n in names if len(n.strip()) > 1)


def squash(s):
    """Matching form for checking a name against its source text (as the rule contract does):
    NFKC, lower case, no hyphens or whitespace."""
    s = unicodedata.normalize("NFKC", s).lower().replace("’", "'")
    return re.sub(r"[\s\-‐-―−]+", "", s)


DROPPED = []  # (n, name): derived names whose wording is not in the entry's source text


def build_card(n, cn, en, extra=None, source_text=None, quotes=None):
    extra = extra or {}
    aliases_en, group_head = en_aliases(en) if en else ([], None)
    _, cond_en = split_condition(strip_cas(en)) if en else (None, False)
    conditional = cond_en or bool(CONDITION_CN.search(cn))
    names = aliases_en + cn_aliases(cn)
    if n in NO_MATCH:
        names = [strip_cas(en).split(":")[0].split("(")[0].strip()]
    if source_text is not None:
        # Names are label names only if the entry prints them. Removing a CAS or (INN) tag from
        # the middle of an entry can join words into a phrase the source never prints
        # ("Atropine, its salts and derivatives"); such phrases are dropped, not kept.
        src = squash(source_text)
        kept = [x for x in names if squash(x) in src]
        DROPPED.extend((n, x) for x in names if x not in kept)
        if names and names[0] not in kept and cn in kept:
            kept.remove(cn)
            kept.insert(0, cn)  # the entry's own Chinese name replaces a dropped first name
        names = kept
    target = names[0] if names else cn
    label = en or cn
    parts = [f"{label} must not be used in cosmetics in China (STSC 2015 Table 1 #{n}; Chinese name: {cn})."]
    if n in NO_MATCH:
        parts.append("Category entry with no label name to match; check sourcing by hand.")
    if group_head:
        parts.append("The entry is a group 'including but not limited to' the named examples; other members of the group are banned too.")
    if extra.get("notice"):
        parts.append(f"Added or revised by {extra['notice']}, in force from {extra['effective']}.")
    if extra.get("note"):
        parts.append(extra["note"])
    if cn in ENTRY_NOTES:
        parts.append(ENTRY_NOTES[cn])
    card = {
        "id": f"cn-stsc-1-{n}",
        "markets": ["CN_NMPA"],
        "kind": "INGREDIENT",
        "target": target,
        "aliases": [a for a in dict.fromkeys(names) if a != target],
        "ruleStatus": "BANNED",
        "citation": f"China STSC 2015 Table 1/{n}",
        "text": " ".join(parts),
        "sourceUrl": SOURCE_URL,
        "lastVerified": date.today().isoformat(),
    }
    if conditional:
        card["condition"] = f"{cn} / {label}"
    if extra.get("effective"):
        card["effectiveDate"] = extra["effective"]
    if extra.get("quote"):
        card["text"] += f" Source file: data/sources/china/{extra['file']}."
    if quotes:
        card["sourceQuotes"] = list(dict.fromkeys(quotes))
    return card


def main(src_dir, out_path, review_path):
    src = Path(src_dir)
    recs = parse_entries((src / "banned-2021-74-att2.txt").read_text(encoding="utf-8"))
    cards, problems = [], []
    for r in recs:
        if not r["en"] or not re.search(r"[A-Za-z]{3}", r["en"]) or not r["cn"]:
            problems.append(f"{r['n']}: could not split Chinese/English")
        rev = REVISIONS.get(r["n"])
        if rev:
            text = (src / rev["file"]).read_text(encoding="utf-8")
            if rev["quote"] not in text:
                raise SystemExit(f"quote for revision {r['n']} not found in {rev['file']}")
            cards.append(build_card(r["n"], rev["cn"], nfkc(rev["en"]), rev, text,
                                    [rev["quote"]] + [x for x in [rev["cn"]] if x in text]))
        else:
            # Quotes: the entry's own lines (Chinese name, English name with CAS) as printed.
            cards.append(build_card(r["n"], r["cn"], r["en"], None, "\n".join(r["lines"]),
                                    [x for x in r["lines"] if x]))
    for a in AMENDMENTS:
        text = (src / a["file"]).read_text(encoding="utf-8")
        if a["quote"] not in text:
            raise SystemExit(f"quote for {a['n']} not found in {a['file']}")
        cards.append(build_card(a["n"], a["cn"], nfkc(a["en"]), a, text,
                                [a["quote"]] + [x for x in [a["cn"]] if x in text]))

    ns = [c["citation"].rsplit("/", 1)[1] for c in cards]
    assert ns == [str(i) for i in range(1, len(cards) + 1)], "serials must run 1..N without gaps"
    conditional = [c for c in cards if "condition" in c]
    groups = [c for c in cards if "including but not limited to" in c["text"] or "named examples" in c["text"]]
    for c in cards:
        if not re.search(r"[A-Za-z]{3}", c["target"] + " ".join(c["aliases"])):
            c["aliases"] = sorted(set(c["aliases"]) | short_english_names(c["sourceQuotes"]), key=lambda x: (x.lower(), x))
    no_en = [c["citation"] for c in cards if not re.search(r"[A-Za-z]", c["target"] + "".join(c["aliases"]))]
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=1)
    with open(review_path, "w", encoding="utf-8") as f:
        f.write("# China STSC Table 1 (banned raw materials) parse report\n\n")
        f.write(f"- Cards: {len(cards)} (#1–{len(recs)} from NMPA 2021 No.74; #{len(recs) + 1}–{len(cards)} from later notices)\n")
        f.write(f"- Revised entries: {', '.join(f'#{k} ({v['notice']})' for k, v in REVISIONS.items())}\n")
        f.write(f"- Not yet in force (WARN with start date): "
                f"{', '.join(c['citation'] + ' from ' + c['effectiveDate'] for c in cards if c.get('effectiveDate', '') > date.today().isoformat())}\n")
        f.write(f"- Group entries (named examples are aliases): {len(groups)}\n")
        f.write(f"- Entries with Chinese names only (no English label name to match): {', '.join(no_en) or 'none'}\n")
        f.write(f"- Parse problems: {'; '.join(problems) or 'none'}\n")
        f.write(f"- Derived names dropped because the entry does not print them ({len(DROPPED)}): "
                f"{'; '.join(f'#{k} {v}' for k, v in DROPPED) or 'none'}\n\n")
        f.write(f"## Conditional entries ({len(conditional)}): WARN with the full entry\n\n")
        f.writelines(f"- {c['citation']}: {c['condition'][:200]}\n" for c in conditional)
    print(f"{len(cards)} cards, {len(conditional)} conditional, {len(groups)} groups, {len(problems)} problems")


if __name__ == "__main__":
    main(*sys.argv[1:4])
