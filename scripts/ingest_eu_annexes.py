#!/usr/bin/env python3
"""
Parse EU Cosmetics Regulation (EC) No 1223/2009 Annexes II-VI into rule cards.

Usage: python3 -I scripts/ingest_eu_annexes.py <consolidated.xhtml> <out_dir>
Writes <out_dir>/annex-ii.json ... annex-vi.json and <out_dir>/review.md.

Source: the consolidated text 02009R1223-20260518 (EUR-Lex, via the Publications Office
Cellar, application/xhtml+xml). The tables are HTML, read by scripts/eu_tables.py.

The readings are the ones approved for ASEAN (the ASEAN annexes are built on the EU's), and
the helpers are imported from the ASEAN scripts so both markets read the same wording the
same way:
- Annex II: a ban; a ban with a condition ("when used ...", "with the exception of ...")
  matches on the name before the condition and WARNs (BANNED_WITH_EXCEPTION).
- Annex III: structured limits only when unambiguous (one %, or one % per leave-on /
  rinse-off line); everything else WARNs with the full official conditions.
- Annex IV: "Not to be used in eye products" -> not eye products; "Not to be used in
  products applied on mucous membranes" -> not lip, eye or oral products; "Rinse-off
  products" -> rinse-off only. ALLOWED when no column limits it. Unlisted CI numbers FAIL
  through the market's positive list (Article 14(1)(c)), except in hair dyes.
- Annex V / VI: the highest plain % is a cap (FAIL above it). An entry footnoted to another
  annex for other uses has no cap (the limit depends on purpose), except UV filters that
  are also colorants (zinc oxide, titanium dioxide): their cap binds in sunscreens only.
Only the Python standard library is used.
"""
import json
import os
import re
import sys
from datetime import date

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import eu_tables  # noqa: E402
import ingest_asean_annex_ii as A2  # noqa: E402
import ingest_asean_annex_iii as A3  # noqa: E402
import ingest_asean_annex_iv_vi_vii as A4  # noqa: E402

CELEX = "02009R1223-20260518"
SOURCE_URL = f"https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:{CELEX}"
EFFECTIVE_DATE = "2026-05-18"
CITE = "EU 1223/2009 Annex"
TODAY = date.today().isoformat()
REF_RE = re.compile(r"^\d+[a-z]?$")
FOOTNOTE_MARK_RE = re.compile(r"\((\d{1,2})\)")
FOOTNOTE_TEXT_RE = re.compile(r"\((\d{1,2})\)\s*(.*?)(?=\s\(\d{1,2}\)\s|$)", re.S)
TRAILING_MARKS_RE = re.compile(r"(\s*\(\d{1,2}\))+\s*$")
t = eu_tables.text


def ref_of(row):
    """The entry's reference number. One entry is printed "345." (with a full stop)."""
    return re.sub(r"^(\d+[a-z]?)\.$", r"\1", t(row[0]))


def entries(rows, ncols):
    """Group rows by reference number; rows with no ref continue the entry above."""
    out, footnotes, current = {}, {}, None
    for row in rows[3:]:
        ref = ref_of(row)
        if REF_RE.match(ref):
            current = out.setdefault(ref, [[] for _ in range(ncols)])
        elif re.match(r"^\(\d{1,2}\)", ref):
            footnotes.update({k: v.strip() for k, v in FOOTNOTE_TEXT_RE.findall(ref)})
            continue
        elif not any(t(c) for c in row[1:]) or ref.startswith("—"):
            continue
        if current is None:
            continue
        for i, cell in enumerate(row[:ncols]):
            for line in cell:
                if line not in current[i]:
                    current[i].append(line)
    return out, footnotes


def multi_row_refs(rows, col=1):
    """Entries whose name column is printed over several table rows (one substance per row,
    each with its own CAS number): joined, the names are a list, not one printed name."""
    count = {}
    for row in rows[3:]:
        ref = ref_of(row)
        if REF_RE.match(ref) and len(row) > col and t(row[col]):
            count[ref] = count.get(ref, 0) + 1
    return {ref for ref, n in count.items() if n > 1}


