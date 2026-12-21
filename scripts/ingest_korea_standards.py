#!/usr/bin/env python3
"""Build South Korea (KR_MFDS) ingredient rule cards.

Source: MFDS Regulation on Safety Standards for Cosmetics (화장품 안전기준 등에 관한 규정),
MFDS Notice 2026-19 (in force 2026-03-18), law.go.kr annexes saved as HWPX in
data/sources/korea/: annex1.hwpx (사용할 수 없는 원료, banned) and annex2.hwpx (사용상의 제한이
필요한 원료, restricted: preservatives, UV filters, hair dyes, other).

Names are Korean with CAS numbers. English/INCI aliases come from rule cards that carry the
same CAS number (ASEAN Annex II/III/VI/VII, China STSC Table 1), plus a short curated list.

Limits are structured when the official text has a simple form (a single %, rinse-off /
leave-on, oxidative / non-oxidative hair dye, hair or nail products only, "other products",
not on mucosa or lips). Anything else keeps the full official text and gives WARN.

Rule contract (src/lib/evals/contract): every inline name must be printed in the saved sources
(data/sources/korea, plus data/sources/asean and data/sources/china for CAS-bridged names).
Bridged names the other cards rewrote (e.g. "(INN)" or "(CAS No. ...)" removed) are kept when the
documented "(INN) and its salts" form is printed, otherwise dropped and listed in review.md.
Curated names (CURATED, checked against EU CosIng) go to curated-aliases.json, not inline.

Outputs: data/rules/korea/annex-1.json, annex-2.json, curated-aliases.json, review.md
Run: python3 -I scripts/ingest_korea_standards.py
"""
import json
import pathlib
import re
import subprocess
import sys
import unicodedata
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from korea_hwpx_tables import blocks  # noqa: E402

SRC = ROOT / "data/sources/korea"
OUT = ROOT / "data/rules/korea"
KR = "Korea MFDS Safety Standards"
URL = "https://www.law.go.kr/행정규칙/화장품안전기준등에관한규정"
VERIFIED = "2026-12-18"
MUCOSA = ["LIP_PRODUCT", "EYE_PRODUCT", "ORAL_HYGIENE"]
DYES = ["HAIR_DYE_OXIDATIVE", "HAIR_DYE_NON_OXIDATIVE"]
SECTIONS = ["Preservatives", "UV filters", "Hair dyes", "Other"]
CAS_RE = re.compile(r"\b\d{2,7}-\d\d-\d\b")

