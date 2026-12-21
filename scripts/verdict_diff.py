"""Compare rule JSON files with their last committed version: cards added/removed and verdict changes.

A "verdict change" is any change to a field that decides a result (status, limits, fields, product
types, condition, citation, dates, kind, markets). Aliases, quotes and text are not counted.
Run: python3 -I scripts/verdict_diff.py 'data/rules/<market>/*.json'
"""
import glob
import json
import subprocess
import sys

VERDICT_FIELDS = ["ruleStatus", "limits", "fields", "excludedFields", "productTypes", "condition", "citation",
                  "effectiveDate", "supersededOn", "kind", "markets"]

for f in sorted(glob.glob(sys.argv[1])):
    r = subprocess.run(["git", "show", f"HEAD:{f}"], capture_output=True, text=True, check=False)
    if r.returncode or f.endswith("curated-aliases.json") or f.endswith("phrases.json"):
        continue
    old = json.loads(r.stdout)
    with open(f) as fh:
        new = json.load(fh)
    if not isinstance(old, list):
        continue
    o = {c["id"]: c for c in old}
    n = {c["id"]: c for c in new}
    changed = [i for i in o if i in n and any(o[i].get(k) != n[i].get(k) for k in VERDICT_FIELDS)]
    added = len([i for i in n if i not in o])
    removed = len([i for i in o if i not in n])
    print(f, len(o), "->", len(n), "added", added, "removed", removed, "verdict-changed", len(changed), changed[:5])
