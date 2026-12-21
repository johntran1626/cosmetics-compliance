#!/usr/bin/env python3
"""
Parse Turkey's Cosmetic Products Regulation (Kozmetik Ürünler Yönetmeliği) Annexes II-VI into rule cards.

Usage:
  python3 -I scripts/ingest_turkey_annexes.py data/sources/turkey/kozmetik-urunler-yonetmeligi-ekleri-7.5.40405-Ek.docx \
      data/sources/eu/reg-1223-2009-consolidated-2026-05-18.xhtml data/rules/turkey data/decisions/items/turkey.json
Writes <out_dir>/annex-ii.json ... annex-vi.json, <out_dir>/review.md and the decision items file.

Source: the regulation of RG 8/5/2023 No. 32184 (Mükerrer), in force 8/11/2023, with its annexes as
amended by RG 5/3/2024 No. 32480 (in force on publication). mevzuat.gov.tr publishes the consolidated
annexes as one Word file (MevzuatMetin/yonetmelik/7.5.40405-Ek.docx), read by turkey_docx_tables.py.
The annexes follow EU Regulation 1223/2009 (Article 37) entry by entry, with the same reference
numbers; the text is in Turkish.

Readings. Turkey's entries are read the way the EU entries were approved (data/rules/eu/review.md),
by running the EU build (scripts/ingest_eu_annexes.py, imported, not changed) on the saved EU text
and reusing its structured reading for the same reference number, but only where the Turkish entry
is provably the same entry:
- the EU row was not changed by an EU amendment later than Turkey's 2024 update (consolidation
  markers M50-M54: Regulations 2024/858, 2024/996, 2025/877, 2026/78, 2026/909);
- the CAS numbers overlap (or neither entry has one);
- the same percentages (and ppm) are printed in the columns the limits are read from (III/V/VI:
  field and maximum concentration; IV: field and maximum concentration), and for Annex IV the
  Turkish field wording means the same as the EU's (rinse-off only / not in eye products / not on
  mucous membranes) and the same columns are empty.
Any other entry is read from its Turkish text only: Annex II bans (WARN when the entry states an
exception), Annex V/VI a single plain maximum % as a cap, Annex IV the field wording above; every
other condition is shown as text (WARN). Card text: an English frame with the Turkish conditions as
printed, under the markers the checker reads ("Other limitations:", "Label warnings:").

Names. Every Turkish name is used as printed (cell by cell, footnote numbers dropped). English
names come from the EU annexes by CAS bridge (DECISIONS.md "CAS bridge"): the EU entry with the same
reference number and overlapping CAS numbers (or neither has a CAS), else any EU entry with exactly
the same set of CAS numbers. Only names the rule contract finds in the saved Turkish or EU sources
are kept (with the EU contract's documented "(INN)"/"(ISO)" name forms).
Only the Python standard library is used.
"""
import collections
import html
import json
import os
import re
import subprocess
import sys
import unicodedata
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import eu_tables  # noqa: E402
import ingest_asean_annex_ii as A2  # noqa: E402
import ingest_eu_annexes as EU  # noqa: E402
import turkey_docx_tables as TD  # noqa: E402

SOURCE_URL = "https://www.mevzuat.gov.tr/mevzuat?MevzuatNo=40405&MevzuatTur=7&MevzuatTertip=5"
EFFECTIVE_DATE = "2024-03-05"
LAST_VERIFIED = "2026-12-18"
CREATED_AT = "2026-12-19T04:30:00.000Z"
CITE = "Turkey Cosmetics Regulation Annex"
EU_CITE = "EU 1223/2009 Annex"
TR_SOURCES = os.path.join(ROOT, "data/sources/turkey")
EU_LATER = {"M50", "M51", "M52", "M53", "M54"}
NCOLS = {"II": 4, "III": 9, "IV": 10, "V": 9, "VI": 9}
REF_RE = re.compile(r"^(\d+[a-z]?)\s*(?:\((Ek|Değişik|Mülga) satır:RG-5/3/2024-32480\))?$")
FOOTNOTE_RE = re.compile(r"(\s*\(\d{1,2}\))+\s*$")
CAS_RE = re.compile(r"\d{2,7}-\d{2}-\d")
NUM_RE = re.compile(r"%\s*(\d+(?:[.,]\d+)?)|(\d+(?:[.,]\d+)?)\s*(?:%|ppm|mg/kg)")
# Article 17(1): the colorant, preservative and UV-filter annexes are positive lists.
ARTICLE_17 = {
    "IV": "Ek IV’te listelenenler dışındaki boyar maddeler",
    "V": "Ek V’te listelenenler dışında kalan koruyucular",
    "VI": "Ek VI’da listelenenler dışında kalan UV filtreleri",
}
# Annex II: wording that states an exception or a condition of the ban.
TR_CONDITION_RE = re.compile(r"(?i)hariç|haricinde|haricindeki|dışında|dışındaki|kullanıldığında|istisna|içerirse|içeriyorsa|kaydıyla|olması koşuluyla|durumunda|düzenlenmemişse|\bise\b")
# Annex III rows where Word prints one column as two cells: merge cell k and k+1 (checked every run).
III_SPLIT_CELL = {"250": 2, "270": 2, "298": 7, "305": 7}
# Annex IV field wording (column g) -> the EU reading it equals.
IV_FIELD = {
    "durulananürünler": "rinse-off products",
    "gözürünlerindekullanılmamalıdır": "not to be used in eye products",
    "mukozmembranauygulananürünlerdekullanılmamalıdır": "not to be used in products applied on mucous membranes",
}
IV_EXCLUDED = {
    "not to be used in eye products": ["EYE_PRODUCT"],
    "not to be used in products applied on mucous membranes": ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"],
}
# Annex IV entries whose printed field wording is incomplete, read as decided on the decisions page.
IV_DECIDED_FIELD = {
    # Prints only "uygulanan ürünlerde kullanılmamalıdır"; "Mukoz membrana" is missing (approved 2026-12-20).
    "59": ("not to be used in products applied on mucous membranes", "tr-q-iv-59-mucous-wording"),
}
KIND = {"V": "preservative", "VI": "UV filter"}


