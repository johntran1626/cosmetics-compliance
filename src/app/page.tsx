"use client";

import { useState, type FormEvent } from "react";
import type {
  ComplianceVerdict,
  Market,
  ProductCategory,
  ProductType,
} from "@/lib/schemas/compliance";
import { PRODUCT_CATEGORY_LABELS, WARN_REASON_LABELS } from "@/lib/schemas/compliance";
import { activeMarkets } from "@/lib/markets/registry";

const MARKET_OPTIONS = activeMarkets();
const REGIONS = Array.from(new Set(MARKET_OPTIONS.map((m) => m.region)));
const REGION_LABELS: Record<string, string> = {
  NORTH_AMERICA: "North America",
  EUROPE: "Europe",
  SOUTHEAST_ASIA: "Southeast Asia",
  EAST_ASIA: "East Asia",
  SOUTH_ASIA: "South Asia",
};

const STATUS_STYLES = {
  PASS: { bg: "#dcfce7", border: "#16a34a", text: "#14532d" },
  WARN: { bg: "#fef9c3", border: "#ca8a04", text: "#713f12" },
  NEEDS_REVIEW: { bg: "#ede9fe", border: "#7c3aed", text: "#4c1d95" },
  FAIL: { bg: "#fee2e2", border: "#dc2626", text: "#7f1d1d" },
} as const;

const STATUS_LABELS = {
  PASS: "PASS",
  WARN: "WARN",
  NEEDS_REVIEW: "NEEDS REVIEW",
  FAIL: "FAIL",
} as const;

/** A finding's label: severity shown as its verdict, with the WARN reason. */
const SEVERITY_LABELS = {
  INFO: "PASS",
  WARNING: "WARN",
  REVIEW: "NEEDS REVIEW",
  CRITICAL: "FAIL",
} as const;

/** "Salicylic Acid 2%" → { name: "Salicylic Acid", concentrationPct: 2 }. */
function parseIngredient(item: string): { name: string; concentrationPct?: number } {
  const match = item.match(/^(.*?)[\s:]+(\d+(?:\.\d+)?)\s*%$/);
  if (match?.[1] && match[2]) {
    return { name: match[1].trim(), concentrationPct: Number(match[2]) };
  }
  return { name: item };
}

function parseList(raw: string): string[] {
  return raw
    .split(/[\n,]+/)
    .map((item) => item.trim())
    .filter(Boolean);
}

