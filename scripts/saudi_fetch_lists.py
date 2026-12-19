#!/usr/bin/env python3
"""
Download SFDA's cosmetic ingredient lists into data/sources/saudi/ (run by hand to refresh them).

SFDA publishes the lists as database tables on its website (Information Lists > cosmetics) and
generates a PDF of each list on request ("To download the list, please Click Here" on the list pages
of oldsfda.sfda.gov.sa). The PDF is stamped with the day it was generated (Saudi time). The generator
often answers 500 on the first tries, so each file is retried with a pause; plain curl, default user
agent, one request at a time.

The saved files are named sfda-<list>-<YYYY-MM-DD>.pdf after the stamp; scripts/ingest_saudi_rules.py
reads the files of one stamp (its EXPORT constant).
Usage: python3 -I scripts/saudi_fetch_lists.py
"""
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sources" / "saudi"
BASE = "https://oldsfda.sfda.gov.sa/file/"
FILES = {
    "prohibited-ingredients": "prohibited-ingredients-list",
    "restricted-substances": "get-restricted-substances",
    "allowed-colorants": "get-allowed-colorants",
    "allowed-preservatives": "get-allowed-preservatives",
    "allowed-uv-filters": "get-allowed-uv-filters",
}
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], start=1)}


def fetch(path: str, tmp: Path) -> None:
    for attempt in range(10):
        subprocess.run(["curl", "-s", "--max-time", "120", "-o", str(tmp), BASE + path], check=False)
        if tmp.exists() and tmp.read_bytes()[:5] == b"%PDF-":
            return
        time.sleep(min(5 * (attempt + 1), 30))
    sys.exit(f"failed: {BASE + path}")


def stamp(pdf: Path) -> str:
    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True, check=True).stdout
    m = re.search(r"(\w+) (\d{1,2}), (\d{4})\.pdf", info)
    if not m:
        sys.exit(f"{pdf}: no date stamp in the title")
    return f"{m.group(3)}-{MONTHS[m.group(1)]:02d}-{int(m.group(2)):02d}"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, path in FILES.items():
        tmp = OUT / f".download-{name}.pdf"
        fetch(path, tmp)
        target = OUT / f"sfda-{name}-{stamp(tmp)}.pdf"
        tmp.replace(target)
        print(f"{name}: {target.name}")
        time.sleep(2)


if __name__ == "__main__":
    main()
