"""Check ASEAN curated names that the rule contract moved out of the cards against EU CosIng.

A name passes when CosIng has it as an exact INCI name and, where the ASEAN entry or CosIng gives
CAS numbers, they overlap (same test as scripts/verify_korea_curated.py). Annex IV prints no CAS for
the stearates, so their CAS numbers are taken from the EU Annex IV entry for the same substances.
Uses the public CosIng search API (no key of ours, free). Exits 1 if any name fails.
Run: python3 -I scripts/verify_asean_curated.py
"""
import json
import re
import subprocess
import sys
import time
import urllib.parse

URL = ("https://api.tech.ec.europa.eu/search-api/prod/rest/search?apiKey=285a77fd-1257-4271-8507-f0c6b2961203"
       "&pageSize=100&pageNumber=1&text=")
STEARATES_CAS = {"7047-84-9", "557-05-1", "557-04-0", "1592-23-0"}  # EU Annex IV: Al, Zn, Mg, Ca stearates
CHECK = {
    "asean-iv-aluminium-zinc-magnesium-and-calcium-stearates": (
        ["Aluminum Stearate", "Zinc Stearate", "Magnesium Stearate"], STEARATES_CAS),
    "asean-ii-a1144": (["Diethyl Toluamide"], {"134-62-3"}),  # DEET
    "asean-ii-1386": (["Quaternium-15"], {"51229-78-8"}),  # cis-CTAC
    "asean-iii-12": (["Hydrogen peroxide", "Zinc peroxide"], set()),  # printed in III/12; "Carbamide peroxide" (also printed) is not a CosIng name
}

bad = 0
for card, (names, cas) in CHECK.items():
    for n in names:
        out = subprocess.run(["curl", "-s", "-X", "POST", URL + urllib.parse.quote(n)],
                             capture_output=True, text=True, timeout=60).stdout
        hits = [r["metadata"] for r in json.loads(out).get("results", [])]
        exact = [m for m in hits if any(x.upper() == n.upper() for x in m.get("inciName", []))]
        found = {c for m in exact for x in m.get("casNo", []) for c in re.findall(r"\d{2,7}-\d\d-\d", x)}
        ok = bool(exact) and (not cas or not found or bool(cas & found))
        bad += not ok
        print("OK " if ok else "BAD", card, "|", n, "|", sorted(found))
        time.sleep(0.2)
print(f"{sum(len(v[0]) for v in CHECK.values())} names checked; {bad} failed")
sys.exit(1 if bad else 0)