export default function ComplianceCheckerPage() {
  const [productName, setProductName] = useState("Brightening Night Cream");
  const [market, setMarket] = useState<Market>("EU_1223");
  const [ingredientsRaw, setIngredientsRaw] = useState(
    "Aqua, Glycerin, Hydroquinone"
  );
  const [productType, setProductType] = useState<ProductType | "">("");
  const [productCategory, setProductCategory] = useState<ProductCategory | "">("");
  const [claimsRaw, setClaimsRaw] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [verdict, setVerdict] = useState<ComplianceVerdict | null>(null);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setVerdict(null);

    try {
      const response = await fetch("/api/check", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          productName,
          market,
          productType: productType || undefined,
          productCategory: productCategory || undefined,
          ingredients: parseList(ingredientsRaw).map(parseIngredient),
          claims: parseList(claimsRaw),
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        setError(data.error ?? "Compliance check failed");
        return;
      }
      setVerdict(data as ComplianceVerdict);
    } catch {
      setError("Network error while calling /api/check");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ maxWidth: 720, margin: "40px auto", padding: "0 20px" }}>
      <h1 style={{ fontSize: 28, marginBottom: 8 }}>
        Cosmetics Compliance Checker
      </h1>
      <p style={{ color: "#475569", marginTop: 0, marginBottom: 24 }}>
        Validate INCI ingredients and marketing claims against each
        market&apos;s regulatory rule cards.
      </p>

      <form
        onSubmit={handleSubmit}
        style={{
          display: "grid",
          gap: 16,
          backgroundColor: "#ffffff",
          padding: 24,
          borderRadius: 12,
          border: "1px solid #e2e8f0",
        }}
      >
        <label style={{ display: "grid", gap: 6 }}>
          <strong>Product Name</strong>
          <input
            value={productName}
            onChange={(e) => setProductName(e.target.value)}
            required
            style={{
              padding: 10,
              borderRadius: 8,
              border: "1px solid #cbd5e1",
            }}
          />
        </label>

        <label style={{ display: "grid", gap: 6 }}>
          <strong>Target Market</strong>
          <select
            value={market}
            onChange={(e) => setMarket(e.target.value as Market)}
            style={{
              padding: 10,
              borderRadius: 8,
              border: "1px solid #cbd5e1",
            }}
          >
            {REGIONS.map((region) => (
              <optgroup key={region} label={REGION_LABELS[region] ?? region}>
                {MARKET_OPTIONS.filter((m) => m.region === region).map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name}
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
        </label>

        <label style={{ display: "grid", gap: 6 }}>
          <strong>Product Type (optional)</strong>
          <select
            value={productType}
            onChange={(e) => setProductType(e.target.value as ProductType | "")}
            style={{
              padding: 10,
              borderRadius: 8,
              border: "1px solid #cbd5e1",
            }}
          >
            <option value="">Not specified (strictest limits apply)</option>
            <option value="LEAVE_ON">Leave-on</option>
            <option value="RINSE_OFF">Rinse-off</option>
          </select>
        </label>

        <label style={{ display: "grid", gap: 6 }}>
          <strong>Product Category (optional)</strong>
          <select
            value={productCategory}
            onChange={(e) => setProductCategory(e.target.value as ProductCategory | "")}
            style={{
              padding: 10,
              borderRadius: 8,
              border: "1px solid #cbd5e1",
            }}
          >
            <option value="">Not specified (field-of-use limits shown as warnings)</option>
            {Object.entries(PRODUCT_CATEGORY_LABELS).map(([value, label]) => (
              <option key={value} value={value}>
                {label}
              </option>
            ))}
          </select>
        </label>

        <label style={{ display: "grid", gap: 6 }}>
          <strong>
            Ingredients (comma or newline separated; add a percentage like
            &quot;Salicylic Acid 2%&quot; to check limits)
          </strong>
          <textarea
            rows={3}
            value={ingredientsRaw}
            onChange={(e) => setIngredientsRaw(e.target.value)}
            required
            style={{
              padding: 10,
              borderRadius: 8,
              border: "1px solid #cbd5e1",
            }}
          />
        </label>

        <label style={{ display: "grid", gap: 6 }}>
          <strong>Marketing Claims (optional)</strong>
          <textarea
            rows={2}
            value={claimsRaw}
            onChange={(e) => setClaimsRaw(e.target.value)}
            placeholder="e.g., cures eczema"
            style={{
              padding: 10,
              borderRadius: 8,
              border: "1px solid #cbd5e1",
            }}
          />
        </label>

        <button
          type="submit"
          disabled={loading}
          style={{
            padding: "12px 16px",
            borderRadius: 8,
            border: "none",
            backgroundColor: "#0f172a",
            color: "#ffffff",
            fontWeight: 600,
            cursor: loading ? "not-allowed" : "pointer",
          }}
        >
          {loading ? "Checking compliance..." : "Check Compliance"}
        </button>
      </form>

      {error && (
        <div
          style={{
            marginTop: 20,
            padding: 16,
            borderRadius: 8,
            backgroundColor: "#fee2e2",
            color: "#7f1d1d",
          }}
        >
          {error}
        </div>
      )}

      {verdict && (
        <section
          style={{
            marginTop: 24,
            padding: 20,
            borderRadius: 12,
            backgroundColor: STATUS_STYLES[verdict.status].bg,
            border: `1px solid ${STATUS_STYLES[verdict.status].border}`,
            color: STATUS_STYLES[verdict.status].text,
          }}
        >
          <div style={{ fontSize: 20, fontWeight: 700, marginBottom: 6 }}>
            Verdict: {STATUS_LABELS[verdict.status]}
          </div>
          <p style={{ marginTop: 0 }}>{verdict.summary}</p>

          {verdict.findings.length > 0 && (
            <ul style={{ paddingLeft: 20, marginBottom: 0 }}>
              {verdict.findings.map((finding, idx) => (
                <li key={`${finding.target}-${idx}`} style={{ marginBottom: 8 }}>
                  <strong>
                    [{SEVERITY_LABELS[finding.severity]}
                    {finding.warnReason ? ` · ${WARN_REASON_LABELS[finding.warnReason]}` : ""}]
                  </strong>{" "}
                  <code>{finding.target}</code> — {finding.message}{" "}
                  <em>({finding.citation})</em>
                </li>
              ))}
            </ul>
          )}

          {verdict.notCovered.length > 0 && (
            <div style={{ marginTop: 16, fontSize: 14 }}>
              <strong>Not checked here (handle separately):</strong>
              <ul style={{ paddingLeft: 20, marginBottom: 0 }}>
                {verdict.notCovered.map((item) => (
                  <li key={item}>{item}</li>
                ))}
              </ul>
            </div>
          )}
        </section>
      )}
    </main>
  );
}
