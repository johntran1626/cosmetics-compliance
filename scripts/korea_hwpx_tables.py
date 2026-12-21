#!/usr/bin/env python3
"""Read the tables (and the paragraphs between them) of an HWPX file's section0.xml.

HWPX is the zipped-XML Hangul format law.go.kr serves annexes in. Each cell carries its own
row/column address and span, so merged cells are filled in explicitly instead of guessed.

Usage as a module: blocks(path) -> list of ("p", text) and ("table", rows) in document order,
where rows is a list of lists of cell texts (merged cells repeat the spanning cell's text).
"""
import re
import sys
import unicodedata
import xml.etree.ElementTree as ET

HP = "{http://www.hancom.co.kr/hwpml/2011/paragraph}"


def norm(s: str) -> str:
    return re.sub(r"[ \t　\xa0]+", " ", unicodedata.normalize("NFKC", s)).strip()


def para_text(p) -> str:
    return "".join(t.text or "" for t in p.iter(f"{HP}t"))


def cell_text(tc) -> str:
    sub = tc.find(f"{HP}subList")
    if sub is None:
        return ""
    lines = [para_text(p) for p in sub.findall(f"{HP}p")]
    return "\n".join(norm(l) for l in lines if norm(l))


def read_table(tbl):
    cells = {}
    nrows = ncols = 0
    for tr in tbl.findall(f"{HP}tr"):
        for tc in tr.findall(f"{HP}tc"):
            addr = tc.find(f"{HP}cellAddr")
            span = tc.find(f"{HP}cellSpan")
            r, c = int(addr.get("rowAddr")), int(addr.get("colAddr"))
            rs, cs = int(span.get("rowSpan")), int(span.get("colSpan"))
            text = cell_text(tc)
            for dr in range(rs):
                for dc in range(cs):
                    cells[(r + dr, c + dc)] = text
            nrows, ncols = max(nrows, r + rs), max(ncols, c + cs)
    return [[cells.get((r, c), "") for c in range(ncols)] for r in range(nrows)]


def blocks(path: str):
    """path: an .hwpx file (read from the zip) or an extracted section0.xml."""
    if path.endswith(".hwpx"):
        import zipfile

        with zipfile.ZipFile(path) as z:
            root = ET.fromstring(z.read("Contents/section0.xml"))
    else:
        root = ET.parse(path).getroot()
    out = []

    def walk(node):
        for child in node:
            if child.tag == f"{HP}tbl":
                out.append(("table", read_table(child)))
            elif child.tag == f"{HP}p":
                # A paragraph may hold a table inside a run; text first, then nested tables.
                text = norm(
                    "".join(t.text or "" for run in child.findall(f"{HP}run") for t in run.findall(f"{HP}t"))
                )
                if text:
                    out.append(("p", text))
                for run in child.findall(f"{HP}run"):
                    walk(run)
            elif child.tag in (f"{HP}run",):
                walk(child)

    walk(root)
    return out


if __name__ == "__main__":
    for kind, val in blocks(sys.argv[1]):
        if kind == "p":
            print("P:", val[:120])
        else:
            print(f"TABLE {len(val)}x{len(val[0]) if val else 0}:", val[:2])