# ---------------------------------------------------------------- the contract's view of the sources

def contract_norm(text):
    """Same normalisation as norm() in src/lib/evals/contract/source-text.ts."""
    t = unicodedata.normalize("NFKC", text).lower()
    t = re.sub("[‘’ʼ′]", "'", t)
    t = re.sub("[“”″]", '"', t)
    t = re.sub("[-‐‑‒–—―−]", "", t)
    t = re.sub("[\u0000-\u001f\u007f­​-‍﻿]", "", t)
    return re.sub(r"\s+", "", t)


def strip_tags(t):
    return html.unescape(re.sub(r"<[^>]+>", " ", t))


def file_text(path):
    """fileText() of source-text.ts for the formats saved here."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".docx":
        return strip_tags(zipfile.ZipFile(path).read("word/document.xml").decode("utf-8"))
    if ext in (".htm", ".html", ".xhtml", ".xml"):
        with open(path, "rb") as f:
            return strip_tags(f.read().decode("utf-8", errors="replace"))
    if ext == ".pdf":
        return "\n".join(subprocess.run(["pdftotext", m, path, "-"], check=True, capture_output=True, text=True).stdout
                         for m in ("-layout", "-raw"))
    if ext in (".txt", ".md"):
        return open(path, encoding="utf-8").read()
    return ""


class Sources:
    def __init__(self, paths):
        files = sorted(os.path.join(p, f) if os.path.isdir(p) else p for p in paths for f in (os.listdir(p) if os.path.isdir(p) else [""]))
        self.text = "\x01".join(contract_norm(file_text(f)) for f in files)

    def has(self, s):
        n = contract_norm(s)
        return bool(n) and n in self.text


# Name forms of the EU contract (src/lib/evals/contract/markets/eu.ts), also listed in turkey.ts.
def name_forms(name):
    out = [name, name.replace("; ", " ")]
    for m in ("INN", "ISO"):
        out.append(re.sub(r"^([^();,\[\]]+?)((?: and|,) its\b.*| \(.*|; .*)$", rf"\1 ({m})\2", name, count=1))
        out.append(re.sub(r"^(.+ \([^()]+)\)(.*)$", rf"\1 ({m}))\2", name, count=1))
    ci = re.fullmatch(r"(?i)CI ?(\d{5}(?::\d)?(?: \(nano\))?)", name)
    if ci:
        out.append(ci.group(1))
    return out


# ---------------------------------------------------------------- Turkish entries

def unit(lines):
    """One cell's lines as printed, joined; soft hyphens (line-break hyphenation) removed."""
    return re.sub(r"\s+", " ", re.sub(r"\xad\s*", "", " ".join(lines))).strip()


def fit(annex, row, ref):
    n = NCOLS[annex]
    if len(row) == n:
        return row
    if annex == "II" and len(row) > n:  # the name cell printed as several cells
        return [row[0], [x for c in row[1:-2] for x in c], row[-2], row[-1]]
    if annex == "III" and len(row) == 10 and ref in III_SPLIT_CELL:
        k = III_SPLIT_CELL[ref]
        return [*row[:k], row[k] + row[k + 1], *row[k + 2:]]
    if annex == "III" and len(row) == 6:  # columns b-e merged in a continuation row
        return [row[0], row[1], [], [], [], *row[2:]]
    if annex == "III" and len(row) == 7:  # columns f-h merged (III/370, all empty)
        return [*row[:5], [], [], row[5], row[6]]
    sys.exit(f"Annex {annex}: unexpected row of {len(row)} cells near ref {ref}")


