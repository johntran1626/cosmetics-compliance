"use client";

import { useEffect, useState, type CSSProperties, type FormEvent } from "react";
import type {
  Certificate,
  ComplianceVerdict,
  Market,
  ProductCategory,
  ProductType,
} from "@/lib/schemas/compliance";
import { PRODUCT_CATEGORY_LABELS } from "@/lib/schemas/compliance";
import { activeMarkets, getMarket } from "@/lib/markets/registry";
import { CATEGORY_KO, REGION_LABELS, T, type Lang } from "./i18n";
import { VerdictView } from "./VerdictView";

const MARKET_OPTIONS = activeMarkets();
const REGIONS = Array.from(new Set(MARKET_OPTIONS.map((m) => m.region)));
const LANG_KEY = "checker-lang";

const field: CSSProperties = { padding: 8, borderRadius: 8, border: "1px solid #cbd5e1", fontSize: 15 };
const labelStyle: CSSProperties = { display: "grid", gap: 4 };
const labelText: CSSProperties = { fontSize: 13, fontWeight: 600, color: "#334155" };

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

/** What was submitted, kept with the result so editing the form doesn't change how it reads. */
interface Checked {
  verdict: ComplianceVerdict;
  market: Market;
  claims: string[];
  certificates: Certificate[];
}

function LangToggle({ lang, setLang }: { lang: Lang; setLang: (l: Lang) => void }) {
  const button = (l: Lang, text: string) => (
    <button
      type="button"
      onClick={() => setLang(l)}
      aria-pressed={lang === l}
      style={{
        padding: "4px 12px",
        fontSize: 13,
        fontWeight: 600,
        border: "none",
        borderRadius: 6,
        cursor: "pointer",
        backgroundColor: lang === l ? "#0f172a" : "transparent",
        color: lang === l ? "#ffffff" : "#475569",
      }}
    >
      {text}
    </button>
  );
  return (
    <div
      role="group"
      aria-label="Language"
      style={{ display: "inline-flex", gap: 4, padding: 4, borderRadius: 8, border: "1px solid #e2e8f0", backgroundColor: "#ffffff" }}
    >
      {button("en", "EN")}
      {button("ko", "KR")}
    </div>
  );
}

