"use client";

import type { MarketId } from "@/lib/markets/registry";
import type {
  Certificate,
  ComplianceFinding,
  ComplianceVerdict,
  FindingSeverity,
  VerdictStatus,
  WarnReason,
} from "@/lib/schemas/compliance";
import { officialText } from "./official-text";
import { MARKET_SHORT, STATUS_WORD, T, WARN_PLAIN, type Lang } from "./i18n";

const COLORS: Record<VerdictStatus, { text: string; bg: string; border: string }> = {
  PASS: { text: "#166534", bg: "#f0fdf4", border: "#bbf7d0" },
  WARN: { text: "#854d0e", bg: "#fefce8", border: "#fde68a" },
  FAIL: { text: "#991b1b", bg: "#fef2f2", border: "#fecaca" },
};

const SEVERITY_STATUS: Record<FindingSeverity, VerdictStatus> = { INFO: "PASS", WARNING: "WARN", CRITICAL: "FAIL" };
const RANK: Record<VerdictStatus, number> = { FAIL: 0, WARN: 1, PASS: 2 };

/** Which warning to explain first when one item has several. */
const REASON_ORDER: WarnReason[] = [
  "BANNED_WITH_EXCEPTION",
  "UNLISTED",
  "NEEDS_REGISTRATION",
  "CERT_MISSING",
  "CERT_EXPIRED",
  "CATEGORY_MISSING",
  "PERCENT_MISSING",
  "NEAR_LIMIT",
  "CONDITIONS_OF_USE",
  "SOFTENED_CLAIM",
  "UPCOMING_RULE",
  "NOT_YET_VERIFIED",
];

type Kind = "ingredient" | "claim" | "certificate";

interface Group {
  target: string;
  kind: Kind;
  status: VerdictStatus;
  findings: ComplianceFinding[];
}

function groupFindings(findings: ComplianceFinding[], claims: string[]): Group[] {
  const claimSet = new Set(claims.map((c) => c.trim().toLowerCase()));
  const groups = new Map<string, Group>();
  for (const f of findings) {
    const key = f.target.toLowerCase();
    const kind: Kind = f.target.endsWith(" certificate") ? "certificate" : claimSet.has(key) ? "claim" : "ingredient";
    const status = SEVERITY_STATUS[f.severity];
    const g = groups.get(key);
    if (!g) groups.set(key, { target: f.target, kind, status, findings: [f] });
    else {
      g.findings.push(f);
      if (RANK[status] < RANK[g.status]) g.status = status;
    }
  }
  return [...groups.values()].sort((a, b) => RANK[a.status] - RANK[b.status]);
}

function describeCertificate(c: Certificate, lang: Lang): string {
  const t = T[lang];
  return [t.certIssued(c.issuer), c.number && t.certNo(c.number), c.validUntil && t.certValid(c.validUntil)]
    .filter(Boolean)
    .join(", ");
}

function plainSentence(g: Group, market: string, lang: Lang, certificates: Certificate[]): string {
  const t = T[lang];
  if (g.status === "FAIL") {
    if (g.kind === "claim") return t.failClaim(market);
    const messages = g.findings.filter((f) => f.severity === "CRITICAL").map((f) => f.message);
    for (const m of messages) {
      const over = /(\d+(?:\.\d+)?)% exceeds the (\d+(?:\.\d+)?)% limit/.exec(m);
      if (over) return t.failOverLimit(over[1]!, over[2]!, market);
    }
    if (messages.some((m) => /Only authori[sz]ed in/.test(m))) return t.failWrongProduct(market);
    return t.failIngredient(market);
  }
  if (g.status === "WARN") {
    const reasons = g.findings.filter((f) => f.severity === "WARNING").map((f) => f.warnReason);
    const reason = REASON_ORDER.find((r) => reasons.includes(r)) ?? "CONDITIONS_OF_USE";
    return WARN_PLAIN[reason][lang](market);
  }
  if (g.kind === "certificate") {
    const cert = certificates[0];
    return cert ? t.passCert(describeCertificate(cert, lang)) : t.passCert("");
  }
  return g.kind === "claim" ? t.passClaim : t.passIngredient;
}