def tr_entries(annex, rows):
    out, cur, ref = collections.OrderedDict(), None, None
    for row in rows:
        m = REF_RE.match(TD.text(row[0]))
        if m:
            ref = m.group(1)
            if ref in out:
                sys.exit(f"Annex {annex}: duplicate ref {ref}")
            cur = out[ref] = {"cells": [[] for _ in range(NCOLS[annex])], "amend": m.group(2)}
        if cur is None:
            continue
        for i, cell in enumerate(fit(annex, row, ref)):
            u = unit(cell)
            if i > 0 and u and u not in cur["cells"][i]:
                cur["cells"][i].append(u)
    return out


def cas_set(units):
    t = re.sub(r"(\d)-\s+(\d)", r"\1-\2", " ".join(units))
    t = re.sub(r"(\d)\s+-\s*(\d)", r"\1-\2", t)
    return frozenset(CAS_RE.findall(t))


def numbers(units):
    """Percentages (and ppm) printed in the cells, for comparing entries ("% 0, 14" is read as 0,14)."""
    units = [re.sub(r"(\d),\s+(\d)", r"\1,\2", u) for u in units]
    return sorted(float((a or b).replace(",", ".")) for u in units for a, b in NUM_RE.findall(u))


def drop_marks(s):
    return FOOTNOTE_RE.sub("", s).strip()


def good_name(s):
    return (len(s) >= 3 and not re.fullmatch(r"[\d\s,./-]+", s) and s.count("(") == s.count(")")
            and s.count("[") == s.count("]") and not re.search(r"[-,(/]$", s) and not re.match(r"^[),/]", s))


def merge_wrapped(units):
    """A name cell continued in the next row ("Benzoik asit, 2-" / "hidroksi"): joined, so neither half
    becomes a name on its own (the joined name is not printed in one piece, so the source check drops it)."""
    out = []
    for u in units:
        if out and re.search(r"[-,(]$", out[-1]):
            out[-1] = f"{out[-1]} {u}"
        else:
            out.append(u)
    return out


def tr_names(units, split_inci=False):
    out = []
    for u in merge_wrapped(units):
        for piece in u.split(";"):
            pieces = re.split(r",\s+(?=[A-Z][a-z])", piece) if split_inci else [piece]
            for p in pieces:
                p = drop_marks(p.strip())
                if good_name(p) and p not in out:
                    out.append(p)
    return out


# ---------------------------------------------------------------- EU side

def eu_side(xhtml):
    t = eu_tables.text
    tables = eu_tables.load_tables(xhtml)
    pick = {
        "II": lambda r: len(r) > 1000,
        "III": lambda r: len(r) > 500 and "Name of Common Ingredients Glossary" in " ".join(t(c) for c in r[1]),
        "IV": lambda r: len(r) > 3 and "Colour index Number" in " ".join(t(c) for c in r[1]),
        "V": lambda r: len(r) > 3 and t(r[3][1]).startswith("Benzoic acid"),
        "VI": lambda r: len(r) > 3 and "INN/XAN" in " ".join(t(c) for c in r[1]),
    }
    idx = {a: next(i for i, r in enumerate(tables) if f(r)) for a, f in pick.items()}
    report = collections.defaultdict(list)
    iv_cas = frozenset(CAS_RE.findall(" ".join(t(r[3]) for r in tables[idx["IV"]][3:])))
    built = {
        "II": EU.annex_ii(tables[idx["II"]], report),
        "III": EU.annex_iii(tables[idx["III"]], report),
        "IV": EU.annex_iv(tables[idx["IV"]], report),
        "V": EU.annex_v_vi(tables[idx["V"]], "V", "preservative", report),
        "VI": EU.annex_v_vi(tables[idx["VI"]], "VI", "UV filter", report, iv_cas),
    }
    cards = {a: {c["id"].split("-", 2)[2]: c for c in cs} for a, cs in built.items()}
    entries = {a: EU.entries(tables[idx[a]], NCOLS[a])[0] for a in NCOLS}
    # Consolidation markers: a "▼Mnn" row marks the rows after it; "►Mnn" marks text inside a row.
    parser = eu_tables._Parser()
    with open(xhtml, encoding="utf-8") as f:
        parser.feed(f.read())
    later = {a: set() for a in NCOLS}
    for a, i in idx.items():
        current, ref = None, None
        for row in parser.tables[i]:
            raw = " ".join(line for cell in row for line in cell["lines"])
            block = re.findall(r"▼\s*(M\d+|B|C\d+|A\d+)", raw)
            if block:
                current = block[-1]
            first = re.sub(r"[▼►◄]\s*(?:[MCAB]\d*\b)?", " ", " ".join(row[0]["lines"])).strip() if row else ""
            if EU.REF_RE.match(first):
                ref = first.lower()
                if current in EU_LATER:
                    later[a].add(ref)
            if ref and set(re.findall(r"►\s*(M\d+)", raw)) & EU_LATER:
                later[a].add(ref)
    cas_index = []
    for a in NCOLS:
        ccol = 2 if a == "II" else 3
        for ref, e in entries[a].items():
            card = cards[a].get(ref.lower())
            cs = cas_set(e[ccol])
            if card and cs:
                cas_index.append((cs, a, ref.lower(), card))
    return cards, entries, later, cas_index


