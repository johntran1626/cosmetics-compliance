#!/usr/bin/env python3
"""
Build Saudi Arabia (SA_SFDA) cosmetic ingredient rule cards from SFDA's published ingredient lists.

Usage:
  python3 -I scripts/ingest_saudi_rules.py data/sources/saudi data/sources/eu/reg-1223-2009-consolidated-2026-05-18.xhtml \
      data/rules/saudi data/decisions/items/saudi.json
Writes <out_dir>/rules.json (all cards), <out_dir>/parse-report.md and the decision items file.

Source. Article Four of the Implementing Regulation of the Cosmetic Products Law: "The Authority shall
determine illegal and restricted use substances in cosmetic products and publish them on its website"
and update the lists periodically. SFDA publishes five lists as database tables on its website
(Information Lists > cosmetics) and generates a PDF of each on request; the PDFs downloaded on
18 December 2026 (stamped "Saturday, December 19, 2026", Saudi time) are saved in data/sources/saudi/
and read by saudi_pdf_tables.py:
  Prohibited Ingredients, Restricted Substances, Allowed Colorants, Allowed Preservatives, Allowed UV
  Filters. Their entries carry the reference numbers of EU Regulation 1223/2009 Annexes II-VI.
SFDA.CO/GSO 1943 (the technical regulation the lists sit beside) is a standard sold by SASO/GSO and is
not used.

Readings. The Saudi text is read with the EU build's own readings (scripts/ingest_eu_annexes.py,
imported, not changed), which are the approved ASEAN/EU readings: each Saudi row is handed to the
EU annex function as an EU-shaped row (the Saudi columns in the EU column order; columns Saudi does
not print are empty) and the card is renamed to Saudi Arabia. So limits, fields and conditions come
from the Saudi wording, not from the EU's. Two Saudi-only rules:
- a maximum % printed as a bare number ("0.06" where the EU prints 6 %) is not read as a limit (the
  card WARNs with the printed value; decision item sa-q-bare-number-limits);
- an Annex IV field printed "Rinse-off product" (singular) is read as "Rinse-off products".
Every card is compared with the EU card of the same reference number (when the CAS numbers agree) and
every difference is listed in parse-report.md.

Names. Saudi names as printed (cells joined; a line ending in "-" joins the next without a space).
English INCI / glossary names come from the EU annexes by CAS bridge (DECISIONS.md "CAS bridge"): the
EU entry with the same reference number and overlapping CAS numbers (or neither has one), else the one
EU entry with exactly the same CAS numbers. Only names the rule contract finds in the saved Saudi or EU
sources are kept. Only the Python standard library is used.
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import ingest_eu_annexes as EU  # noqa: E402
import ingest_turkey_annexes as TRK  # noqa: E402
import saudi_pdf_tables as PT  # noqa: E402

LAST_VERIFIED = "2026-12-18"
EFFECTIVE_DATE = "2026-12-18"  # the lists as SFDA published them when downloaded (they carry no date)
CREATED_AT = "2026-12-19T05:30:00.000Z"
CITE = "Saudi Arabia SFDA"
EU_CITE = "EU 1223/2009 Annex"
EXPORT = "2026-12-19"
# key -> (file stem, EU annex, list title for citations, official download URL)
LISTS = {
    "prohibited": ("sfda-prohibited-ingredients", "II", "Prohibited Ingredients List",
                   "https://oldsfda.sfda.gov.sa/file/prohibited-ingredients-list"),
    "restricted": ("sfda-restricted-substances", "III", "Restricted Substances List",
                   "https://oldsfda.sfda.gov.sa/file/get-restricted-substances"),
    "colorants": ("sfda-allowed-colorants", "IV", "Allowed Colorants List",
                  "https://oldsfda.sfda.gov.sa/file/get-allowed-colorants"),
    "preservatives": ("sfda-allowed-preservatives", "V", "Allowed Preservatives List",
                      "https://oldsfda.sfda.gov.sa/file/get-allowed-preservatives"),
    "uv": ("sfda-allowed-uv-filters", "VI", "Allowed UV Filters List",
           "https://oldsfda.sfda.gov.sa/file/get-allowed-uv-filters"),
}
# EU-shaped columns: EU column index -> Saudi header (None = not printed by SFDA, left empty).
EU_COLUMNS = {
    "II": ["Reference Number", "Chemical Name", "CAS Number", "EC Number"],
    "III": ["Reference Number", "Chemical Name", None, "CAS Number", "EC Number", "Product Type Body Parts",
            "Maximum %", "Other", "Conditions of Use and Warnings"],
    "IV": ["Reference Number", "Chemical Name", "CI Number Common Name", "CAS Number", "EC Number", None,
           "Product Type Body Parts", "Maximum %", "Other", "Conditions of Use and Warnings"],
    "V": ["Reference Number", "Chemical Name", None, "CAS Number", "EC Number", "Product Type Body Parts",
          "Maximum %", "Other", "Conditions of Use and Warnings"],
    "VI": ["Reference Number", "Chemical Name", None, "CAS Number", "EC Number", "Product Type Body Parts",
           "Maximum %", "Other", "Conditions of Use and Warnings"],
}
# The title SFDA prints on every page of the allowed lists (quoted by the positive-list decision items).
LIST_TITLE = {
    "colorants": "SFDA Colorants Allowed in Cosmetics Products",
    "preservatives": "SFDA Preservatives Allowed in Cosmetics Products",
    "uv": "SFDA UV filters Allowed in Cosmetics Products",
}
KIND = {"III": "restricted", "IV": "colorant", "V": "preservative", "VI": "UV filter"}
# Annex IV field wording SFDA prints differently from the EU (same meaning) -> the EU reading.
SA_IV_FIELD = {
    "rinse-off product": ("productTypes", ["RINSE_OFF"]),
    "not to be used in products applied on the mucous membranes": ("excludedFields", ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"]),
}
# SFDA prints "with exception of" where the EU (and the reading's pattern) has "with the exception of".
SA_EXCEPTION_RE = re.compile(r"(?i)\bwith exception of\b")
# SFDA prints the EU's "for other uses see Annex III" footnote in the Other column.
OTHER_USES_RE = re.compile(r"(?i)for uses? other than (?:as )?(?:a )?preservative|see Annex (?:III|IV|V|VI)\b")
BARE_NUMBER_RE = re.compile(r"^\d*[.,]\d+$|^\d+$")
CAS_RE = re.compile(r"\d{2,7}-\d{2}-\d")


def join_lines(lines):
    """A cell's printed lines as one string: a line ending in "-" (a line-break inside a name) joins
    the next one without a space."""
    out = ""
    for ln in lines:
        ln = ln.strip()
        if not ln:
            continue
        out = f"{out}{ln}" if out.endswith("-") or not out else f"{out} {ln}"
    return out


def spaced(text):
    """List markers printed without spaces ("(a) 0.5%(b) 0.2%", "(a)Hair") get the spaces the EU
    wording has, so the EU reading sees the same structure. Spaces don't matter to quotes."""
    text = re.sub(r"(?<=[^\s(])\(((?:[a-h]|i{1,3}|iv|v))\)", r" (\1)", text)
    return re.sub(r"\(((?:[a-h]|i{1,3}|iv|v))\)(?=[^\s),])", r"(\1) ", text)