def quote_of(name_lines):
    """The entry's first name line, as printed, for the provenance test."""
    return TRAILING_MARKS_RE.sub("", name_lines[0]).strip() if name_lines else ""


def limit_quotes(lines):
    """The maximum-concentration cell's lines that state a number, as printed: the quotes a limit is
    checked against (the rule contract's LIMIT_IN_QUOTE)."""
    return [x for x in lines if re.search(r"\d", x)]


def add_quotes(card, lines):
    card["sourceQuotes"] += [x for x in lines if x not in card["sourceQuotes"]]


def base_card(annex, ref, target, aliases, status, text, quote):
    return {
        "id": f"eu-{annex.lower()}-{ref.lower()}",
        "markets": ["EU_1223"],
        "kind": "INGREDIENT",
        "target": target,
        "aliases": [a for a in aliases if a and a != target],
        "ruleStatus": status,
        "citation": f"{CITE} {annex}/{ref}",
        "text": text,
        "sourceUrl": SOURCE_URL,
        "effectiveDate": EFFECTIVE_DATE,
        "lastVerified": TODAY,
        "sourceQuotes": [quote] if quote else [],
    }


def deleted(lines):
    return not lines or re.search(r"(?i)^(deleted|entry deleted|moved)", t(lines))


# ---------------------------------------------------------------- Annex II

DASHES_RE = re.compile(r"^[-–—\s]+$")  # a separator line printed in a name cell, not a name

# Aliases the ASEAN helper derives wrongly from these entries' printed names (checked against the
# consolidated text): dropped, each with the reason. The target and the other aliases stay.
II_DROPPED_ALIASES = {
    "234": ('"[1]" here is part of the chemical name ("[3,2-c][1]benzopyran"), not a CAS link',
            lambda a: "[3,2-c]- benzopyran" in a),
    "358": ('removing "(INN)" inside the list of examples gives a name not printed',
            lambda a: a.startswith("Furocoumarines (")),
    "1623": ('the source prints "Amisulbrom (ISO)3-(..." with no space; without the marker two names run together',
             lambda a: a.startswith("Amisulbrom3-")),
    "1636": ('"and its sodium [2]" / "and ammonium [3] salts" are fragments of one name printed over three rows',
             lambda a: a.startswith("and ")),
}

def annex_ii(rows, report):
    data, _ = entries(rows, 4)
    multi = multi_row_refs(rows)
    cards, conditional = [], 0
    for ref, (a, b, c, d) in data.items():
        if deleted(b):
            report["II deleted"].append(ref)
            continue
        if ref in A2.GROUP_REFS:
            report["II category entries (notCovered)"].append(ref)
            continue
        name = "; ".join(TRAILING_MARKS_RE.sub("", x).strip() for x in b)
        _, is_conditional = A2.split_condition(name)
        cas = " / ".join(c) or "-"
        aliases, target = [x for x in A2.aliases_for(name, ref) if not DASHES_RE.match(x)], name
        if ref in II_DROPPED_ALIASES:
            why, drop = II_DROPPED_ALIASES[ref]
            report["II aliases dropped"] += [f"{ref}: {x} ({why})" for x in aliases if drop(x)]
            aliases = [x for x in aliases if not drop(x)]
        if ref in multi or len(b) > 1:
            # Several rows (one substance per row) or lines (synonyms, a condition): the first printed
            # name is the target. Each name stays an alias; the lines joined with "; " are not a
            # printed name, so neither they nor aliases built from them are kept.
            target = re.sub(r"\s*\[\d+\]", "", quote_of(b)).strip(" ;")
            aliases = [x for x in aliases if ";" not in x]
            report["II name over several rows or lines (target = first name)"].append(f"{ref}: {target}")
        card = base_card("II", ref, target, aliases, "BANNED",
                         f"{name} must not form part of the composition of cosmetic products in the EU (CAS {cas}).",
                         quote_of(b))
        if is_conditional:
            card["condition"] = name
            conditional += 1
        cards.append(card)
    report["II conditional (WARN)"] = [str(conditional)]
    return cards