def eu_names(card):
    names = [*card.get("sourceQuotes", [])[:1], card["target"], *card.get("aliases", [])]
    out = []
    for n in names:
        out.append(n)
        out.extend(m.strip() for m in re.findall(r"INCI:\s*([^\[\]();]+)", n))  # "[INCI: 4-Methylbenzylidene Camphor]"
        out.append(re.sub(r"\s*\[\d+\]", "", n).strip(" ;"))  # "Boric acid [1]"
    return out


# ---------------------------------------------------------------- build

def base_card(annex, ref, target, aliases, status, text, quotes):
    return {
        "id": f"tr-{annex.lower()}-{ref.lower()}",
        "markets": ["TR_TITCK"],
        "kind": "INGREDIENT",
        "target": target,
        "aliases": aliases,
        "ruleStatus": status,
        "citation": f"{CITE} {annex}/{ref}",
        "text": text,
        "sourceUrl": SOURCE_URL,
        "effectiveDate": EFFECTIVE_DATE,
        "lastVerified": LAST_VERIFIED,
        "sourceQuotes": quotes,
    }


def columns_text(f, g, h, i):
    parts = []
    for label, units in (("Field of application", f), ("Maximum concentration", g), ("Other limitations", h), ("Label warnings", i)):
        if units:
            parts.append(f"{label}: {' '.join(units).rstrip('. ')}.")
    return " ".join(parts)


def iv_field_key(units):
    key = contract_norm(" ".join(units)).strip(".")
    return IV_FIELD.get(key)