SEE_NOTE_RE = re.compile(r"\.?\s*\(\s*see note\s*\d+\s*\)", re.I)


def similar(a, b):
    """Two printed names share at least half their words."""
    wa, wb = (set(re.findall(r"[a-z]{3,}", x.lower())) for x in (a, b))
    return bool(wa and wb) and len(wa & wb) / len(wa | wb) >= 0.5


def cas_set(text):
    t = re.sub(r"(\d)-\s+(\d)", r"\1-\2", text)
    t = re.sub(r"(\d)\s+-\s*(\d)", r"\1-\2", t)
    return frozenset(CAS_RE.findall(t))


class Build:
    def __init__(self, src_dir, xhtml):
        self.src_dir = src_dir
        self.tables = {}
        for key, (stem, annex, _, _) in LISTS.items():
            cols, rows = PT.read_table(os.path.join(src_dir, f"{stem}-{EXPORT}.pdf"))
            self.tables[key] = (cols, rows)
        self.eu_cards, self.eu_entries, self.eu_later, self.cas_index = TRK.eu_side(xhtml)
        self.sa_src = TRK.Sources([src_dir])
        self.eu_src = TRK.Sources([xhtml])
        self.report = collections.defaultdict(list)
        self.names_dropped = 0

    # ------------------------------------------------------------ rows in the EU shape
    def eu_rows(self, key):
        """The Saudi rows in the EU column order. Columns SFDA does not print are empty, except the
        glossary/INCI column of Annexes III, V and VI, which takes the bridged EU entry's names (SFDA's
        PDF has no such column; without it the EU reading has no INCI name to match labels on)."""
        cols, rows = self.tables[key]
        annex = LISTS[key][1]
        out = [[[]], [[]], [[]]]  # EU.entries() skips three header rows
        self.cells = {}
        for r in rows:
            cells = {h: join_lines(r["lines"][i]) for i, h in enumerate(cols) if i > 0}
            row = []
            for h in EU_COLUMNS[annex]:
                if h is None:
                    glossary = []
                    if annex in ("III", "V", "VI"):
                        bridged, via, entry = self.bridge(annex, r["ref"], cas_set(cells["CAS Number"]), cells)
                        if entry is not None and via.startswith(f"{annex}/"):
                            glossary = [x for x in entry[2] if x]
                    row.append(glossary)
                    continue
                if h == "Reference Number":
                    row.append([r["ref"]])
                    continue
                text = cells[h]
                if h in ("Product Type Body Parts", "Maximum %", "Other", "Conditions of Use and Warnings"):
                    text = spaced(text)
                if h == "Maximum %":
                    text = re.sub(r"\s*\(see note (\d{1,2})\)", r" (\1)", text)
                row.append([text] if text else [])
                if text:
                    self.cells[text] = r["lines"][cols.index(h)]
            out.append(row)
        return out

    def sa_cells(self, key):
        """ref -> {header: joined text} (an entry printed over several rows has its cells joined with '; ')."""
        cols, rows = self.tables[key]
        out = collections.OrderedDict()
        for r in rows:
            e = out.setdefault(r["ref"], {h: [] for h in cols})
            for i, h in enumerate(cols[1:], start=1):
                t = join_lines(r["lines"][i])
                if t:
                    e[h].append(t)
        return {ref: {h: "; ".join(v) for h, v in e.items()} for ref, e in out.items()}

    # ------------------------------------------------------------ names
    def ok_name(self, n):
        return any(self.sa_src.has(f) or self.eu_src.has(f) for f in TRK.name_forms(n))

    def bridge(self, annex, ref, cas, cells=None):
        """The EU entry a Saudi entry is the same as: same reference number and overlapping CAS numbers
        (or neither has one; Annex IV: the same colour index number), else the one EU entry with exactly
        the same CAS numbers. Returns (EU card, "annex/ref", EU entry cells) or (None, None, None)."""
        card = self.eu_cards[annex].get(ref.lower())
        entry = self.eu_entries[annex].get(ref) or self.eu_entries[annex].get(ref.lower())
        if card and entry is not None:
            if annex == "IV":
                ci = re.findall(r"\b(\d{5}(?::\d)?)\b", (cells or {}).get("CI Number Common Name", ""))
                eu_ci = re.findall(r"\b(\d{5}(?::\d)?)\b", " ".join(entry[2]))
                same_name = TRK.contract_norm(re.sub(r"\.?\(\s*see note\s*\d+\)", "", (cells or {}).get("Chemical Name", ""))).strip(".") == \
                    TRK.contract_norm(EU.TRAILING_MARKS_RE.sub("", " ".join(entry[1]))).strip(".")
                if (ci and ci[:1] == eu_ci[:1]) or (not ci and (not eu_ci or same_name)):
                    return card, f"{annex}/{ref}", entry
            else:
                eu_cas = TRK.cas_set(entry[2 if annex == "II" else 3])
                # No CAS on either side: the same entry only if the names agree (II/1752 is SFDA's own
                # entry; the EU's II/1752 is another substance).
                if (cas & eu_cas) or (not cas and not eu_cas and similar(
                        (cells or {}).get("Chemical Name", ""), " ".join(entry[1]))):
                    return card, f"{annex}/{ref}", entry
        if cas and annex != "IV":
            hits = [(a, r, c) for cs, a, r, c in self.cas_index if cs == cas]
            if len(hits) == 1:
                a, r, c = hits[0]
                return c, f"{a}/{r}", self.eu_entries[a].get(r) or self.eu_entries[a].get(r.upper())
        return None, None, None

    def names(self, own, bridged):
        out = []
        for n in own + (TRK.eu_names(bridged) if bridged else []):
            # Footnote marks ("(12)") and SFDA's inline "(see note 2)" are not part of a name.
            n = SEE_NOTE_RE.sub("", (n or "").strip().rstrip(" ;"))
            n = EU.TRAILING_MARKS_RE.sub("", n).strip().rstrip(" .;")
            if n and n not in out:
                if self.ok_name(n):
                    out.append(n)
                else:
                    self.names_dropped += 1
        return out

    # ------------------------------------------------------------ quotes
    def fix_quotes(self, card):
        out = []
        for q in card["sourceQuotes"]:
            if self.sa_src.has(q):
                out.append(q)
                continue
            # A joined cell not printed in one piece: quote its printed lines that matter instead.
            lines = self.cells.get(q, [])
            keep = [ln for ln in lines if self.sa_src.has(ln) and (re.search(r"\d", ln) or not out)]
            if not keep:
                sys.exit(f"{card['id']}: quote not in the Saudi sources: {q!r}")
            out += [ln for ln in keep if ln not in out]
        card["sourceQuotes"] = list(dict.fromkeys(out))

    # ------------------------------------------------------------ one list
    def build(self, key, colorant_cas=frozenset()):
        stem, annex, title, url = LISTS[key]
        rows = self.eu_rows(key)
        report = collections.defaultdict(list)
        if annex == "II":
            cards = EU.annex_ii(rows, report)
        elif annex == "III":
            cards = EU.annex_iii(rows, report)
        elif annex == "IV":
            cards = EU.annex_iv(rows, report)
        else:
            cards = EU.annex_v_vi(rows, annex, KIND[annex], report, colorant_cas)
        for k, v in report.items():
            if not (len(v) == 1 and v[0].isdigit()):
                self.report[f"{key}: {k.split(' ', 1)[1]}"] += v
        sa = self.sa_cells(key)
        out = []
        for card in cards:
            ref = card["id"].split("-", 2)[2]
            sref = next(r for r in sa if r.lower() == ref)
            cells = sa[sref]
            cas = cas_set(cells["CAS Number"])
            eu_card_same_ref = self.eu_cards[annex].get(ref)
            bridged, via, _ = self.bridge(annex, sref, cas, cells)
            # Names: the EU reading's names from the Saudi text, then the bridged EU names.
            own = [card["target"], *card["aliases"]]
            if annex == "VI":
                # SFDA prints UV filters as "chemical name / INN" ("... / Octinoxate"): each part is a name.
                own += [p.strip() for n in own for p in n.split(" / ")[1:] if " / " in n]
            names = self.names(own, bridged)
            ci_names = [n for n in names if re.fullmatch(r"CI \d{5}(?::\d)?(?: \(nano\))?", n)]
            if annex == "IV" and ci_names:
                names.remove(ci_names[0])
                names.insert(0, ci_names[0])
            if not names:
                sys.exit(f"{key}/{sref}: no name")
            card["id"] = f"sa-{key}-{ref}"
            card["markets"] = ["SA_SFDA"]
            card["target"], card["aliases"] = names[0], names[1:]
            card["citation"] = f"{CITE} {title}/{sref}"
            card["sourceUrl"] = url
            card["effectiveDate"] = EFFECTIVE_DATE
            card["lastVerified"] = LAST_VERIFIED
            text = card["text"].replace("in the EU", "in Saudi Arabia")
            text = re.sub(r"\(Annex (IV|V|VI)\)", f"(SFDA {title})", text)
            if annex == "II" and "condition" not in card and SA_EXCEPTION_RE.search(cells["Chemical Name"]):
                card["condition"] = cells["Chemical Name"]
                self.report["prohibited: \"with exception of\" (no \"the\") read as an exception, as the EU's \"with the exception of\""].append(
                    f"{sref} ({cells['Chemical Name'][:90]})")
            maxc = cells.get("Maximum %", "")
            if annex != "II" and maxc and BARE_NUMBER_RE.match(maxc.strip()):
                card.pop("limits", None)
                text += f" SFDA prints the maximum as \"{maxc.strip()}\" with no unit: not read as a limit (see decision item)."
                self.report[f"{key}: maximum printed as a bare number (no limit read)"].append(f"{sref} ({names[0]}): {maxc}")
                card["sourceQuotes"].append(maxc.strip())
            if annex == "IV":
                field = cells.get("Product Type Body Parts", "").lower().strip(" .")
                if field in SA_IV_FIELD and not (card.get("productTypes") or card.get("excludedFields")):
                    k, v = SA_IV_FIELD[field]
                    card[k] = v
                    self.report["colorants: field kept as text"] = [
                        x for x in self.report["colorants: field kept as text"] if not x.startswith(f"{sref} (")]
                    self.report[f"colorants: field \"{cells['Product Type Body Parts']}\" read as the EU wording"].append(sref)
            other = cells.get("Other", "")
            if annex in ("V", "VI") and card.get("limits") and OTHER_USES_RE.search(other) and not (
                    annex == "VI" and cas & colorant_cas):
                card.pop("limits")
                self.report[f"{key}: other uses referred to another list (no cap, as the EU)"].append(f"{sref} ({names[0]})")
            if bridged:
                text += f" Names also from {EU_CITE} {via} (same CAS number)."
            card["text"] = f"{text} {card['citation']}."
            if key in LIST_TITLE:
                card["sourceQuotes"].append(LIST_TITLE[key])
            self.fix_quotes(card)
            # Compare with the EU reading of the same entry.
            if eu_card_same_ref is not None and via == f"{annex}/{sref}":
                diff = []
                for k in ("ruleStatus", "limits", "fields", "excludedFields", "productTypes"):
                    if json.dumps(card.get(k), sort_keys=True) != json.dumps(eu_card_same_ref.get(k), sort_keys=True):
                        diff.append(f"{k}: Saudi {card.get(k)} / EU {eu_card_same_ref.get(k)}")
                if annex == "II" and bool(card.get("condition")) != bool(eu_card_same_ref.get("condition")):
                    diff.append(f"condition: Saudi {'yes' if card.get('condition') else 'no'} / EU {'yes' if eu_card_same_ref.get('condition') else 'no'}")
                if diff:
                    self.report[f"{key}: reads differently from {EU_CITE} {annex} (same entry)"].append(f"{sref} ({names[0][:60]}): " + "; ".join(diff))
            elif eu_card_same_ref is not None:
                self.report[f"{key}: same number as an EU entry with different CAS numbers (Saudi's own entry)"].append(
                    f"{sref} ({names[0][:60]}) / EU {annex}/{sref} ({eu_card_same_ref['target'][:60]})")
            else:
                self.report[f"{key}: no current EU entry with this number"].append(f"{sref} ({names[0][:80]})")
            out.append(card)
        sa_refs = {r.lower() for r in sa}
        for r, c in self.eu_cards[annex].items():
            if r not in sa_refs:
                self.report[f"{key}: current EU {annex} entries not in the Saudi list"].append(f"{EU_CITE} {annex}/{r}: {c['target'][:90]}")
        return out


