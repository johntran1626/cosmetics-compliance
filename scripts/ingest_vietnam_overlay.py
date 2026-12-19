"""Build data/rules/vietnam/overlay.json: Vietnamese national rules on top of the ASEAN annexes.

Result (2026-12-18): no overlay cards. Circular 06/2011/TT-BYT on cosmetics management (in force
1 April 2011, last amended by Circular 34/2025/TT-BYT from 18 August 2025) sets no national
ingredient list:
- Art. 13: formulas must meet "các Phụ lục (Annexes) - bản mới nhất của Hiệp định mỹ phẩm ASEAN";
- Art. 14: banned and restricted ingredients are those of ASEAN Annexes II, III, IV, VI and VII, and
  "Các quy định này sẽ tự động được cập nhật và có giá trị tại Việt Nam";
- Art. 50(1): "Mọi quyết định về quản lý mỹ phẩm được thông qua bởi Hội đồng mỹ phẩm ASEAN được áp
  dụng tại Việt Nam".
Circular 34/2025 rewrites Art. 48(1) and keeps the duty that products meet "tất cả các yêu cầu của
Hiệp định mỹ phẩm ASEAN và các Phụ lục kèm theo". The ASEAN annex file prints no Vietnam exception,
and Vietnam's only member-specific term (12-month grace period for barium peroxide, ACD Annex II/46)
ended on 19 November 2025. VN_DAV therefore inherits every ASEAN card unchanged.
See data/rules/vietnam/review.md.

Run: python3 -I scripts/vietnam_tcvn3.py (text of the 2011 Word file), then
     python3 -I scripts/ingest_vietnam_overlay.py
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources" / "vietnam"
ASEAN_ANNEXES = ROOT / "data" / "sources" / "asean" / "annexes-2026-06.txt"
OUT = ROOT / "data" / "rules" / "vietnam" / "overlay.json"

# Sentences the no-overlay result rests on, checked word for word in the saved official texts.
EVIDENCE = {
    "tt-06-2011-tt-byt.txt": [
        "Thành phần công thức mỹ phẩm phải đáp ứng theo các Phụ lục (Annexes) - bản mới nhất của Hiệp định mỹ phẩm ASEAN",
        "Các chất cấm sử dụng trong mỹ phẩm với điều kiện đi kèm được liệt kê trong Phụ lục II (Annex II).",
        "Các quy định này sẽ tự động được cập nhật và có giá trị tại Việt Nam.",
        "Mọi quyết định về quản lý mỹ phẩm được thông qua bởi Hội đồng mỹ phẩm ASEAN được áp dụng tại Việt Nam.",
    ],
    "tt-34-2025-tt-byt.txt": [
        "Thông tư này có hiệu lực thi hành kể từ ngày 18 tháng 8 năm 2025.",
        "thông đáp ứng tất cả các yêu cầu của Hiệp định mỹ phẩm ASEAN và các Phụ lục",
    ],
}

# National differences from the ASEAN annexes, as overlay cards. None are in force today.
CARDS: list[dict] = []


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def main() -> None:
    for name, quotes in EVIDENCE.items():
        path = SOURCES / name
        if not path.exists():
            raise SystemExit(f"missing official source: {path.relative_to(ROOT)}")
        text = flat(path.read_text(encoding="utf-8"))
        for quote in quotes:
            if flat(quote) not in text:
                raise SystemExit(f"{name}: quote not found: {quote}")
    if re.search(r"viet ?nam", ASEAN_ANNEXES.read_text(encoding="utf-8"), re.IGNORECASE):
        raise SystemExit("the ASEAN annexes now print a Vietnam exception: review it before rebuilding")
    OUT.write_text(json.dumps(CARDS, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {len(CARDS)} cards to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