class Build:
    def __init__(self, docx, xhtml):
        self.tr = {a: tr_entries(a, rows) for a, rows in TD.load_annexes(docx).items() if a in NCOLS}
        self.eu_cards, self.eu_entries, self.eu_later, self.cas_index = eu_side(xhtml)
        self.tr_src = Sources([TR_SOURCES])
        self.eu_src = Sources([xhtml])
        self.report = collections.defaultdict(list)
        self.names_dropped = 0

    def ok_name(self, n):
        return any(self.tr_src.has(f) or self.eu_src.has(f) for f in name_forms(n))

    def quote(self, q, where):
        if not self.tr_src.has(q):
            sys.exit(f"{where}: quote not in the Turkish sources: {q!r}")
        return q

    def bridge(self, annex, ref, cas, single=True):
        """English names from the EU annexes: same ref and CAS, else the same CAS set anywhere."""
        card = self.eu_cards[annex].get(ref.lower())
        eu_entry = self.eu_entries[annex].get(ref) or self.eu_entries[annex].get(ref.lower())
        if card and eu_entry is not None:
            eu_cas = cas_set(eu_entry[2 if annex == "II" else 3])
            if (not cas and not eu_cas) or (cas & eu_cas):
                return card, f"{annex}/{ref}"
        if cas:
            hits = [(a, r, c) for cs, a, r, c in self.cas_index if cs == cas]
            if len(hits) == 1:
                a, r, c = hits[0]
                return c, f"{a}/{r}"
        return None, None

    def names(self, tr_list, bridged):
        out = []
        for n in tr_list + (eu_names(bridged) if bridged else []):
            n = n.strip()
            if n and n not in out:
                if self.ok_name(n):
                    out.append(n)
                else:
                    self.names_dropped += 1
        # A Turkish name printed with line-break spaces ("4- Methylbenzylide ne Camphor") is shown in the
        # spelling of the bridged name that reads the same to the contract ("4-Methylbenzylidene Camphor").
        if out:
            same = [n for n in out[1:] if contract_norm(n) == contract_norm(out[0]) and n.count(" ") < out[0].count(" ")]
            if same:
                out.remove(same[0])
                out.insert(0, same[0])
        return out

    def same_as_eu(self, annex, ref, e, cas):
        """(True, '') when the EU reading of the same ref may be reused, else (False, why)."""
        card = self.eu_cards[annex].get(ref.lower())
        eu_entry = self.eu_entries[annex].get(ref)
        if card is None or eu_entry is None:
            return False, "no current EU entry with this number"
        if ref.lower() in self.eu_later[annex]:
            return False, "the EU changed this entry after Turkey's 2024 update"
        ccol = 2 if annex == "II" else 3
        eu_cas = cas_set(eu_entry[ccol])
        if (cas or eu_cas) and not (cas & eu_cas):
            return False, "different CAS numbers"
        if annex == "II":
            return True, ""
        t = eu_tables.text
        cols = (6, 7) if annex == "IV" else (5, 6)
        tr_nums = numbers([u for c in cols for u in e["cells"][c]])
        eu_nums = numbers([t(eu_entry[c]) for c in cols])
        if tr_nums != eu_nums:
            return False, f"different limits (Turkey {tr_nums}, EU {eu_nums})"
        if annex == "IV":
            eu_field = t(eu_entry[6]).lower().strip(" .")
            tr_field = e["cells"][6]
            known = ("rinse-off products", *IV_EXCLUDED)
            if bool(tr_field) != bool(eu_field):
                return False, "different field of application"
            if tr_field and (eu_field in known or iv_field_key(tr_field)) and iv_field_key(tr_field) != eu_field:
                return False, "different field of application"
            for c in (7, 8, 9):
                if bool(e["cells"][c]) != bool(t(eu_entry[c])):
                    return False, "different columns filled in"
        return True, ""

    # ------------------------------------------------------------ Annex II
    def annex_ii(self):
        cards = []
        for ref, e in self.tr["II"].items():
            _, b, c, _ = e["cells"]
            if e["amend"] == "Mülga":
                self.report["II repealed by RG 5/3/2024"].append(ref)
                continue
            if ref in {"1539", "1540", "1541", "1542"}:
                self.report["II category entries (notCovered, as in the EU)"].append(ref)
                continue
            units = [drop_marks(u) for u in b]
            full = " ".join(units)
            cas = cas_set(c)
            bridged, via = self.bridge("II", ref, cas)
            names = self.names(tr_names(units), bridged)
            if not names:
                sys.exit(f"II/{ref}: no name")
            same, why = self.same_as_eu("II", ref, e, cas)
            # The EU wording counts only for the same, unchanged entry (II/1597: the EU added an exception in 2024).
            eu_cond = bool(same and bridged and via == f"II/{ref}" and bridged.get("condition"))
            tr_cond = bool(TR_CONDITION_RE.search(full))
            text = f"{full} must not form part of the composition of cosmetic products in Turkey (CAS {' / '.join(sorted(cas)) or '-'})."
            if bridged:
                text += f" English name from {EU_CITE} {via} (same CAS number): {A2.split_condition(eu_names(bridged)[0])[0]}."
            text += f" {CITE} II/{ref}."
            card = base_card("II", ref, names[0], names[1:], "BANNED", text, [self.quote(units[0], f"II/{ref}")])
            if eu_cond or tr_cond:
                card["condition"] = full
                if eu_cond != tr_cond:
                    self.report["II exception read from one side only (WARN either way)"].append(
                        f"{ref}: {'EU wording' if eu_cond else 'Turkish wording'}: {full[:90]}")
            if not bridged:
                self.report["II no English name (no CAS bridge)"].append(f"{ref}: {full[:90]}")
            if e["amend"]:
                self.report["II rows added or changed by RG 5/3/2024"].append(ref)
            cards.append(card)
        return cards

    # ------------------------------------------------------------ Annex III / V / VI
    def restricted(self, annex):
        cards = []
        for ref, e in self.tr[annex].items():
            a, b, c, d, ec, f, g, h, i = e["cells"]
            if e["amend"] == "Mülga":
                self.report[f"{annex} repealed by RG 5/3/2024"].append(ref)
                continue
            b_units, c_units = [drop_marks(u) for u in b], [drop_marks(u) for u in c]
            cas = cas_set(d)
            bridged, via = self.bridge(annex, ref, cas)
            names = self.names(tr_names(c_units, split_inci=True) + tr_names(b_units), bridged)
            if not names:
                sys.exit(f"{annex}/{ref}: no name")
            same, why = self.same_as_eu(annex, ref, e, cas)
            lead = (f"{names[0]} is restricted in Turkey" if annex == "III"
                    else f"{names[0]} is a {KIND[annex]} allowed in Turkey (Annex {annex})")
            parts = [f"{lead} (CAS {' / '.join(sorted(cas)) or '-'}).", columns_text(f, g, h, i)]
            quotes = [self.quote(next(u for u in c_units + b_units if good_name(u)), f"{annex}/{ref}")]
            quotes += [self.quote(u, f"{annex}/{ref}") for u in g if numbers([u]) and u not in quotes]
            if annex in ARTICLE_17:
                quotes.append(self.quote(ARTICLE_17[annex], f"{annex}/{ref}"))
            card = base_card(annex, ref, names[0], names[1:], "RESTRICTED", "", quotes)
            if same:
                eu = self.eu_cards[annex][ref.lower()]
                for k in ("limits", "fields", "excludedFields", "productTypes"):
                    if eu.get(k):
                        card[k] = eu[k]
                parts.append(f"Read as {EU_CITE} {annex}/{ref}, the same entry.")
                self.report[f"{annex} read as the EU entry"].append(ref)
            else:
                cap = self.own_cap(annex, f, g, h, b + c)
                if cap is not None:
                    card["limits"] = [{"maxPct": cap}]
                    parts.append(f"Not read from the EU ({why}): the maximum % is applied; other conditions are shown, not checked.")
                    self.report[f"{annex} Turkish reading: cap only"].append(f"{ref} ({names[0]}): {why}")
                else:
                    parts.append(f"Not read from the EU ({why}): conditions are shown, not checked.")
                    self.report[f"{annex} kept as text (WARN)"].append(f"{ref} ({names[0]}): {why}")
            if not bridged:
                self.report[f"{annex} no English name from the EU (Turkish source names only)"].append(f"{ref}: {names[0]}")
            if e["amend"]:
                self.report[f"{annex} rows added or changed by RG 5/3/2024"].append(ref)
            card["text"] = " ".join(p for p in parts if p) + f" {CITE} {annex}/{ref}."
            cards.append(card)
        return cards

    @staticmethod
    def own_cap(annex, f, g, h, name_units):
        """Annex V/VI only: one plain % in the maximum column, nothing else limiting it."""
        if annex not in ("V", "VI") or f or len(g) != 1:
            return None
        if re.search(r"(?i)\bEk\s+(III|IV|V|VI)\b", " ".join(h + name_units)) or re.search(r"\(\d{1,2}\)", g[0]):
            return None
        m = re.fullmatch(r"%\s*(\d+(?:[.,]\d+)?)", g[0].strip())
        return float(m.group(1).replace(",", ".")) if m else None

    # ------------------------------------------------------------ Annex IV
    def annex_iv(self):
        cards = []
        for ref, e in self.tr["IV"].items():
            a, b, c, d, ec, colour, g, h, i, j = e["cells"]
            m = re.fullmatch(r"(\d{5}(?::\d)?)( \(nano\))?", c[0] if c else "")
            b_units = [drop_marks(u) for u in b] + [drop_marks(u) for u in c[1 if m else 0:]]
            # Entries 145-153 have no colour index number: the name column is their only name.
            target = f"CI {m.group(1)}{m.group(2) or ''}" if m else next(n for n in tr_names(b_units[len(b):] + b_units[:len(b)]))
            cas = cas_set(d)
            bridged, via = self.bridge("IV", ref, cas)
            names = self.names([target] + tr_names(b_units), bridged)
            if not m:
                names.remove(target)
                names.insert(0, target)
            same, why = self.same_as_eu("IV", ref, e, cas)
            status = "ALLOWED" if not (g or h or i or j) else "RESTRICTED"
            parts = [f"{target} ({' '.join(b_units)}; colour: {' '.join(colour) or '-'}) is a colorant allowed in Turkey (Annex IV).",
                     columns_text(g, h, i, j)]
            quotes = [self.quote(b_units[0], f"IV/{ref}")]
            quotes += [self.quote(u, f"IV/{ref}") for u in h if numbers([u])]
            quotes.append(self.quote(ARTICLE_17["IV"], f"IV/{ref}"))
            card = base_card("IV", ref, target, names[1:], status, "", quotes)
            if same:
                eu = self.eu_cards["IV"][ref.lower()]
                card["ruleStatus"] = eu["ruleStatus"]
                for k in ("limits", "fields", "excludedFields", "productTypes"):
                    if eu.get(k):
                        card[k] = eu[k]
                parts.append(f"Read as {EU_CITE} IV/{ref}, the same entry.")
                self.report["IV read as the EU entry"].append(ref)
            else:
                key = iv_field_key(g) if g else None
                if key is None and ref in IV_DECIDED_FIELD:
                    key, item_id = IV_DECIDED_FIELD[ref]
                    parts.append(f"Read as \"{key}\" (decisions page {item_id}): the printed wording leaves out where.")
                if key == "rinse-off products":
                    card["productTypes"] = ["RINSE_OFF"]
                elif key in IV_EXCLUDED:
                    card["excludedFields"] = IV_EXCLUDED[key]
                parts.append(f"Not read from the EU ({why}): field wording read from the Turkish text; other conditions are shown, not checked.")
                self.report["IV Turkish reading"].append(f"{ref} ({target}): {why}")
            card["text"] = " ".join(p for p in parts if p) + f" {CITE} IV/{ref}."
            cards.append(card)
        return cards