def decisions(cards):
    by_id = {c["id"]: c for c in cards}
    url = {k: v[3] for k, v in LISTS.items()}
    bare = [c for c in cards if "with no unit: not read as a limit" in c["text"]]

    def q(cid, i=0):
        return by_id[cid]["sourceQuotes"][i]

    items = [
        {
            "id": "sa-q-bare-number-limits",
            "market": "SA_SFDA",
            "subject": "Maximum % printed as a bare number",
            "question": f"For {len(bare)} entries SFDA's lists print the maximum concentration as a bare number with no % sign, e.g. \"0.06\" for camphor benzalkonium methosulfate (UV filter 2), \"0.05\" for avobenzone (UV filter 8) and \"0.01\" for benzyl alcohol (preservative 34). The EU entries with the same numbers say 6 %, 5 % and 1 %, so SFDA's figures look like percentages stored as fractions (0.06 = 6 %). Read literally they would be 100 times stricter. Should the checker read them as the EU percentage (×100)?",
            "lawSays": [
                {"quote": q("sa-uv-2", 1), "citation": f"{CITE} Allowed UV Filters List/2", "url": url["uv"]},
                {"quote": q("sa-preservatives-34", 1), "citation": f"{CITE} Allowed Preservatives List/34", "url": url["preservatives"]},
            ],
            "suggestion": {"verdict": "WARN", "warnReason": "CONDITIONS_OF_USE",
                           "because": "The printed number has no unit, so neither reading is stated in plain words. Until SFDA confirms, the safe choice is a warning that shows the printed value rather than a pass or a fail.",
                           "userMessage": "SFDA prints this limit as a bare number with no unit; check the allowed concentration with SFDA before relying on it."},
            "ifApproved": f"These {len(bare)} rules stay as they are now: a warning that shows SFDA's printed figure, never a pass or fail on the concentration.",
            "example": {"product": "Sunscreen with 4% avobenzone", "result": "WARN"},
            "cardIds": [c["id"] for c in bare],
            "createdAt": CREATED_AT,
        },
        {
            "id": "sa-q-colorant-positive-list",
            "market": "SA_SFDA",
            "subject": "Colorants not on SFDA's allowed list",
            "question": "SFDA publishes a list of \"Colorants Allowed in Cosmetics Products\", but neither the list nor the Implementing Regulation (Article Four: SFDA publishes the banned and restricted substances) says in plain words that colorants not on it are forbidden (the EU and Turkey say so in their regulation's articles). Should a colour index number (\"CI 12345\") that is not on SFDA's list FAIL, as in the EU?",
            "lawSays": [
                {"quote": LIST_TITLE["colorants"], "citation": f"{CITE} Allowed Colorants List (title of every page)", "url": url["colorants"]},
            ],
            "suggestion": {"verdict": "WARN", "warnReason": "UNLISTED",
                           "because": "The list is called \"allowed\", which suggests a positive list, but no Saudi text we can read says unlisted colorants are banned. SFDA.CO/GSO 1943, which may say so, is a paid standard we did not use.",
                           "userMessage": "This colour index number is not on SFDA's list of allowed colorants; check with SFDA whether it may be used."},
            "ifApproved": "An unlisted CI number WARNs in Saudi Arabia (today it raises nothing). Listed colorants keep their own rules.",
            "example": {"product": "Lipstick with CI 12100", "result": "WARN"},
            "cardIds": [c["id"] for c in cards if c["id"].startswith("sa-colorants-")],
            "createdAt": CREATED_AT,
        },
        {
            "id": "sa-q-preservative-uv-positive-lists",
            "market": "SA_SFDA",
            "subject": "Preservatives and UV filters not on SFDA's allowed lists",
            "question": "SFDA also publishes lists of allowed preservatives and allowed UV filters. The checker can't tell from an ingredient list which ingredient is there to preserve the product or to filter UV, and no Saudi text we can read says unlisted ones are banned. Should this stay unchecked (listed under \"Not checked\")?",
            "lawSays": [
                {"quote": LIST_TITLE["preservatives"], "citation": f"{CITE} Allowed Preservatives List (title of every page)", "url": url["preservatives"]},
                {"quote": LIST_TITLE["uv"], "citation": f"{CITE} Allowed UV Filters List (title of every page)", "url": url["uv"]},
            ],
            "suggestion": {"verdict": "NOT_CHECKED",
                           "because": "The rule would depend on why an ingredient is in the product, which a label doesn't say, and the Saudi text doesn't state it in plain words.",
                           "userMessage": "Not checked for Saudi Arabia: whether a preservative or UV filter that is not on SFDA's allowed lists is used for that purpose."},
            "ifApproved": "Saudi Arabia's \"Not checked\" list keeps its line on unlisted preservatives and UV filters. The listed entries' rules don't change.",
            "example": {"product": "Cream preserved with an ingredient that is not on SFDA's preservatives list", "result": "No finding for it; listed under \"Not checked for this market\""},
            "cardIds": [c["id"] for c in cards if c["id"].startswith(("sa-preservatives-", "sa-uv-"))],
            "createdAt": CREATED_AT,
        },
    ]
    # An ingredient both prohibited and allowed with a limit (SFDA added the EU's 2025 bans without
    # removing the old entries).
    pro_cas = collections.defaultdict(list)
    for c in cards:
        # Plain bans SFDA took from the EU's 2024-2025 amendments (II/1725 on); older overlaps are the
        # EU's own (a ban "with the exception of" a restricted use).
        if c["id"].startswith("sa-prohibited-") and "condition" not in c and int(re.match(r"\d+", c["id"].split("-")[2]).group()) >= 1725:
            for x in re.findall(r"CAS ([^)]*)\)", c["text"])[:1]:
                for cas in CAS_RE.findall(x):
                    pro_cas[cas].append(c["id"])
    clashes = []
    for c in cards:
        if c["id"].startswith("sa-prohibited-"):
            continue
        cas = set(CAS_RE.findall((re.findall(r"CAS ([^)]*)\)", c["text"]) or [""])[0]))
        hits = sorted({p for x in cas for p in pro_cas.get(x, [])})
        if hits and not c["target"].lower().endswith("(nano)"):
            clashes.append((c, hits))
    if clashes:
        ids = sorted({c["id"] for c, _ in clashes} | {h for _, hs in clashes for h in hs})
        listing = "; ".join(f"{c['target']} ({c['citation'].split(CITE + ' ')[1]} and {', '.join(by_id[h]['citation'].split(CITE + ' ')[1] for h in hs)})" for c, hs in clashes)
        c0, h0 = clashes[0]
        items.append({
            "id": "sa-q-prohibited-and-allowed",
            "market": "SA_SFDA",
            "subject": "Ingredients on both the prohibited list and an allowed or restricted list",
            "question": f"SFDA's prohibited list now includes ingredients the EU banned in 2025, but SFDA's other lists still allow them with limits: {listing}. The EU removed the allowed entry when it added the ban; SFDA kept both. Which applies? The checker now shows both findings, so the product FAILs.",
            "lawSays": [
                {"quote": by_id[h0[0]]["sourceQuotes"][0], "citation": by_id[h0[0]]["citation"], "url": url["prohibited"]},
                {"quote": c0["sourceQuotes"][0], "citation": c0["citation"], "url": by_id[c0["id"]]["sourceUrl"]},
            ],
            "suggestion": {"verdict": "FAIL",
                           "because": "The prohibition is the later entry (SFDA added these bans after the allowed entries, following the EU's 2025 changes), and a ban outranks a limit.",
                           "userMessage": "This ingredient is on SFDA's prohibited list (it also appears on an older SFDA allowed list)."},
            "ifApproved": "Nothing changes in the result (FAIL); the allowed-list entries are marked as superseded in the review notes.",
            "example": {"product": f"Product with {c0['target']}", "result": "FAIL"},
            "cardIds": ids,
            "createdAt": CREATED_AT,
        })
    haram = [c for c in cards if c["id"] == "sa-prohibited-1752"]
    if haram:
        items.append({
            "id": "sa-q-haram-animal-substances",
            "market": "SA_SFDA",
            "subject": "Substances from animals that are Haram (prohibited list 1752)",
            "question": "SFDA's prohibited list bans substances derived from animals that are Haram to eat (pigs, donkeys, dogs and others). An ingredient list rarely says which animal an ingredient comes from (e.g. collagen, gelatin, keratin, glycerin can be animal or plant derived). Should the checker leave this to manual review (listed under \"Not checked\") rather than guess from ingredient names?",
            "lawSays": [{"quote": haram[0]["sourceQuotes"][0], "citation": haram[0]["citation"], "url": url["prohibited"]}],
            "suggestion": {"verdict": "NOT_CHECKED",
                           "because": "The ban is about the source of an ingredient, which INCI names don't show. Guessing would flag many plant-derived ingredients.",
                           "userMessage": "Not checked for Saudi Arabia: whether any ingredient is derived from an animal that is Haram (SFDA prohibited list 1752). Check supplier certificates."},
            "ifApproved": "The card stays as written (it matches no ingredient name) and the market's \"Not checked\" list keeps its line on Haram-derived ingredients.",
            "example": {"product": "Cream with collagen", "result": "No finding; listed under \"Not checked for this market\""},
            "cardIds": ["sa-prohibited-1752"],
            "createdAt": CREATED_AT,
        })
    return {"batch": "saudi", "title": "Saudi Arabia SFDA cosmetic ingredient lists: judgement calls", "items": items}


