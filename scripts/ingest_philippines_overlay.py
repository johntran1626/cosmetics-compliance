"""Build data/rules/philippines/overlay.json: Philippine national rules on top of the ASEAN annexes.

Result (2026-12-18): no overlay cards. The Philippine FDA adopted the ASEAN Cosmetic Directive
through Administrative Orders 2005-0015 and 2005-0025, and FDA Circular No. 2026-0001
(22 April 2026, data/sources/philippines/fda-circular-2026-0001.pdf) states: "Only grace periods
specific to the Philippines will be applied locally, otherwise, all cosmetic products to be placed
or are in the Philippine market must be compliant with the standards set in the ACD". Its only
Philippine-specific grace period (zinc pyrithione, ACD Annex III/101) was aligned with ASEAN and
took effect on 14 May 2026. The FDA announcement of the 43rd ACC amendments (Annex A, saved as
acc43-announcement-annex-a.pdf) has no Philippine-only entry. PH_FDA therefore inherits every
ASEAN card unchanged. See data/rules/philippines/review.md.

Run: python3 -I scripts/ingest_philippines_overlay.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources" / "philippines"
OUT = ROOT / "data" / "rules" / "philippines" / "overlay.json"

REQUIRED_SOURCES = ["fda-circular-2026-0001.pdf", "acc43-announcement-annex-a.pdf"]

# National differences from the ASEAN annexes, as overlay cards. None are in force today.
CARDS: list[dict] = []


def main() -> None:
    missing = [name for name in REQUIRED_SOURCES if not (SOURCES / name).exists()]
    if missing:
        raise SystemExit(f"missing official sources: {missing}")
    OUT.write_text(json.dumps(CARDS, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(CARDS)} cards to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