export default function ComplianceCheckerPage() {
  const [lang, setLangState] = useState<Lang>("en");
  const [productName, setProductName] = useState("Brightening Night Cream");
  const [market, setMarket] = useState<Market>("EU_1223");
  const [ingredientsRaw, setIngredientsRaw] = useState("Aqua, Glycerin, Hydroquinone");
  const [productType, setProductType] = useState<ProductType | "">("");
  const [productCategory, setProductCategory] = useState<ProductCategory | "">("");
  const [claimsRaw, setClaimsRaw] = useState("");
  const [hasHalal, setHasHalal] = useState(false);
  const [halalIssuer, setHalalIssuer] = useState("");
  const [halalNumber, setHalalNumber] = useState("");
  const [halalValidUntil, setHalalValidUntil] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [checked, setChecked] = useState<Checked | null>(null);

  const t = T[lang];
  const halalRequired = (getMarket(market).requiredCertificates ?? []).some((c) => c.type === "HALAL");

  useEffect(() => {
    const saved = window.localStorage.getItem(LANG_KEY);
    if (saved === "en" || saved === "ko") setLangState(saved);
  }, []);

  function setLang(l: Lang) {
    setLangState(l);
    window.localStorage.setItem(LANG_KEY, l);
  }

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setLoading(true);
    setError(null);
    setChecked(null);

    const claims = parseList(claimsRaw);
    const certificates: Certificate[] = hasHalal
      ? [
          {
            type: "HALAL",
            issuer: halalIssuer.trim(),
            number: halalNumber.trim() || undefined,
            validUntil: halalValidUntil || undefined,
          },
        ]
      : [];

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
          claims,
          certificates,
        }),
      });

      const data = await response.json();
      if (!response.ok) {
        setError(data.error ?? "Compliance check failed");
        return;
      }
      setChecked({ verdict: data as ComplianceVerdict, market, claims, certificates });
    } catch {
      setError(t.networkError);
    } finally {
      setLoading(false);
    }
  }

  return (
    <main style={{ maxWidth: 720, margin: "40px auto", padding: "0 20px" }} lang={lang}>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "flex-start", gap: 16 }}>
        <div>
          <h1 style={{ fontSize: 24, margin: "0 0 8px" }}>{t.title}</h1>
          <p style={{ color: "#475569", margin: "0 0 24px", fontSize: 15 }}>{t.intro}</p>
        </div>
        <LangToggle lang={lang} setLang={setLang} />
      </div>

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
        <label style={labelStyle}>
          <span style={labelText}>{t.productName}</span>
          <input value={productName} onChange={(e) => setProductName(e.target.value)} required style={field} />
        </label>

        <label style={labelStyle}>
          <span style={labelText}>{t.market}</span>
          <select value={market} onChange={(e) => setMarket(e.target.value as Market)} style={field}>
            {REGIONS.map((region) => (
              <optgroup key={region} label={REGION_LABELS[region]?.[lang] ?? region}>
                {MARKET_OPTIONS.filter((m) => m.region === region).map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name}
                  </option>
                ))}
              </optgroup>
            ))}
          </select>
        </label>

        <div style={{ display: "grid", gap: 16, gridTemplateColumns: "1fr 1fr" }}>
          <label style={labelStyle}>
            <span style={labelText}>{t.productType}</span>
            <select
              value={productType}
              onChange={(e) => setProductType(e.target.value as ProductType | "")}
              style={field}
            >
              <option value="">{t.productTypeNone}</option>
              <option value="LEAVE_ON">{t.leaveOn}</option>
              <option value="RINSE_OFF">{t.rinseOff}</option>
            </select>
          </label>

          <label style={labelStyle}>
            <span style={labelText}>{t.category}</span>
            <select
              value={productCategory}
              onChange={(e) => setProductCategory(e.target.value as ProductCategory | "")}
              style={field}
            >
              <option value="">{t.categoryNone}</option>
              {(Object.keys(PRODUCT_CATEGORY_LABELS) as ProductCategory[]).map((value) => (
                <option key={value} value={value}>
                  {lang === "ko" ? CATEGORY_KO[value] : PRODUCT_CATEGORY_LABELS[value]}
                </option>
              ))}
            </select>
          </label>
        </div>

        <label style={labelStyle}>
          <span style={labelText}>{t.ingredients}</span>
          <textarea
            rows={3}
            value={ingredientsRaw}
            onChange={(e) => setIngredientsRaw(e.target.value)}
            required
            style={field}
          />
        </label>

        <label style={labelStyle}>
          <span style={labelText}>{t.claims}</span>
          <textarea
            rows={2}
            value={claimsRaw}
            onChange={(e) => setClaimsRaw(e.target.value)}
            placeholder={t.claimsPlaceholder}
            style={field}
          />
        </label>

        <fieldset style={{ display: "grid", gap: 8, margin: 0, padding: 16, borderRadius: 8, border: "1px solid #e2e8f0" }}>
          <legend style={{ ...labelText, padding: "0 4px" }}>{t.certificates}</legend>
          <label style={{ display: "flex", gap: 8, alignItems: "center", fontSize: 15 }}>
            <input type="checkbox" checked={hasHalal} onChange={(e) => setHasHalal(e.target.checked)} />
            {t.hasHalal}
          </label>
          <p style={{ margin: 0, fontSize: 13, color: "#64748b" }}>{halalRequired ? t.halalRequired : t.halalOptional}</p>
          {hasHalal && (
            <div style={{ display: "grid", gap: 12, gridTemplateColumns: "1fr 1fr 1fr", marginTop: 4 }}>
              <label style={labelStyle}>
                <span style={labelText}>{t.issuer}</span>
                <input
                  value={halalIssuer}
                  onChange={(e) => setHalalIssuer(e.target.value)}
                  required
                  placeholder="BPJPH"
                  style={field}
                />
              </label>
              <label style={labelStyle}>
                <span style={labelText}>{t.number}</span>
                <input value={halalNumber} onChange={(e) => setHalalNumber(e.target.value)} style={field} />
              </label>
              <label style={labelStyle}>
                <span style={labelText}>{t.validUntil}</span>
                <input
                  type="date"
                  value={halalValidUntil}
                  onChange={(e) => setHalalValidUntil(e.target.value)}
                  style={field}
                />
              </label>
            </div>
          )}
        </fieldset>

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
            fontSize: 15,
            cursor: loading ? "not-allowed" : "pointer",
          }}
        >
          {loading ? t.checking : t.submit}
        </button>
      </form>

      {error && (
        <div
          role="alert"
          style={{ marginTop: 16, padding: 16, borderRadius: 8, backgroundColor: "#fef2f2", color: "#991b1b", fontSize: 15 }}
        >
          {error}
        </div>
      )}

      {checked && (
        <VerdictView
          verdict={checked.verdict}
          market={checked.market}
          claims={checked.claims}
          certificates={checked.certificates}
          lang={lang}
        />
      )}
    </main>
  );
}