# ---------------------------------------------------------------- Annex III

def names_of(b, c):
    """Chemical names (b) and glossary/INCI names (c), footnote markers dropped."""
    out = []
    # A glossary cell can print two names separated by ", " ("... 2-pyridon, Piroctone Olamine").
    c = [p for line in c for p in re.split(r",\s+(?=[A-Z][a-z])", line)]
    for line in [*c, *b]:
        for piece in re.split(r";", line):
            piece = TRAILING_MARKS_RE.sub("", piece).strip()
            if piece and piece not in out and not re.fullmatch(r"[-–—]+", piece):
                out.append(piece)
    return out


def annex_iii(rows, report):
    data, footnotes = entries(rows, 9)
    cards = []
    for ref, (a, b, c, d, e, f, g, h, i) in data.items():
        if deleted(b):
            report["III deleted"].append(ref)
            continue
        names = names_of(b, c)
        target = A3.clean_name(names[0])
        cols = {"f": t(f), "g": t(g), "h": t(h), "i": t(i)}
        parts = [f"{target} is restricted in the EU (CAS {' / '.join(d) or '-'})."]
        if cols["f"]:
            parts.append(f"Field of application: {cols['f']}.")
        if cols["g"]:
            parts.append(f"Maximum concentration: {cols['g']}.")
        if cols["h"]:
            parts.append(f"Other limitations: {cols['h']}.")
        if cols["i"]:
            parts.append(f"Label warnings: {cols['i']}.")
        card = base_card("III", ref, target, A3.aliases_for(names), "RESTRICTED", " ".join(parts), quote_of(b))
        add_quotes(card, limit_quotes(g))
        limits = A3.limits_from_text(cols["f"], cols["g"])
        if limits:
            card["limits"] = limits
        # The EU says "Oral products" where ASEAN says "oral hygiene products": same category.
        fields = A3.field_categories(re.sub(r"(?i)\boral products\b", "oral hygiene products", cols["f"]))
        if fields:
            card["fields"] = fields
        cards.append(card)
    report["III structured"] = [str(sum("limits" in c for c in cards))]
    report["III with fields"] = [str(sum("fields" in c for c in cards))]
    return cards


# ---------------------------------------------------------------- Annex IV

IV_EXCLUDED = {
    "not to be used in eye products": ["EYE_PRODUCT"],
    "not to be used in products applied on mucous membranes": ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"],
}


# The INCI name joins the colours printed "Capsanthin, capsorubin" with "/": in curated-aliases.json.
IV_CURATED = {"147": ("Capsanthin/capsorubin",)}


def annex_iv(rows, report):
    data, _ = entries(rows, 10)
    cards = []
    for ref, (a, b, c, d, e, f, g, h, i, j) in data.items():
        if deleted(b) and deleted(c):
            report["IV deleted"].append(ref)
            continue
        ci_raw = TRAILING_MARKS_RE.sub("", t(c)).strip()
        target, aliases, _slug = A4.iv_names(ci_raw)
        # Names not printed in Annex IV move to curated-aliases.json (verified in EU CosIng).
        aliases = [x for x in aliases if x not in IV_CURATED.get(ref, ())]
        chem = TRAILING_MARKS_RE.sub("", t(b)).strip()
        if chem and chem not in aliases and chem != target:
            aliases = [*aliases, chem]
        field, max_c, other, warn = t(g), t(h), t(i), t(j)
        parts = [f"{target} ({chem}; colour: {t(f) or '-'}) is a colorant allowed in the EU (Annex IV)."]
        if field:
            parts.append(f"Field of application: {field}.")
        if max_c:
            parts.append(f"Maximum concentration: {max_c}.")
        if other:
            parts.append(f"Other limitations: {other}.")
        if warn:
            parts.append(f"Label warnings: {warn}.")
        status = "ALLOWED" if not (field or max_c or other or warn) else "RESTRICTED"
        card = base_card("IV", ref, target, aliases, status, " ".join(parts), quote_of(b))
        add_quotes(card, limit_quotes(h))
        key = field.lower().strip(" .")
        if key in IV_EXCLUDED:
            card["excludedFields"] = IV_EXCLUDED[key]
        elif key == "rinse-off products":
            card["productTypes"] = ["RINSE_OFF"]
        elif field:
            report["IV field kept as text"].append(f"{ref} ({target}): {field[:80]}")
        m = re.fullmatch(r"(\d+(?:[.,]\d+)?)\s*%", max_c)
        if m:
            card["limits"] = [{"maxPct": float(m.group(1).replace(",", "."))}]
        elif max_c:
            report["IV limit kept as text"].append(f"{ref} ({target}): {max_c}")
        cards.append(card)
    return cards


