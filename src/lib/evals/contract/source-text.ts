import { execFileSync } from "node:child_process";
import { existsSync, readdirSync, readFileSync, statSync } from "node:fs";
import path from "node:path";

/**
 * Normalised text for matching: NFKC, lower case, typographic quotes folded, hyphens dropped, control
 * characters and all whitespace removed (so line breaks and column layout don't matter).
 */
export function norm(text: string): string {
  return text
    .normalize("NFKC")
    .toLowerCase()
    .replace(/[‘’ʼ′]/g, "'")
    .replace(/[“”″]/g, '"')
    // Hyphens and dashes are dropped: PDF line breaks split words ("bro-mide").
    .replace(/[-‐‑‒–—―−]/g, "")
    .replace(/[\u0000-\u001f\u007f\u00ad\u200b-\u200d\ufeff]/g, "")
    .replace(/\s+/g, "");
}

function decodeEntities(t: string): string {
  return t
    .replace(/&nbsp;/g, " ")
    .replace(/&lt;/g, "<")
    .replace(/&gt;/g, ">")
    .replace(/&quot;/g, '"')
    .replace(/&#39;|&apos;/g, "'")
    .replace(/&#x([0-9a-f]+);/gi, (_, h: string) => String.fromCodePoint(parseInt(h, 16)))
    .replace(/&#(\d+);/g, (_, d: string) => String.fromCodePoint(Number(d)))
    .replace(/&amp;/g, "&");
}

const stripTags = (t: string) => decodeEntities(t.replace(/<[^>]+>/g, " "));

function unzipPart(file: string, part: string): string {
  try {
    return execFileSync("unzip", ["-p", file, part], { encoding: "utf8", maxBuffer: 256 * 1024 * 1024 });
  } catch {
    return "";
  }
}

/** Plain text of one saved source file, or undefined for a format the contract doesn't read. */
export function fileText(file: string): string | undefined {
  const ext = path.extname(file).toLowerCase();
  switch (ext) {
    case ".txt":
    case ".md":
      return readFileSync(file, "utf8");
    case ".xml":
    case ".xhtml":
    case ".html":
    case ".htm":
      return stripTags(readFileSync(file, "utf8"));
    case ".pdf":
      // Both reading orders: table quotes may follow the column layout or the raw text stream.
      return ["-layout", "-raw"]
        .map((mode) => execFileSync("pdftotext", [mode, file, "-"], { encoding: "utf8", maxBuffer: 256 * 1024 * 1024 }))
        .join("\n")
        .replace(/\uf061/g, "α")
        .replace(/\uf062/g, "β");
    case ".xlsx":
      return stripTags(unzipPart(file, "xl/sharedStrings.xml") + " " + unzipPart(file, "xl/worksheets/sheet1.xml"));
    case ".docx":
      return stripTags(unzipPart(file, "word/document.xml"));
    case ".hwpx":
      return stripTags(unzipPart(file, "Contents/section0.xml"));
    default:
      return undefined;
  }
}

function listFiles(p: string): string[] {
  if (!existsSync(p)) return [];
  if (statSync(p).isFile()) return [p];
  return readdirSync(p).flatMap((f) => listFiles(path.join(p, f)));
}

/** A fast substring index over normalised text (8-character keys). */
export class SourceIndex {
  private readonly text: string;
  private readonly index = new Map<string, number[]>();
  private static readonly K = 8;
  readonly files: string[];

  constructor(sources: string[], dropLines?: RegExp, dropSpans?: RegExp) {
    this.files = sources.flatMap(listFiles).sort();
    const parts: string[] = [];
    for (const f of this.files) {
      let t = fileText(f);
      if (t === undefined) continue;
      if (dropLines) t = t.split(/\r?\n|\f/).filter((l) => !dropLines.test(l)).join("\n");
      if (dropSpans) t = t.replace(dropSpans, " ");
      parts.push(norm(t));
    }
    this.text = parts.join("\u0001");
    const k = SourceIndex.K;
    for (let i = 0; i + k <= this.text.length; i++) {
      const key = this.text.slice(i, i + k);
      const list = this.index.get(key);
      if (list) list.push(i);
      else this.index.set(key, [i]);
    }
  }

  get size(): number {
    return this.text.length;
  }

  /** Is the (already normalised) needle somewhere in the sources? */
  has(needle: string): boolean {
    if (needle.length === 0) return false;
    if (needle.length < SourceIndex.K) return this.text.includes(needle);
    const starts = this.index.get(needle.slice(0, SourceIndex.K));
    return !!starts && starts.some((i) => this.text.startsWith(needle, i));
  }
}

const UNIT = String.raw`\s*(?:%|％|percent|per\s*cent|ppm|mg\/kg|g\/100\s*g|w\/w|w\/v|g\b|pct)`;

/** Spellings of a limit value that may appear in a source (0.1 → 0.1, 0,1, .1, 0.10, ...). */
export function numberSpellings(value: number): string[] {
  const out = new Set<string>([String(value)]);
  for (let d = 1; d <= 6; d++) {
    const s = value.toFixed(d);
    if (Number(s) === value) out.add(s);
  }
  for (const s of [...out]) {
    out.add(s.replace(".", ","));
    if (s.startsWith("0.")) out.add(s.slice(1));
  }
  return [...out];
}

/** Does this text state the limit (as % or, for small limits, as ppm) with a unit next to it? */
export function statesLimit(text: string, maxPct: number): boolean {
  const t = text.normalize("NFKC");
  const re = (n: string) => new RegExp(String.raw`(?<![\d.,])${n.replace(/[.,]/g, "\\$&")}(?![\d])${UNIT}`, "i");
  if (numberSpellings(maxPct).some((n) => re(n).test(t))) return true;
  // Turkish prints the sign before the number ("% 0,5").
  const pre = (n: string) => new RegExp(String.raw`[%％]\s*${n.replace(/[.,]/g, "\\$&")}(?![\d]|[.,]\d)`);
  if (numberSpellings(maxPct).some((n) => pre(n).test(t))) return true;
  const ppm = Math.round(maxPct * 10000 * 1e6) / 1e6;
  return numberSpellings(ppm).some((n) => new RegExp(String.raw`(?<![\d.,])${n.replace(/[.,]/g, "\\$&")}(?![\d])\s*(?:ppm|mg\/kg|parts per million)`, "i").test(t));
}

/** A bare number token (no unit) in the text, e.g. "6" in "Oxybenzone 6 Contains Oxybenzone". */
export function statesBareNumber(text: string, maxPct: number): boolean {
  const t = text.normalize("NFKC");
  return numberSpellings(maxPct).some((n) =>
    // A standalone number: not part of a name ("Benzophenone-3", "4-methoxy", "C12").
    new RegExp(String.raw`(?<![A-Za-z\d.,\-'′])${n.replace(/\./g, "\\.")}(?![A-Za-z\d\-'′]|[.,]\d)`, "u").test(t)
  );
}

/** Does the card state this limit, given the file's column-heading unit (if any)? */
export function cardStatesLimit(
  quotes: string[],
  maxPct: number,
  header?: { quote: string }
): boolean {
  if (quotes.some((q) => statesLimit(q, maxPct))) return true;
  if (!header) return false;
  const h = norm(header.quote);
  if (!quotes.some((q) => norm(q) === h || norm(q).includes(h))) return false;
  return quotes.filter((q) => !norm(q).includes(h)).some((q) => statesBareNumber(q, maxPct));
}
