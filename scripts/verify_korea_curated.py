"""Check every curated Korea English name (CURATED in ingest_korea_standards.py) against EU CosIng.

A name passes when CosIng has a record with that name (as its INCI name, or inside the name of
an EU annex entry) whose CAS numbers include one from the Korean entry; or, when the Korean
entry or the CosIng record gives no CAS, when CosIng has that exact INCI name.
Uses the public CosIng search API (no key of ours, free). Exits 1 if any name fails.
Run: python3 -I scripts/verify_korea_curated.py
"""
import json
import sys
import time
import urllib.parse
import urllib.request
import pathlib
ROOT = pathlib.Path("/Users/johntran/claude code/cosmetics-compliance-v2")
sys.path.insert(0, str(ROOT / "scripts"))
import ingest_korea_standards as k  # noqa: E402 (needs sys.path above)
from korea_hwpx_tables import blocks  # noqa: E402

cas_of = {}
t1 = [v for kk, v in blocks(str(k.SRC / "annex1.hwpx")) if kk == "table"][0]
for e in k.group_rows(t1):
    cas_of[k.clean_name(e["raw"])] = set(k.entry_cas_and_chem(e, 1, 2)[0])
for t in [v for kk, v in blocks(str(k.SRC / "annex2.hwpx")) if kk == "table"]:
    for e in k.group_rows(t, same=(0, 1, 2)):
        cas_of.setdefault(k.clean_name(e["raw"]), set()).update(k.entry_cas_and_chem(e, 3, 4)[0])

URL = "https://api.tech.ec.europa.eu/search-api/prod/rest/search?apiKey=285a77fd-1257-4271-8507-f0c6b2961203&pageSize=100&pageNumber=1&text="
out = []
for kr, names in k.CURATED.items():
    for n in names:
        import subprocess
        d = json.loads(subprocess.run(["curl", "-s", "-X", "POST", URL + urllib.parse.quote(n)], capture_output=True, text=True, timeout=60).stdout)
        hits = [r["metadata"] for r in d.get("results", [])]
        import re
        word = re.compile(r"(?<![\w-])" + re.escape(n.upper()) + r"(?![\w-])")
        exact = [m for m in hits if any(x.upper() == n.upper() for x in m.get("inciName", []))]
        inside = [m for m in hits if any(word.search(x.upper()) for x in m.get("inciName", []))]
        def cas_set(ms):
            out = set()
            for m in ms:
                for c in m.get("casNo", []):
                    out.update(re.findall(r"\d{2,7}-\d\d-\d", c))
            return out
        cosing_cas = cas_set(inside)
        kcas = cas_of.get(kr, set())
        if kcas & cosing_cas:
            v = "CAS_MATCH"
        elif exact and (not kcas or not cas_set(exact)):
            v = "INCI_ONLY (no CAS to compare)"
        elif not inside:
            v = "NOT_IN_COSING"
        else:
            v = f"CAS_MISMATCH kr={sorted(kcas)} cosing={sorted(cosing_cas)}"
        out.append((v, kr, n, sorted(cosing_cas)))
        time.sleep(0.2)
for row in sorted(out):
    print(row[0], "|", row[1], "|", row[2], "|", row[3])
bad = [r for r in out if r[0].startswith(("NOT_IN", "CAS_MISMATCH"))]
print(f"{len(out)} names checked; {len(bad)} failed")
sys.exit(1 if bad else 0)