# English names for entries the CAS bridge does not reach. Every name here is an INCI name
# in EU CosIng whose CAS number matches the Korean entry (checked 2026-12-18), or, where the
# Korean entry gives no CAS, an INCI name the Korean entry names. Re-check with
# scripts/verify_korea_curated.py before adding any.
CURATED = {
    "우레아": ["Urea"],
    "페녹시에탄올": ["Phenoxyethanol"],
    "메칠이소치아졸리논": ["Methylisothiazolinone"],
    "에칠헥실메톡시신나메이트": ["Ethylhexyl Methoxycinnamate", "Octinoxate"],
    "호모살레이트": ["Homosalate"],
    "옥토크릴렌": ["Octocrylene"],
    "레조시놀": ["Resorcinol"],
    "톨루엔": ["Toluene"],
    "p-페닐렌디아민": ["p-Phenylenediamine"],
    "클로로포름": ["Chloroform"],
    "징크피리치온": ["Zinc Pyrithione"],
    "벤제토늄클로라이드": ["Benzethonium Chloride"],
    "소르빅애씨드(헥사-2,4-디에노익 애씨드) 및 그 염류": ["Sorbic Acid", "Potassium Sorbate", "Sodium Sorbate", "Calcium Sorbate"],
    # Annex 1 quality-conditional entries (WARN): label names
    "과산화물가가 20mmol/L을 초과하는 d-리모넨": ["d-Limonene"],
    "과산화물가가 20mmol/L을 초과하는 dl-리모넨": ["Limonene", "dl-Limonene"],
    "과산화물가가 20mmol/L을 초과하는 l-리모넨": ["l-Limonene"],
    # Annex 2 entries with no CAS match in other lists (standard INCI names)
    "디아졸리디닐우레아": ["Diazolidinyl Urea"],
    "메칠클로로이소치아졸리논과 메칠이소치아졸리논 혼합물(염화마그네슘과 질산마그네슘 포함)": ["Methylchloroisothiazolinone"],
    "무기설파이트 및 하이드로젠설파이트류": ["Sodium Sulfite", "Sodium Bisulfite", "Sodium Metabisulfite", "Potassium Sulfite", "Potassium Metabisulfite", "Ammonium Bisulfite"],
    "세틸피리디늄클로라이드": ["Cetylpyridinium Chloride"],
    "소듐라우로일사코시네이트": ["Sodium Lauroyl Sarcosinate"],
    "알킬이소퀴놀리늄브로마이드": ["Lauryl Isoquinolinium Bromide"],
    "엠디엠하이단토인": ["MDM Hydantoin"],
    "운데실레닉애씨드 및 그 염류 및 모노에탄올아마이드": ["Undecylenic Acid"],
    "폴리(1-헥사메칠렌바이구아니드)에이치씨엘": ["Polyaminopropyl Biguanide", "Polyhexamethylene Biguanide Hydrochloride"],
    "피록톤올아민(1-하이드록시-4-메칠-6(2,4,4-트리메칠펜틸)2-피리돈 및 그 모노에탄올아민염)": ["Piroctone Olamine"],
    "드로메트리졸": ["Drometrizole"],
    "디갈로일트리올리에이트": ["Digalloyl Trioleate"],
    "디소듐페닐디벤즈이미다졸테트라설포네이트": ["Disodium Phenyl Dibenzimidazole Tetrasulfonate"],
    "디에칠헥실부타미도트리아존": ["Diethylhexyl Butamido Triazone"],
    "멘틸안트라닐레이트": ["Menthyl Anthranilate"],
    "벤조페논-4": ["Benzophenone-4"],
    "벤조페논-8(디옥시벤존)": ["Benzophenone-8"],
    "비스에칠헥실옥시페놀메톡시페닐트리아진": ["Bis-Ethylhexyloxyphenol Methoxyphenyl Triazine"],
    "시녹세이트": ["Cinoxate"],
    "에칠디하이드록시프로필파바": ["Ethyl Dihydroxypropyl PABA"],
    "티이에이-살리실레이트": ["TEA-Salicylate"],
    "티타늄디옥사이드": ["Titanium Dioxide"],
    "m-아미노페놀": ["m-Aminophenol"],
    "염산 2,4-디아미노페녹시에탄올": ["2,4-Diaminophenoxyethanol HCl"],
    "염산 p-페닐렌디아민": ["p-Phenylenediamine HCl"],
    "염산 히드록시프로필비스(N-히드록시에칠-p-페닐렌디아민)": ["Hydroxypropyl Bis(N-Hydroxyethyl-p-Phenylenediamine) HCl"],
    "톨루엔-2,5-디아민": ["Toluene-2,5-Diamine"],
    "N-페닐-p-페닐렌디아민 및 그 염류": ["N-Phenyl-p-Phenylenediamine"],
    "피크라민산": ["Picramic Acid"],
    "피크라민산 나트륨": ["Sodium Picramate"],
    "황산 톨루엔-2,5-디아민": ["Toluene-2,5-Diamine Sulfate"],
    "황산 p-페닐렌디아민": ["p-Phenylenediamine Sulfate"],
    "황산 m-아미노페놀": ["m-Aminophenol Sulfate"],
    "황산 p-아미노페놀": ["p-Aminophenol Sulfate"],
    "황산 p-메칠아미노페놀": ["p-Methylaminophenol Sulfate"],
    "몰식자산": ["Gallic Acid"],
    "과산화수소수": ["Hydrogen Peroxide"],
    "과황산나트륨": ["Sodium Persulfate"],
    "황산은": ["Silver Sulfate"],
    "헨나(Lawsonia Inermis)엽가루": ["Henna"],
    "노녹시놀-9": ["Nonoxynol-9"],
    "사이클로펜타실록세인": ["Cyclopentasiloxane"],
    "시스테인, 아세틸시스테인 및 그 염류": ["Cysteine", "Acetyl Cysteine"],
    "알란토인클로로하이드록시알루미늄(알클록사)": ["Alcloxa"],
    "알에이치(또는 에스에이치) 올리고펩타이드-1(상피세포성장인자)": ["rh-Oligopeptide-1"],
    "트리알킬아민, 트리알칸올아민 및 그 염류": ["Triethanolamine", "Triisopropanolamine"],
    "폴리아크릴아마이드류": ["Polyacrylamide"],
    "메칠 2-옥티노에이트(메칠헵틴카보네이트)": ["Methyl 2-Octynoate"],
    "메칠옥틴카보네이트(메칠논-2-이노에이트)": ["Methyl Octine Carbonate"],
    "아세틸헥사메칠인단": ["Acetyl Hexamethyl Indan"],
    "아세틸헥사메칠테트라린": ["Acetyl Hexamethyl Tetralin"],
    "아밀시클로펜테논": ["Amylcyclopentenone"],
    "알릴헵틴카보네이트": ["Allyl Heptine Carbonate"],
    "이소사이클로제라니올": ["Isocyclogeraniol"],
    "페릴알데하이드": ["Perillaldehyde"],
    "트랜스-2-헥세날": ["trans-2-Hexenal"],
    "2-헥실리덴사이클로펜타논": ["2-Hexylidene Cyclopentanone"],
}