def main(src_dir, xhtml, out_dir, decisions_path):
    b = Build(src_dir, xhtml)
    colorant_cas = frozenset(CAS_RE.findall(" ".join(
        join_lines(r["lines"][b.tables["colorants"][0].index("CAS Number")]) for r in b.tables["colorants"][1])))
    per = {key: b.build(key, colorant_cas if key == "uv" else frozenset()) for key in LISTS}
    cards = [c for cs in per.values() for c in cs]
    ids = [c["id"] for c in cards]
    dupes = sorted({x for x in ids if ids.count(x) > 1})
    if dupes:
        sys.exit(f"duplicate ids: {dupes}")
    with open(os.path.join(out_dir, "rules.json"), "w", encoding="utf-8") as fh:
        json.dump(cards, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(decisions_path, "w", encoding="utf-8") as fh:
        json.dump(decisions(cards), fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    with open(os.path.join(out_dir, "parse-report.md"), "w", encoding="utf-8") as fh:
        fh.write("# Saudi Arabia SFDA ingredient lists: parse report (generated by scripts/ingest_saudi_rules.py)\n\n")
        fh.write(f"Cards: {', '.join(f'{k} {len(v)}' for k, v in per.items())} (total {len(cards)}).\n")
        fh.write(f"Names dropped because the contract would not find them in the saved sources: {b.names_dropped}.\n")
        for k, cs in per.items():
            fh.write(f"- {k}: structured limit {sum(bool(c.get('limits')) for c in cs)}; "
                     f"banned with a condition (WARN) {sum('condition' in c for c in cs)}; "
                     f"ALLOWED {sum(c['ruleStatus'] == 'ALLOWED' for c in cs)}\n")
        for k in sorted(k for k in b.report if b.report[k]):
            fh.write(f"\n## {k} ({len(b.report[k])})\n\n")
            fh.writelines(f"- {x}\n" for x in b.report[k])
    print(f"{', '.join(f'{k} {len(v)}' for k, v in per.items())}: {len(cards)} cards; names dropped {b.names_dropped}")


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