# ---------------------------------------------------------------- Annex V / VI

def footnoted(b, c, footnotes):
    marks = set(FOOTNOTE_MARK_RE.findall(" ".join([*b, *c])))
    return {m: footnotes.get(m, "") for m in sorted(marks)}


CAS_RE = re.compile(r"\d{2,7}-\d{2}-\d")


def annex_v_vi(rows, annex, kind, report, colorant_cas=frozenset()):
    data, footnotes = entries(rows, 9)
    cards = []
    for ref, (a, b, c, d, e, f, g, h, i) in data.items():
        if deleted(b):
            report[f"{annex} deleted"].append(ref)
            continue
        names = A4.expand_aliases(names_of(b, c))
        if not names:
            report[f"{annex} no name"].append(ref)
            continue
        target = names[0]
        notes = footnoted(b, c, footnotes)
        other_uses = [n for n in notes.values() if re.search(r"(?i)\bsee Annex (III|IV|V|VI)\b", n)]
        # Also a colorant: footnoted to Annex IV, or the same CAS number is listed in Annex IV.
        colorant = any(re.search(r"(?i)colou?rant|Annex IV", n) for n in other_uses) or bool(
            set(CAS_RE.findall(" ".join(d))) & colorant_cas)
        field, max_c, other, warn = t(f), t(g), t(h), t(i)
        parts = [f"{target} is a {kind} allowed in the EU (Annex {annex}) (CAS {' / '.join(d) or '-'})."]
        if field:
            parts.append(f"Field of application: {field}.")
        if max_c:
            parts.append(f"Maximum concentration: {max_c}.")
        if other:
            parts.append(f"Other limitations: {other}.")
        if warn:
            parts.append(f"Label warnings: {warn}.")
        for n in other_uses:
            parts.append(f"Note: {n}")
        card = base_card(annex, ref, target, names[1:], "RESTRICTED", " ".join(parts), quote_of(b))
        add_quotes(card, limit_quotes(g))
        limits = A3.limits_from_text(field, max_c)
        cap = A4.cap_limit(re.sub(r"\s*\(\d{1,2}\)", "", max_c))
        if other_uses and not colorant:
            report[f"{annex} purpose-dependent (no cap)"].append(ref)
        elif colorant and cap is not None:
            card["limits"] = [{"maxPct": cap, "whenCategory": "SUNSCREEN"}]
            report[f"{annex} also a colorant (cap in sunscreens only)"].append(ref)
        elif limits:
            card["limits"] = limits
        elif cap is not None:
            rinse_only = re.fullmatch(r"(?i)(only for )?rinse-off products( only)?\.?", field)
            card["limits"] = [{**({"appliesTo": "RINSE_OFF"} if rinse_only else {}), "maxPct": cap}]
        elif max_c:
            report[f"{annex} limit kept as text"].append(f"{ref} ({target}): {max_c[:80]}")
        cards.append(card)
    return cards


# ---------------------------------------------------------------- main