function StatusPill({ status, lang }: { status: VerdictStatus; lang: Lang }) {
  const c = COLORS[status];
  return (
    <span
      style={{
        display: "inline-block",
        padding: "2px 8px",
        borderRadius: 999,
        fontSize: 13,
        fontWeight: 600,
        color: c.text,
        backgroundColor: c.bg,
        border: `1px solid ${c.border}`,
        whiteSpace: "nowrap",
      }}
    >
      {STATUS_WORD[status][lang]}
    </span>
  );
}


export function VerdictView({
  verdict,
  market,
  claims,
  certificates,
  lang,
}: {
  verdict: ComplianceVerdict;
  market: MarketId;
  claims: string[];
  certificates: Certificate[];
  lang: Lang;
}) {
  const t = T[lang];
  const name = MARKET_SHORT[market][lang];
  const groups = groupFindings(verdict.findings, claims);
  const count = (s: VerdictStatus) => groups.filter((g) => g.status === s).length;
  const unverified = verdict.findings.some((f) => f.warnReason === "NOT_YET_VERIFIED");
  const c = COLORS[verdict.status];

  const heading =
    verdict.status === "FAIL" ? t.headFail(name) : verdict.status === "WARN" ? t.headWarn(name) : t.headPass(name);
  const sub =
    verdict.status === "FAIL"
      ? t.countFail(count("FAIL"))
      : verdict.status === "WARN"
        ? t.countWarn(count("WARN"))
        : t.countPass;

  return (
    <section
      style={{
        marginTop: 24,
        borderRadius: 12,
        border: "1px solid #e2e8f0",
        backgroundColor: "#ffffff",
        overflow: "hidden",
      }}
    >
      <div style={{ padding: 24, backgroundColor: c.bg, borderBottom: `1px solid ${c.border}` }}>
        <h2 style={{ fontSize: 20, margin: 0, color: c.text }}>{heading}</h2>
        <p style={{ margin: "4px 0 0", fontSize: 15, color: "#475569" }}>
          {sub}
          {unverified ? ` ${t.unverifiedNote}` : ""}
        </p>
      </div>

      <ul style={{ listStyle: "none", margin: 0, padding: 0 }}>
        {groups.map((g) => (
          <li key={g.target} style={{ padding: "16px 24px", borderBottom: "1px solid #f1f5f9" }}>
            <div style={{ display: "flex", alignItems: "baseline", gap: 8, flexWrap: "wrap" }}>
              <StatusPill status={g.status} lang={lang} />
              <strong style={{ fontSize: 15 }}>{g.kind === "certificate" ? t.halalCertificate : g.target}</strong>
              <span style={{ fontSize: 13, color: "#64748b" }}>
                {g.kind === "claim" ? t.claim : g.kind === "certificate" ? t.certificate : t.ingredient}
              </span>
            </div>
            <p style={{ margin: "8px 0 0", fontSize: 15, color: "#0f172a" }}>
              {plainSentence(g, name, lang, certificates)}
            </p>
            <div style={{ display: "grid", gap: 8, marginTop: 8 }}>
              {g.findings.map((f, i) => {
                const rule = officialText(f);
                return (
                  <div key={i} style={{ fontSize: 13, lineHeight: 1.5, color: "#475569" }}>
                    {rule && (
                      <div>
                        <span style={{ fontWeight: 600, color: "#334155" }}>{t.officialText}: </span>
                        {rule}
                      </div>
                    )}
                    <div>
                      <span style={{ fontWeight: 600, color: "#334155" }}>{t.source}: </span>
                      {f.citation}
                    </div>
                  </div>
                );
              })}
            </div>
          </li>
        ))}
      </ul>

      {verdict.notCovered.length > 0 && (
        <details style={{ padding: "16px 24px" }}>
          <summary style={{ cursor: "pointer", fontSize: 13, color: "#475569" }}>
            {t.notCovered(verdict.notCovered.length)}
          </summary>
          {t.notCoveredLang && <p style={{ fontSize: 13, color: "#64748b", margin: "8px 0 0" }}>{t.notCoveredLang}</p>}
          <ul style={{ margin: "8px 0 0", paddingLeft: 20, fontSize: 13, color: "#334155", display: "grid", gap: 4 }}>
            {verdict.notCovered.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </details>
      )}
    </section>
  );
}
