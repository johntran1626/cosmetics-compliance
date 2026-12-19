"""Check every curated EU name (data/rules/eu/curated-aliases.json) against EU CosIng.

Same test as scripts/verify_korea_curated.py: a name passes when CosIng has a record with that
INCI name whose CAS numbers include one of the card's (CAS printed in its text); or, when the
card gives no CAS, when CosIng has that exact INCI name.
Uses the public CosIng search API (no key of ours, free). Exits 1 if any name fails.
Run: python3 -I scripts/verify_eu_curated.py
"""
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = ("https://api.tech.ec.europa.eu/search-api/prod/rest/search"
       "?apiKey=285a77fd-1257-4271-8507-f0c6b2961203&pageSize=100&pageNumber=1&text=")
CAS_RE = re.compile(r"\d{2,7}-\d\d-\d")

cards = {}
for f in sorted((ROOT / "data/rules/eu").glob("annex-*.json")):
    cards.update({c["id"]: c for c in json.loads(f.read_text(encoding="utf-8"))})
curated = json.loads((ROOT / "data/rules/eu/curated-aliases.json").read_text(encoding="utf-8"))

out = []
for card_id, names in curated.items():
    if card_id.startswith("_"):
        continue
    card_cas = set(CAS_RE.findall(cards[card_id]["text"]))
    for n in names:
        res = subprocess.run(["curl", "-s", "-X", "POST", URL + urllib.parse.quote(n)],
                             capture_output=True, text=True, timeout=60)
        hits = [r["metadata"] for r in json.loads(res.stdout).get("results", [])]
        exact = [m for m in hits if any(x.upper() == n.upper() for x in m.get("inciName", []))]
        cosing_cas = {c for m in exact for x in m.get("casNo", []) for c in CAS_RE.findall(x)}
        if card_cas & cosing_cas:
            verdict = "CAS_MATCH"
        elif exact and not card_cas:
            verdict = "INCI_ONLY (card gives no CAS)"
        elif not exact:
            verdict = "NOT_IN_COSING"
        else:
            verdict = f"CAS_MISMATCH card={sorted(card_cas)} cosing={sorted(cosing_cas)}"
        out.append((verdict, card_id, n, sorted(cosing_cas)))
        time.sleep(0.2)
for row in sorted(out):
    print(row[0], "|", row[1], "|", row[2], "|", row[3])
bad = [r for r in out if r[0].startswith(("NOT_IN", "CAS_MISMATCH"))]
print(f"{len(out)} names checked; {len(bad)} failed")
sys.exit(1 if bad else 0)