# ---- Saved-source text, read and normalised as the rule contract does (source-text.ts) ----
BRIDGE_SOURCES = ["data/sources/korea", "data/sources/asean", "data/sources/china"]


def contract_norm(t: str) -> str:
    t = unicodedata.normalize("NFKC", t).lower()
    t = re.sub(r"[‘’ʼ′]", "'", t)
    t = re.sub(r"[“”″]", '"', t)
    t = re.sub(r"[-‐‑‒–—―−]", "", t)
    t = re.sub(r"[\u0000-\u001f\u007f\u00ad\u200b-\u200d\ufeff]", "", t)
    return re.sub(r"\s+", "", t)


def _strip_tags(t: str) -> str:
    t = re.sub(r"<[^>]+>", " ", t)
    t = t.replace("&nbsp;", " ").replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
    t = re.sub(r"&#39;|&apos;", "'", t)
    t = re.sub(r"&#x([0-9a-fA-F]+);", lambda m: chr(int(m.group(1), 16)), t)
    t = re.sub(r"&#(\d+);", lambda m: chr(int(m.group(1))), t)
    return t.replace("&amp;", "&")


def _unzip(f, part):
    try:
        with zipfile.ZipFile(f) as z:
            return z.read(part).decode("utf8")
    except (KeyError, zipfile.BadZipFile):
        return ""


def _file_text(f: pathlib.Path):
    ext = f.suffix.lower()
    if ext in (".txt", ".md"):
        return f.read_text("utf8")
    if ext in (".xml", ".xhtml", ".html", ".htm"):
        return _strip_tags(f.read_text("utf8"))
    if ext == ".pdf":
        out = [subprocess.run(["pdftotext", m, str(f), "-"], capture_output=True, text=True, check=True).stdout
               for m in ("-layout", "-raw")]
        return "\n".join(out).replace("\uf061", "α").replace("\uf062", "β")
    if ext == ".xlsx":
        return _strip_tags(_unzip(f, "xl/sharedStrings.xml") + " " + _unzip(f, "xl/worksheets/sheet1.xml"))
    if ext == ".docx":
        return _strip_tags(_unzip(f, "word/document.xml"))
    if ext == ".hwpx":
        return _strip_tags(_unzip(f, "Contents/section0.xml"))
    return None


