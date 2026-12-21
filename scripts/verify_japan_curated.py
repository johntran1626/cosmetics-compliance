"""Check every curated Japan name (data/rules/japan/curated-aliases.json) against EU CosIng.

The Japanese sources (Standards for Cosmetics) give no CAS numbers, so a name passes when CosIng
has a record whose INCI name (inciName or the glossary name) is exactly that name, case and spacing
ignored: INCI_MATCH. A name that is instead exactly the INN that CosIng gives for a record is
reported as INN_MATCH (e.g. Monobenzone, the INN on EU Annex II/178 4-benzyloxyphenol) and kept. Same API and approach
as scripts/verify_korea_curated.py: the public CosIng search API (no key of ours, free).
Prints one line per name; exits 1 if any name fails. Names that fail are removed from the curated
lists in scripts/ingest_japan_standards.py and listed in data/rules/japan/review.md.
Run: python3 -I scripts/verify_japan_curated.py
"""
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = "https://api.tech.ec.europa.eu/search-api/prod/rest/search?apiKey=285a77fd-1257-4271-8507-f0c6b2961203&pageSize=100&pageNumber=1&text="


def key(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().upper()


def cosing_names(name: str):
    """(INCI names, INN names) of the CosIng records the search returns for this name."""
    out = subprocess.run(["curl", "-s", "-X", "POST", URL + urllib.parse.quote(name)], capture_output=True, text=True, timeout=60).stdout
    hits = [r["metadata"] for r in json.loads(out).get("results", [])]
    inci = {key(x) for m in hits for f in ("inciName", "nameOfCommonIngredientsGlossary") for x in m.get(f, [])}
    inn = {key(x) for m in hits for x in m.get("innName", [])}
    return inci, inn


def main():
    curated = json.loads((ROOT / "data/rules/japan/curated-aliases.json").read_text())
    rows = []
    for cid, names in curated.items():
        if cid.startswith("_"):
            continue
        for n in names:
            inci, inn = cosing_names(n)
            verdict = "INCI_MATCH" if key(n) in inci else "INN_MATCH" if key(n) in inn else "NOT_IN_COSING"
            rows.append((verdict, cid, n))
            time.sleep(0.2)
    for r in rows:
        print(" | ".join(r))
    bad = [r for r in rows if r[0] == "NOT_IN_COSING"]
    print(f"{len(rows)} names checked; {len(bad)} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