CONTRACT_NOTES = """
## Rule contract (src/lib/evals/contract/markets/eu.ts)

- Quotes: each card quotes its first printed name line; Annex III/IV/V/VI cards also quote the
  lines of their maximum-concentration cell that state a number (the cell each limit is read from).
- Annex II target: an entry whose name is printed over several rows (one substance per row, each
  with its own CAS) or several lines (synonyms, a condition) has its first printed name as target.
  Every name stays an alias; the lines joined with "; " are not a printed name and are not kept as
  target or alias. The full wording stays in the card's text and condition.
- Name forms (eu.ts): Annex II aliases without the "(INN)" / "(ISO)" marker; Annex IV "CI nnnnn"
  printed as the bare number in the colour index column.
- Curated (curated-aliases.json, CosIng-verified by scripts/verify_eu_curated.py): IV/147
  "Capsanthin/capsorubin".
- Open, not changed (would change a card count): the source prints entry 345 as "345." (with a
  dot), so "Pyrethrum album L. and its galenical preparations" is read as part of II/344 and has
  no card of its own; it is an alias of II/344 (citation II/344, should be II/345).
"""

def main(src, out_dir):
    tables = eu_tables.load_tables(src)
    report = {k: [] for k in [
        "II deleted", "II category entries (notCovered)", "II name over several rows or lines (target = first name)", "II aliases dropped", "III deleted", "IV deleted",
        "IV field kept as text", "IV limit kept as text", "V deleted", "VI deleted", "V no name", "VI no name",
        "V purpose-dependent (no cap)", "VI purpose-dependent (no cap)",
        "V also a colorant (cap in sunscreens only)", "VI also a colorant (cap in sunscreens only)",
        "V limit kept as text", "VI limit kept as text"]}
    ii = annex_ii(next(r for r in tables if len(r) > 1000), report)  # Annex II: the only table this long
    iii = annex_iii(next(r for r in tables if len(r) > 3 and "Name of Common Ingredients Glossary" in " ".join(t(c) for c in r[1])
                         and len(r) > 500), report)
    iv_rows = next(r for r in tables if len(r) > 3 and "Colour index Number" in " ".join(t(c) for c in r[1]))
    iv = annex_iv(iv_rows, report)
    iv_cas = frozenset(CAS_RE.findall(" ".join(t(r[3]) for r in iv_rows[3:])))
    v = annex_v_vi(next(r for r in tables if len(r) > 3 and t(r[3][1]).startswith("Benzoic acid")), "V", "preservative", report)
    vi = annex_v_vi(next(r for r in tables if len(r) > 3 and "INN/XAN" in " ".join(t(c) for c in r[1])), "VI", "UV filter", report, iv_cas)
    total = 0
    for name, cards in (("ii", ii), ("iii", iii), ("iv", iv), ("v", v), ("vi", vi)):
        ids = [c["id"] for c in cards]
        dupes = sorted({x for x in ids if ids.count(x) > 1})
        if dupes:
            sys.exit(f"duplicate ids in annex {name}: {dupes}")
        with open(os.path.join(out_dir, f"annex-{name}.json"), "w", encoding="utf-8") as fh:
            json.dump(cards, fh, ensure_ascii=False, indent=1)
        total += len(cards)
    with open(os.path.join(out_dir, "review.md"), "w", encoding="utf-8") as fh:
        fh.write(f"# EU 1223/2009 Annexes II-VI parse report (consolidated {EFFECTIVE_DATE}, {CELEX})\n\n")
        fh.write(f"Cards: II {len(ii)}, III {len(iii)}, IV {len(iv)}, V {len(v)}, VI {len(vi)} (total {total}).\n\n")
        fh.write(f"- IV ALLOWED (no column limits it): {sum(c['ruleStatus'] == 'ALLOWED' for c in iv)}\n")
        for annex, cards in (("IV", iv), ("V", v), ("VI", vi)):
            fh.write(f"- {annex} with a structured cap: {sum('limits' in c for c in cards)}\n")
        fh.write(CONTRACT_NOTES)
        for k, items in report.items():
            fh.write(f"\n## {k} ({len(items) if not (len(items) == 1 and items[0].isdigit()) else items[0]})\n\n")
            if not (len(items) == 1 and items[0].isdigit()):
                fh.writelines(f"- {x}\n" for x in items)
    print(f"II {len(ii)}, III {len(iii)}, IV {len(iv)}, V {len(v)}, VI {len(vi)}: {total} cards")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