def source_text(dirs) -> str:
    files = sorted(p for d in dirs for p in ([ROOT / d] if (ROOT / d).is_file() else (ROOT / d).rglob("*")) if p.is_file())
    return "\u0001".join(contract_norm(t) for t in (_file_text(p) for p in files) if t is not None)


# The one documented print form (contract nameForms in src/lib/evals/contract/markets/korea.ts):
# ASEAN Annex II prints "Guanethidine (INN) and its salts"; the ASEAN card drops "(INN)".
INN_FORM = (re.compile(r"^(\S.*?) and its salts$"), r"\1 (INN) and its salts")


def in_source(text: str, name: str) -> bool:
    if contract_norm(name) in text:
        return True
    rx, to = INN_FORM
    return bool(rx.match(name)) and contract_norm(rx.sub(to, name)) in text


# Scope words in the limit text -> (kind, values)
SCOPES = [
    (r"^사용 후 씻어내지 않는 제품(류)?$", ("type", ["LEAVE_ON"])),
    (r"^사용 후 씻어내는 제품(류)?$", ("type", ["RINSE_OFF"])),
    (r"^비산화염모제$", ("cat", ["HAIR_DYE_NON_OXIDATIVE"])),
    (r"^산화염모제$", ("cat", ["HAIR_DYE_OXIDATIVE"])),
    (r"^두발용 ?제품(류)?$", ("cat", ["HAIR_CARE", "HAIR_WAVING_STRAIGHTENING"])),
    (r"^손발톱용 제품류$", ("cat", ["NAIL_PRODUCT", "ARTIFICIAL_NAIL_SYSTEM"])),
    (r"^염모제\(탈염ᆞ탈색 포함\)$", ("cat", DYES)),
    (r"^기타 ?제품$", ("other", [])),
]
# Annex 1 entries banned only above a threshold or when a quality standard is not met
QUALIFIED = re.compile(r"초과하는|초과하여|적합하지 않은|에 남아있는")
OTHER_BANNED = re.compile(r"기타 ?(제품|목적)에(는)? 사용금지")


def nfkc(s: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s)).strip()


def cas_bridge():
    """(CAS set, English names) for every card that states CAS numbers in its text."""
    files = ["asean/annex-ii", "asean/annex-iii", "asean/annex-vi", "asean/annex-vii", "china/stsc-table-1"]
    bridge = []
    for f in files:
        for c in json.loads((ROOT / f"data/rules/{f}.json").read_text()):
            names = {n for n in [c["target"], *c.get("aliases", [])]
                     if n.isascii() and len(n) < 80 and n.count("(") == n.count(")")
                     and not re.search(r"\bCAS\b|\bNo\.", n)}
            found = frozenset(CAS_RE.findall(c.get("text", "")))
            if found and names:
                bridge.append((found, names))
    return bridge


GROUP_NAME = re.compile(r"염류|화합물|에스텔|유도체|류$")


def bridged_names(bridge, name, cas):
    """English names of source cards that cover the same substances as the Korean entry.
    A source card is used when all its CAS numbers are in the entry, or when the entry is
    itself a group ("... 및 그 염류") whose CAS numbers all fall inside the source card.
    A single-salt entry (e.g. TEA-salicylate) never takes a whole group card's names."""
    k = set(cas)
    if not k:
        return set()
    group = bool(GROUP_NAME.search(name))
    out = set()
    for s, names in bridge:
        if s <= k or (group and k <= s):
            out |= names
    return out


def has_footnote(s: str) -> bool:
    """A trailing '1)' is the footnote marker only when it does not close a parenthesis
    ("α-다마스콘(시스-로즈 케톤-1)" keeps it)."""
    s = s.strip()
    return s.endswith("1)") and s.count(")") > s.count("(")


def drop_footnote(s: str) -> str:
    s = s.strip()
    return s[:-2].strip() if has_footnote(s) else s


def clean_name(raw: str) -> str:
    """Cell text -> citation name: first line, footnote marker '1)' removed."""
    return drop_footnote(nfkc(raw.split("\n")[0].replace("┐", "").replace("┃", "").replace("┘", "")))


