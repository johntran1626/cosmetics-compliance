"""Parse the Inventory of Existing Cosmetic Ingredients in China (IECIC 2021) into rule cards.

Source: NMPA Announcement 2021 No.62, attachment (xlsx).
Usage: python3 -I scripts/ingest_china_iecic.py data/sources/china/iecic-2021.xlsx \
           data/rules/china/iecic.json data/rules/china/iecic-review.md

Columns: A serial, B standard Chinese name, C INCI / English name, D max historical use in
rinse-off products (%), E max historical use in leave-on products (%), F remarks.
A row with no serial is a second name for the previous serial (the source's note 7);
"曾用名" in the remarks marks a former name. Each serial becomes one ALLOWED card for CN_NMPA:
being listed is what lets an ingredient pass China's positive-list check. Bans and limits come
from the STSC cards, which outrank a listing because the verdict takes the worst finding.
"""

import json
import re
import sys
import zipfile
from datetime import date

SOURCE_URL = "https://www.nmpa.gov.cn/directory/web/nmpa/images/1619771157857007835.xlsx"
CELL_RE = re.compile(r"<c ([^>]*?)(?:/>|>(.*?)</c>)", re.S)
REF_RE = re.compile(r'r="([A-Z]+)\d+"')


def read_rows(path):
    z = zipfile.ZipFile(path)
    strings = [
        re.sub(r"<[^>]+>", "", s).replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        for s in re.findall(r"<si>(.*?)</si>", z.read("xl/sharedStrings.xml").decode(), re.S)
    ]
    sheet = z.read("xl/worksheets/sheet1.xml").decode()
    for row in re.findall(r"<row[^>]*>(.*?)</row>", sheet, re.S):
        cells = {}
        for attrs, body in CELL_RE.findall(row):
            col = REF_RE.search(attrs)
            value = re.search(r"<v>(.*?)</v>", body or "")
            if not col or not value:
                continue
            text = strings[int(value.group(1))] if 't="s"' in attrs else value.group(1)
            text = text.replace("&#10;", " ").strip()
            if text:
                cells[col.group(1)] = text
        yield cells


def clean(name):
    return re.sub(r"\s+", " ", name.replace("*", "")).strip()


def main(xlsx, out_path, review_path):
    entries, current, orphans = [], None, []
    for cells in read_rows(xlsx):
        serial = cells.get("A", "")
        if serial.isdigit():
            current = {"serial": int(serial), "names": [], "rinse": cells.get("D"), "leave": cells.get("E"),
                       "notes": [], "category": False, "unclear": False}
            entries.append(current)
        elif current is None or not (cells.get("B") or cells.get("C")):
            continue
        cn, inci = cells.get("B", ""), cells.get("C", "")
        if not serial.isdigit() and "D" not in cells and "E" not in cells and "F" not in cells and not inci and not cn:
            orphans.append(cells)
            continue
        current["category"] |= cn.rstrip().endswith("*") and not cn.rstrip().endswith("**")
        current["unclear"] |= cn.rstrip().endswith("**")
        former = cells.get("F") == "曾用名"
        current["names"].append({"cn": clean(cn), "inci": clean(inci), "former": former,
                                 "cn_cell": cn, "inci_cell": inci})
        if cells.get("F") and not former:
            current["notes"].append(cells["F"])
        if not serial.isdigit():
            current["rinse"] = current["rinse"] or cells.get("D")
            current["leave"] = current["leave"] or cells.get("E")

    cards, no_name, serials = [], [], set()
    for e in entries:
        if e["serial"] in serials:
            no_name.append(f"{e['serial']} (duplicate)")
            continue
        serials.add(e["serial"])
        # "曾用名" marks a former Chinese name; the INCI name on that row stays valid.
        incis = [n["inci"] for n in e["names"] if n["inci"]]
        current_cn = [n["cn"] for n in e["names"] if n["cn"] and not n["former"]]
        former_cn = [n["cn"] for n in e["names"] if n["cn"] and n["former"]]
        all_names = incis + current_cn + former_cn
        if not all_names:
            no_name.append(str(e["serial"]))
            continue
        target = all_names[0]
        # Quotes: the source cells (as the spreadsheet holds them) of the target and the
        # standard Chinese name.
        cells = {}
        for n in e["names"]:
            for key in ("inci", "cn"):
                if n[key]:
                    cells.setdefault(n[key], n[key + "_cell"])
        quotes = list(dict.fromkeys(cells[x] for x in [target] + current_cn[:1]))
        aliases = list(dict.fromkeys(a for a in all_names if a.lower() != target.lower()))
        parts = [f"{target} is listed in the Inventory of Existing Cosmetic Ingredients in China (IECIC 2021, #{e['serial']})."]
        if current_cn and current_cn[0] != target:
            parts.append(f"Standard Chinese name: {current_cn[0]}.")
        if former_cn:
            parts.append(f"Former Chinese name (曾用名, not recommended on labels): {'; '.join(former_cn)}.")
        uses = [f"{label} {v}%" for label, v in (("rinse-off", e["rinse"]), ("leave-on", e["leave"]))
                if v and v != "/"]
        if uses:
            parts.append(f"Max historical use: {', '.join(uses)}.")
        if e["category"]:
            parts.append("This is a category name (*): label the specific ingredient; if it is not itself listed, proof of prior use in China is required.")
        if e["unclear"]:
            parts.append("Name is non-standard with unclear origin (**): use the standard specific name and keep proof of prior use in China.")
        if e["notes"]:
            parts.append(f"Remark in the source: {'; '.join(e['notes'])}.")
        cards.append({
            "id": f"cn-iecic-{e['serial']}",
            "markets": ["CN_NMPA"],
            "kind": "INGREDIENT",
            "target": target,
            "aliases": aliases,
            "ruleStatus": "ALLOWED",
            "citation": f"IECIC 2021/{e['serial']}",
            "text": " ".join(parts),
            "sourceUrl": SOURCE_URL,
            "lastVerified": date.today().isoformat(),
            "sourceQuotes": quotes,
        })

    expected = set(range(1, max(serials) + 1))
    gaps = sorted(expected - serials)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(cards, f, ensure_ascii=False, indent=0)
    with open(review_path, "w", encoding="utf-8") as f:
        f.write("# IECIC 2021 parse report\n\n")
        f.write(f"- Cards: {len(cards)} (serials 1–{max(serials)})\n")
        f.write(f"- Serial numbers absent from the source sheet itself (not a parse loss): {', '.join(map(str, gaps)) or 'none'}\n")
        f.write(f"- Entries without a name: {', '.join(no_name) or 'none'}\n")
        f.write(f"- Entries with a second name row: {sum(len(e['names']) > 1 for e in entries)}\n")
        f.write(f"- Category names (*): {sum(e['category'] for e in entries)}; unclear names (**): {sum(e['unclear'] for e in entries)}\n")
        f.write(f"- Remarks: {sum(bool(e['notes']) for e in entries)} entries, e.g. "
                f"{'; '.join(sorted({n for e in entries for n in e['notes']})[:8])}\n")
        f.write(f"- Skipped rows: {len(orphans)}\n")
        f.write("- Quotes: each card quotes the spreadsheet cells of its target name and its standard Chinese name, as the cells hold them.\n")
    print(f"{len(cards)} cards, gaps {gaps[:10]}, no name {no_name[:10]}")


if __name__ == "__main__":
    main(*sys.argv[1:4])
