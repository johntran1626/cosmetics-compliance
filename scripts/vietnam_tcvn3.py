"""Extract Circular 06/2011/TT-BYT (Word 97 .doc) to Unicode text.

The official file data/sources/vietnam/tt-06-2011-tt-byt.doc (vanban.chinhphu.vn) is typed in the
legacy TCVN3 (ABC) Vietnamese font encoding: macOS `textutil` reads it as cp1252 look-alikes
("HiÖp ®Þnh mü phÈm" for "Hiệp định mỹ phẩm"). This script maps the TCVN3 code points back to
Unicode. A few passages of the file are already typed in Unicode; a line that contains any
precomposed Vietnamese letter (U+1EA0-U+1EFF, ă, đ, ơ, ư) is kept as it is.

Writes data/sources/vietnam/tt-06-2011-tt-byt.txt next to the original. Deterministic.

Run: python3 -I scripts/vietnam_tcvn3.py
"""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOC = ROOT / "data" / "sources" / "vietnam" / "tt-06-2011-tt-byt.doc"
OUT = DOC.with_suffix(".txt")

# TCVN3 (ABC) single-byte code point -> Unicode letter. Capitals with tone marks do not exist in
# TCVN3 fonts (headings use a capitals font with the lowercase codes), so only lowercase is mapped.
TCVN3 = {
    "¸": "á", "µ": "à", "¶": "ả", "·": "ã", "¹": "ạ",
    "¨": "ă", "¾": "ắ", "»": "ằ", "¼": "ẳ", "½": "ẵ", "Æ": "ặ",
    "©": "â", "Ê": "ấ", "Ç": "ầ", "È": "ẩ", "É": "ẫ", "Ë": "ậ",
    "®": "đ",
    "Ð": "é", "Ì": "è", "Î": "ẻ", "Ï": "ẽ", "Ñ": "ẹ",
    "ª": "ê", "Õ": "ế", "Ò": "ề", "Ó": "ể", "Ô": "ễ", "Ö": "ệ",
    "Ý": "í", "×": "ì", "Ø": "ỉ", "Ü": "ĩ", "Þ": "ị",
    "ã": "ó", "ß": "ò", "á": "ỏ", "â": "õ", "ä": "ọ",
    "«": "ô", "è": "ố", "å": "ồ", "æ": "ổ", "ç": "ỗ", "é": "ộ",
    "¬": "ơ", "í": "ớ", "ê": "ờ", "ë": "ở", "ì": "ỡ", "î": "ợ",
    "ó": "ú", "ï": "ù", "ñ": "ủ", "ò": "ũ", "ô": "ụ",
    "­": "ư", "ø": "ứ", "õ": "ừ", "ö": "ử", "÷": "ữ", "ù": "ự",
    "ý": "ý", "ú": "ỳ", "û": "ỷ", "ü": "ỹ", "þ": "ỵ",
    "¡": "Ă", "¢": "Â", "§": "Đ", "£": "Ê", "¤": "Ô", "¥": "Ơ", "¦": "Ư",
}
UNICODE_VIETNAMESE = re.compile("[Ạ-ỿăđơưĂĐƠƯ]")


def convert_line(line: str) -> str:
    if UNICODE_VIETNAMESE.search(line):
        return line
    return "".join(TCVN3.get(ch, ch) for ch in line)


def main() -> None:
    raw = subprocess.run(
        ["textutil", "-convert", "txt", "-stdout", str(DOC)], check=True, capture_output=True, text=True
    ).stdout
    lines = [convert_line(line).rstrip() for line in raw.replace(" ", "\n").splitlines()]
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {len(lines)} lines to {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