def korean_aliases(raw: str):
    """Spellings of a Korean entry: the name, its parenthetical synonyms, group stems, examples."""
    out = set()
    for line in raw.split("\n"):
        line = drop_footnote(nfkc(re.sub(r"[┐┃┘]|의 합계량", "", line)))
        if not line or line.startswith("("):
            continue
        out.add(line)
        base = re.sub(r"\(.*\)$", "", line).strip()
        out.add(base)
        # parentheticals that close a word only: "피누스(Pinus)속" is not a synonym
        for inner in re.findall(r"\(([^()]*(?:\([^()]*\)[^()]*)*)\)(?=$|[\s,])", line):
            if "예 :" in inner or "예:" in inner:
                out.update(x.strip() for x in re.split(r"[,과]| 및 ", inner.split(":", 1)[1]) if x.strip())
            elif not re.search(r"다만|제외|로서만|사용|포함|합계|함유|고시", inner):
                out.update(x.strip() for x in re.split(r",(?!\d)", inner) if x.strip())
        for stem_re in (r" 및 그 (염류|화합물|에스텔|유도체).*$", r", 그 염류.*$", r" 및 그 염류.*$"):
            stem = re.sub(stem_re, "", base).strip()
            if stem and stem != base:
                out.add(stem)
    return {a for a in out if len(a) > 1}


def group_rows(table, same=(0,)):
    """Consecutive rows with the same name cell (and the same cells in `same`) are one entry:
    the source repeats an entry once per CAS number."""
    entries = []
    for row in table[1:]:
        if not row[0].strip():
            continue
        if entries and all(entries[-1]["row"][k] == row[k] for k in same):
            entries[-1]["rows"].append(row)
        else:
            entries.append({"raw": row[0], "row": row, "rows": [row]})
    return entries


def entry_cas_and_chem(entry, cas_col, chem_col):
    cas, chem = set(), set()
    for r in entry["rows"]:
        cas.update(CAS_RE.findall(r[cas_col]))
        for c in r[chem_col].split("\n"):
            # "베헨트라이모늄클로라이드 (C22)": the carbon number is an HWPX equation, not text
            c = re.sub(r"\s*\(\s*-?\s*\)", "", nfkc(c)).strip()
            if c:
                chem.add(c)
    return sorted(cas), sorted(chem)


def scope_of(phrase: str):
    phrase = nfkc(phrase)
    for pat, scope in SCOPES:
        if re.match(pat, phrase):
            return scope
    return None


def parse_limit(limit: str, remark: str, section: str = ""):
    """Return dict(limits, productTypes, fields, excludedFields) or None if not structured."""
    text = nfkc(limit)
    if re.search(r"\(다만|\(이 경우", limit) or "~" in limit:
        return None
    segs = [nfkc(s).lstrip(".·ᆞ ").rstrip(",") for s in re.split(r"\n", limit) if nfkc(s)]
    segs = [s for s in segs if s and not s.startswith("(")]
    limits, types, cats, other = [], set(), set(), False
    if text in ("", "-"):
        segs = []
    for seg in segs:
        if seg == "사용 후 씻어내는 제품에 허용":
            types.add("RINSE_OFF")
            continue
        m = re.match(r"^(?:(.+?)(?:에서|에) )?(?:[^\d%]*?로서 ?)?(\d+(?:\.\d+)?) ?%(?: 이하)?(?:\(산으로서\))?$", seg)
        if not m:
            return None
        phrase, value = m.group(1), float(m.group(2))
        if phrase is None:
            limits.append({"maxPct": value})
            continue
        scope = scope_of(phrase)
        if scope is None:
            return None
        kind, vals = scope
        if kind == "type":
            types.update(vals)
            limits += [{"appliesTo": v, "maxPct": value} for v in vals]
        elif kind == "cat":
            cats.update(vals)
            limits += [{"whenCategory": v, "maxPct": value} for v in vals]
        else:
            other = True
            limits.append({"maxPct": value, "otherwise": True})
    if sum(1 for l in limits if set(l) == {"maxPct"}) > 1:
        return None  # several plain limits for different salts: keep the full text
    if section == "Hair dyes" and not types and not cats and not other and OTHER_BANNED.search(nfkc(remark)):
        cats.update(DYES)  # hair dye table: "기타 제품에는 사용금지" means hair dyes only
    out = {"limits": limits, "productTypes": [], "fields": [], "excludedFields": []}
    rem = nfkc(remark)
    if OTHER_BANNED.search(rem) and not other:
        if types and not cats:
            out["productTypes"] = sorted(types)
        elif cats:
            out["fields"] = sorted(cats)
        else:
            return None
    elif types and not cats and not other and len(types) == 1:
        # Limited only in one product type, the other type unrestricted.
        (t,) = types
        out["limits"].append({"appliesTo": "RINSE_OFF" if t == "LEAVE_ON" else "LEAVE_ON", "maxPct": 100})
    if "점막에 사용되는 제품에는 사용금지" in rem:
        out["excludedFields"] += MUCOSA
    if re.search(r"입술에 사용되는 제품", rem):
        out["excludedFields"].append("LIP_PRODUCT")
    if re.search(r"(^|[^비])산화 ?염모제에 사용금지", rem):
        out["excludedFields"].append("HAIR_DYE_OXIDATIVE")
    out["excludedFields"] = sorted(set(out["excludedFields"]))
    return out