# ---------------------------------------------------------------- decision items

def decisions(cards):
    by = {a: [c for c in cs] for a, cs in cards.items()}
    ids = lambda cs: [c["id"] for c in cs]  # noqa: E731
    get = {c["id"]: c for cs in cards.values() for c in cs}
    url = SOURCE_URL

    def card_quote(cid, i=0):
        return get[cid]["sourceQuotes"][i]

    items = [
        {
            "id": "tr-q-colorant-positive-list",
            "market": "TR_TITCK",
            "subject": "Colorants not in Annex IV",
            "question": "Article 17 of Turkey's regulation says a product must not contain colorants other than those listed in Annex IV, except for products that colour hair. Should a colour index number (\"CI 12345\") that is not in Annex IV FAIL, as in the EU?",
            "lawSays": [{"quote": ARTICLE_17["IV"], "english": "colorants other than those listed in Annex IV (Article 17(1)(c)(1): a cosmetic product must not contain them, hair dyes excepted)",
                         "citation": "Turkey Cosmetic Products Regulation Article 17(1)(c)", "url": url}],
            "suggestion": {"verdict": "FAIL", "because": "The regulation says so in plain words, the same as EU Article 14(1)(c), which you approved for the EU.",
                           "userMessage": "This colour index number is not in Turkey's Annex IV list of allowed colorants, so it may not be used (except in hair dyes)."},
            "ifApproved": "An unlisted CI number FAILs in Turkey, except in hair dye products (already set in the market settings; nothing changes).",
            "example": {"product": "Lipstick with CI 13015", "result": "FAIL"},
            "cardIds": ids(by["IV"]),
            "createdAt": CREATED_AT,
        },
        {
            "id": "tr-q-preservative-uv-positive-lists",
            "market": "TR_TITCK",
            "subject": "Preservatives and UV filters not in Annexes V and VI",
            "question": "Article 17 also says only the preservatives in Annex V and the UV filters in Annex VI may be used for those purposes. The checker can't tell from an ingredient list which ingredient is there to preserve the product or to filter UV. Should this stay unchecked (listed under \"Not checked\")?",
            "lawSays": [
                {"quote": ARTICLE_17["V"], "english": "preservatives other than those listed in Annex V (Article 17(1)(ç)(1))",
                 "citation": "Turkey Cosmetic Products Regulation Article 17(1)(ç)", "url": url},
                {"quote": ARTICLE_17["VI"], "english": "UV filters other than those listed in Annex VI (Article 17(1)(d)(1))",
                 "citation": "Turkey Cosmetic Products Regulation Article 17(1)(d)", "url": url},
            ],
            "suggestion": {"verdict": "NOT_CHECKED", "because": "The rule depends on why an ingredient is in the product, which a label doesn't say. Flagging every unlisted ingredient would be wrong far more often than right.",
                           "userMessage": "Not checked for Turkey: whether a preservative or UV filter that is not in Annex V or VI is used for that purpose."},
            "ifApproved": "Turkey's \"Not checked\" list keeps its line on unlisted preservatives and UV filters. The Annex V and VI rules themselves don't change.",
            "example": {"product": "Cream preserved with an ingredient that is not in Annex V", "result": "No finding for it; listed under \"Not checked for this market\""},
            "cardIds": ids(by["V"]) + ids(by["VI"]),
            "createdAt": CREATED_AT,
        },
        {
            "id": "tr-q-eu-changes-not-adopted",
            "market": "TR_TITCK",
            "subject": "Ingredients the EU has banned since 2024 but Turkey still allows",
            "question": "Turkey's annexes were last updated on 5 March 2024. Since then the EU has banned some ingredients that Turkey still lists with limits: 4-methylbenzylidene camphor (a UV filter, Turkey Annex VI/18, up to 4%), boric acid and borates (Annex III/1a and 1b) and trimethylbenzoyl diphenylphosphine oxide (TPO, Annex III/311, artificial nails). Should the checker follow Turkey's current text (allowed within its limits), as it does now?",
            "lawSays": [
                {"quote": card_quote("tr-vi-18", 1), "english": "Maximum concentration 4%", "citation": f"{CITE} VI/18", "url": url},
                {"quote": card_quote("tr-iii-311", 1), "english": "5.0% (artificial nail systems, professional use)", "citation": f"{CITE} III/311", "url": url},
            ],
            "suggestion": {"verdict": "PASS", "because": "Only the text in force counts, and in Turkey it still allows these within limits. Turkey usually follows EU changes later, so the market's \"Not checked\" list warns that newer EU bans are not yet in Turkey's text.",
                           "userMessage": "Allowed in Turkey within the limit shown (the EU has banned it; Turkey has not yet adopted that change)."},
            "ifApproved": "These 4 rules stay as they are: within the limit PASS (or WARN where conditions apply), over the limit FAIL.",
            "example": {"product": "Sunscreen with 3% 4-methylbenzylidene camphor", "result": "PASS"},
            "cardIds": ["tr-vi-18", "tr-iii-1a", "tr-iii-1b", "tr-iii-311"],
            "createdAt": CREATED_AT,
        },
        {
            "id": "tr-q-iv-59-mucous-wording",
            "market": "TR_TITCK",
            "subject": "CI 42045 (Annex IV/59)",
            "question": "For the colorant CI 42045, Turkey's Annex IV prints only \"uygulanan ürünlerde kullanılmamalıdır\" (\"not to be used in products applied\"): the words naming where (\"mukoz membrana\", on mucous membranes) are missing. The EU's matching entry says \"Not to be used in products applied on mucous membranes\". Should Turkey's entry be read the same way, so CI 42045 FAILs in lip, eye and oral products?",
            "lawSays": [{"quote": "uygulanan ürünlerde kullanılmamalıdır", "english": "not to be used in products applied (the rest of the phrase is missing in the Turkish text)",
                         "citation": f"{CITE} IV/59", "url": url}],
            "suggestion": {"verdict": "FAIL", "because": "Every other Turkish entry with this wording continues \"Mukoz membrana\", and the Turkish annex copies the EU's entry by entry; the missing words look like a typing slip.",
                           "userMessage": "CI 42045 is not allowed in products applied on mucous membranes (lip, eye and oral products) in Turkey."},
            "ifApproved": "CI 42045 FAILs in lip, eye and oral products; elsewhere it stays WARN with its condition shown. Today it WARNs everywhere.",
            "example": {"product": "Lipstick with CI 42045", "result": "FAIL"},
            "cardIds": ["tr-iv-59"],
            "createdAt": CREATED_AT,
        },
    ]
    return {"batch": "turkey", "title": "Turkey Cosmetic Products Regulation (Annexes II-VI): judgement calls", "items": items}


# ---------------------------------------------------------------- main

def main(docx, xhtml, out_dir, decisions_path):
    b = Build(docx, xhtml)
    cards = {"II": b.annex_ii(), "III": b.restricted("III"), "IV": b.annex_iv(), "V": b.restricted("V"), "VI": b.restricted("VI")}
    total = 0
    for annex, cs in cards.items():
        ids = [c["id"] for c in cs]
        dupes = sorted({x for x in ids if ids.count(x) > 1})
        if dupes:
            sys.exit(f"duplicate ids in annex {annex}: {dupes}")
        with open(os.path.join(out_dir, f"annex-{annex.lower()}.json"), "w", encoding="utf-8") as fh:
            json.dump(cs, fh, ensure_ascii=False, indent=1)
            fh.write("\n")
        total += len(cs)
    with open(decisions_path, "w", encoding="utf-8") as fh:
        json.dump(decisions(cards), fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    # EU entries Turkey does not have (added or changed by the EU later), for the review notes.
    eu_only = {a: [r for r, c in b.eu_cards[a].items() if r not in {x.lower() for x in b.tr[a]}] for a in NCOLS}
    tr_only = {a: [r for r in b.tr[a] if r.lower() not in b.eu_cards[a] and b.tr[a][r]["amend"] != "Mülga"] for a in NCOLS}
    with open(os.path.join(out_dir, "parse-report.md"), "w", encoding="utf-8") as fh:
        fh.write("# Turkey Annexes II-VI: parse report (generated by scripts/ingest_turkey_annexes.py)\n\n")
        fh.write(f"Cards: {', '.join(f'{a} {len(cs)}' for a, cs in cards.items())} (total {total}).\n")
        fh.write(f"Bridged or Turkish names dropped because the contract would not find them in the saved sources: {b.names_dropped}.\n")
        for a in NCOLS:
            fh.write(f"- {a} with a structured limit: {sum(bool(c.get('limits')) for c in cards[a])}; "
                     f"condition (WARN): {sum('condition' in c for c in cards[a])}\n")
        for a in NCOLS:
            fh.write(f"\n## {a}: current EU entries with no Turkish entry ({len(eu_only[a])})\n\n")
            fh.writelines(f"- {EU_CITE} {a}/{r}: {b.eu_cards[a][r]['target'][:100]}\n" for r in eu_only[a])
            fh.write(f"\n## {a}: Turkish entries with no current EU entry ({len(tr_only[a])})\n\n")
            fh.writelines(f"- {a}/{r}\n" for r in tr_only[a])
        for k in sorted(b.report):
            fh.write(f"\n## {k} ({len(b.report[k])})\n\n")
            fh.writelines(f"- {x}\n" for x in b.report[k])
    print(f"{', '.join(f'{a} {len(cs)}' for a, cs in cards.items())}: {total} cards; names dropped {b.names_dropped}")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