# Fragments of a printed name that are not names on their own (user decision 2026-12-21): "(ISO)" marker,
# "알킬" (alkyl) cut from "알킬(C12-C22)...".
JUNK_ALIASES = {"ISO", "알킬"}


def card(cid, name, aliases, status, citation, text, quotes, **extra):
    aliases = {a for a in aliases if a not in JUNK_ALIASES}
    c = {
        "id": cid,
        "markets": ["KR_MFDS"],
        "kind": "INGREDIENT",
        "target": name,
        "aliases": sorted({a for a in aliases if a and a.lower() != name.lower()}, key=lambda a: (a.lower(), a)),
        "ruleStatus": status,
        "citation": citation,
        "text": text,
        "sourceUrl": URL,
        "effectiveDate": "2026-03-18",
        "lastVerified": VERIFIED,
        "sourceQuotes": quotes,
    }
    c.update({k: v for k, v in extra.items() if v})
    return c


def main():
    bridge = cas_bridge()
    OUT.mkdir(parents=True, exist_ok=True)
    review = {"bridged": 0, "curated": 0, "unstructured": [], "conditional": [], "dye_exception": 0}

    def english(name, cas):
        names = bridged_names(bridge, name, cas)
        if names:
            review["bridged"] += 1
        if CURATED.get(name):
            review["curated"] += 1
        return names

    # ---- Annex 1: banned ----
    t1 = [v for k, v in blocks(str(SRC / "annex1.hwpx")) if k == "table"][0]
    a1 = []
    for i, e in enumerate(group_rows(t1), start=1):
        name = clean_name(e["raw"])
        cas, chem = entry_cas_and_chem(e, 1, 2)
        aliases = korean_aliases(e["raw"]) | set(chem) | english(name, cas)
        cas_note = f" (CAS {', '.join(cas)})" if cas else ""
        quotes = [drop_footnote(nfkc(e["raw"].split("\n")[0]))]
        cit = f"{KR} Annex 1: {name}"
        if has_footnote(e["raw"]):
            review["dye_exception"] += 1
            a1.append(card(f"kr-std-1-{i}", name, aliases, "RESTRICTED", cit,
                           f"{name}{cas_note} must not be used in cosmetics in Korea except as a hair dye ingredient meeting Annex 2 (Korea MFDS Safety Standards Annex 1, note 2).",
                           quotes, fields=DYES))
            continue
        paren = re.search(r"\(([^()]*(?:\([^()]*\)[^()]*)*)\)$", name)
        if (paren and re.search(r"다만|제외|로서만|사용\)|이하인 경우", paren.group(1)) or "다만" in name
                or QUALIFIED.search(name)):
            review["conditional"].append(name)
            a1.append(card(f"kr-std-1-{i}", name, aliases, "BANNED", cit,
                           f"{name}{cas_note} must not be used in cosmetics in Korea, with the exception stated in the entry (Korea MFDS Safety Standards Annex 1).",
                           quotes, condition=name))
            continue
        a1.append(card(f"kr-std-1-{i}", name, aliases, "BANNED", cit,
                       f"{name}{cas_note} must not be used in cosmetics in Korea (Korea MFDS Safety Standards Annex 1).", quotes))

    # ---- Annex 2: restricted, four sections ----
    tables = [v for k, v in blocks(str(SRC / "annex2.hwpx")) if k == "table"]
    assert len(tables) == 4, len(tables)
    a2 = []
    for sec, table in zip(SECTIONS, tables):
        for i, e in enumerate(group_rows(table, same=(0, 1, 2)), start=1):
            name = clean_name(e["raw"])
            limit, remark = e["row"][1], e["row"][2]
            cas, chem = entry_cas_and_chem(e, 3, 4)
            aliases = korean_aliases(e["raw"]) | set(chem) | english(name, cas)
            if sec == "UV filters" and name in ("징크옥사이드", "티타늄디옥사이드"):
                parsed = None  # also colorants: the cap applies to UV-filter use only
            else:
                parsed = parse_limit(limit, remark, sec)
            lim_txt = nfkc(limit.replace("\n", " ")) or "no % limit"
            rem_txt = nfkc(remark.replace("\n", " "))
            text = f"{name}: {lim_txt}" + (f"; {rem_txt}" if rem_txt else "") + f" (Korea MFDS Safety Standards Annex 2, {sec.lower()})."
            quotes = [drop_footnote(nfkc(e["raw"].split("\n")[0]))]
            # every line of the limit cell, so each structured % is quoted ("-" = no limit)
            for line in limit.split("\n"):
                q = nfkc(line).lstrip(".·ᆞ ")
                if q and q != "-" and q not in quotes:
                    quotes.append(q)
            extra = parsed or {}
            if parsed is None:
                review["unstructured"].append(f"{sec}: {name} — {lim_txt}" + (f" | {rem_txt}" if rem_txt else ""))
            a2.append(card(f"kr-std-2-{SECTIONS.index(sec) + 1}-{i}", name, aliases, "RESTRICTED",
                           f"{KR} Annex 2 ({sec}): {name}", text, quotes, **extra))

    # Rule contract: inline names must be printed in the saved sources; curated names move out.
    text = source_text(BRIDGE_SOURCES)
    curated_out, dropped = {}, []
    for c in a1 + a2:
        keep = [a for a in c["aliases"] if in_source(text, a)]
        dropped += [f"{c['id']}: {a}" for a in c["aliases"] if a not in keep]
        c["aliases"] = keep
        assert in_source(text, c["target"]), c["id"]
        have = {a.lower() for a in [c["target"], *keep]}
        extra = [n for n in CURATED.get(c["target"], []) if n.lower() not in have]
        if extra:
            curated_out[c["id"]] = extra
    curated_json = {
        "_about": "Curated label names keyed by card id: names only, never status or limits. Generated by "
                  "scripts/ingest_korea_standards.py from its CURATED list (English/INCI names for Korean entries "
                  "the CAS bridge does not reach). Verified by scripts/verify_korea_curated.py against the EU CosIng "
                  "public search API: each name is a CosIng INCI name whose CAS matches the Korean entry's CAS, or, "
                  "where the Korean entry or CosIng gives no CAS, an exact CosIng INCI name.",
        "_about_verified": f"{VERIFIED}: all CURATED names passed scripts/verify_korea_curated.py (0 failed).",
        **curated_out,
    }
    (OUT / "curated-aliases.json").write_text(json.dumps(curated_json, ensure_ascii=False, indent=2) + "\n")
    review["dropped"] = dropped

    (OUT / "annex-1.json").write_text(json.dumps(a1, ensure_ascii=False, indent=2) + "\n")
    (OUT / "annex-2.json").write_text(json.dumps(a2, ensure_ascii=False, indent=2) + "\n")
    lines = [
        "# Korea rule cards: review list (step 3.1b)",
        "",
        f"Source: MFDS Notice 2026-19 (in force 2026-03-18). Annex 1: {len(a1)} entries; Annex 2: {len(a2)} entries.",
        "",
        "Interpretive choices:",
        f"- English/INCI names come from other official lists with the same CAS number ({review['bridged']} entries bridged) and {review['curated']} curated names.",
        "- A source card's English names are used only when all its CAS numbers are in the Korean entry, or the Korean entry is a group (\"및 그 염류\") that falls inside the source card. A single salt never takes a whole group's names.",
        "- Curated names cover entries with no CAS link to the other lists (e.g. Diazolidinyl Urea, MDM Hydantoin, Cyclopentasiloxane, Sodium Lauroyl Sarcosinate, Benzophenone-4, the hair dye salts). Each is checked against EU CosIng by scripts/verify_korea_curated.py: 80 are INCI names whose CosIng CAS matches the Korean entry; 6 are CosIng INCI names for Korean entries with no CAS (Methylchloroisothiazolinone, rh-Oligopeptide-1, Triethanolamine, Triisopropanolamine, Polyacrylamide, Henna). Unverifiable synonyms (Iscotrizinol, Bemotrizinol, Sulisobenzone and the like) were dropped.",
        "- Annex 1 entries banned only above a threshold or when a quality standard is not met (asbestos in talc, peroxide value of limonene and terpenes, secondary amines, petroleum impurities, microplastics in rinse-off products) are conditional: WARN, not FAIL. Plain Talc and Limonene therefore WARN.",
        "- Annex 2 preservative limits are applied whatever the function: Sodium Lauroyl Sarcosinate (\"rinse-off only; other products banned\") FAILs in leave-on; Triethanolamine is capped at 2.5% in leave-on.",
        "- 점막 (mucosa) = lip, eye and oral products (as approved for Japan); 두발용 제품류 = hair care and perm/straightening; 손발톱용 = nail products.",
        f"- Annex 1 entries marked 1) ({review['dye_exception']}) are allowed only as hair dye ingredients meeting Annex 2: FAIL outside hair dyes.",
        "- Zinc oxide and titanium dioxide UV caps (25%) are WARN only, because both are also colorants.",
        "- Remarks about aerosols, children under 13, amines, pH and nitrosamines are shown in the message, not checked.",
        "",
        "Rule contract (2026-12-18):",
        "- Names: Korean names and chemical names are printed in the MFDS annexes; English names come from the CAS bridge and are printed in the ASEAN annexes or China STSC (data/sources/asean, data/sources/china are listed as sources). \"X and its salts\" passes as ASEAN's printed \"X (INN) and its salts\" (contract nameForm). Curated names are in curated-aliases.json (CosIng-verified).",
        "- Annex 2 quotes: the name cell and every line of the limit cell. The 100% limits that mark the other product type as unrestricted (e.g. leave-on only entries) are derived, not printed, so annex-2 keeps the LIMIT_IN_QUOTE gap for them.",
        "",
        f"## Bridged names dropped (not printed in the saved sources) — {len(review['dropped'])}",
        *[f"- {n}" for n in review["dropped"]],
        "",
        f"## Conditional bans (WARN) — {len(review['conditional'])}",
        *[f"- {n}" for n in review["conditional"]],
        "",
        f"## Restrictions kept as full text (WARN) — {len(review['unstructured'])}",
        *[f"- {n}" for n in review["unstructured"]],
    ]
    (OUT / "review.md").write_text("\n".join(lines) + "\n")
    print(f"annex 1: {len(a1)}; annex 2: {len(a2)}; bridged {review['bridged']}; unstructured {len(review['unstructured'])}; conditional {len(review['conditional'])}; dye-exception {review['dye_exception']}")


if __name__ == "__main__":
    main()
