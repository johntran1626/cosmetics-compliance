"use client";

import { useEffect, useMemo, useState, type CSSProperties, type ReactNode } from "react";
import { WARN_REASON_LABELS, WarnReasonSchema, type WarnReason } from "@/lib/schemas/compliance";
import type { DecisionRequest, DecisionEvent } from "@/lib/decisions/schema";
import type { DecisionsSnapshot, ItemView } from "@/lib/decisions/snapshot";

type Tab = "review" | "approved" | "rejected" | "history";
type Verdict = "PASS" | "WARN" | "FAIL" | "NOT_CHECKED";

const VERDICT_STYLE: Record<Verdict | "NEEDS_REVIEW", { bg: string; border: string; text: string; label: string }> = {
  PASS: { bg: "#dcfce7", border: "#16a34a", text: "#14532d", label: "PASS" },
  WARN: { bg: "#fef9c3", border: "#ca8a04", text: "#713f12", label: "WARN" },
  FAIL: { bg: "#fee2e2", border: "#dc2626", text: "#7f1d1d", label: "FAIL" },
  NEEDS_REVIEW: { bg: "#ede9fe", border: "#7c3aed", text: "#4c1d95", label: "NEEDS REVIEW" },
  NOT_CHECKED: { bg: "#f1f5f9", border: "#64748b", text: "#334155", label: "DON'T CHECK" },
};

const WARN_REASONS = WarnReasonSchema.options;

function Badge({ verdict, reason }: { verdict: Verdict | "NEEDS_REVIEW"; reason?: WarnReason }) {
  const s = VERDICT_STYLE[verdict];
  return (
    <span
      style={{
        display: "inline-block",
        padding: "2px 8px",
        borderRadius: 999,
        fontSize: 12,
        fontWeight: 700,
        background: s.bg,
        color: s.text,
        border: `1px solid ${s.border}`,
        whiteSpace: "nowrap",
      }}
    >
      {s.label}
      {verdict === "WARN" && reason ? ` · ${WARN_REASON_LABELS[reason]}` : ""}
    </span>
  );
}

const card: CSSProperties = {
  background: "#fff",
  border: "1px solid #e2e8f0",
  borderRadius: 12,
  padding: 20,
  marginBottom: 16,
};
const label: CSSProperties = {
  fontSize: 11,
  fontWeight: 700,
  letterSpacing: 0.6,
  color: "#64748b",
  textTransform: "uppercase",
  margin: "16px 0 4px",
};
const button = (kind: "primary" | "plain" | "danger"): CSSProperties => ({
  padding: "8px 14px",
  borderRadius: 8,
  fontSize: 14,
  fontWeight: 600,
  cursor: "pointer",
  border: kind === "plain" ? "1px solid #cbd5e1" : "1px solid transparent",
  background: kind === "primary" ? "#0f172a" : kind === "danger" ? "#fee2e2" : "#fff",
  color: kind === "primary" ? "#fff" : kind === "danger" ? "#991b1b" : "#0f172a",
});
const field: CSSProperties = {
  width: "100%",
  boxSizing: "border-box",
  padding: 8,
  borderRadius: 8,
  border: "1px solid #cbd5e1",
  fontFamily: "inherit",
  fontSize: 14,
};

function date(at: string): string {
  return new Date(at).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}

export default function DecisionsClient() {
  const [snap, setSnap] = useState<DecisionsSnapshot | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>("review");
  const [market, setMarket] = useState<string>("ALL");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    fetch("/api/decisions")
      .then(async (r) => (r.ok ? setSnap(await r.json()) : setError((await r.json()).error)))
      .catch(() => setError("Could not load decisions."));
  }, []);

  async function send(request: DecisionRequest): Promise<boolean> {
    setBusy(true);
    setError(null);
    try {
      const r = await fetch("/api/decisions", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(request),
      });
      const body = await r.json();
      if (!r.ok) {
        setError(body.error ?? "Could not save.");
        return false;
      }
      setSnap(body);
      return true;
    } catch {
      setError("Could not save.");
      return false;
    } finally {
      setBusy(false);
    }
  }

  const marketName = useMemo(() => {
    const names = new Map<string, string>(snap?.markets.map((m) => [m.id, m.name]) ?? []);
    return (id: string) => names.get(id) ?? id;
  }, [snap]);

  if (!snap) {
    return <Shell>{error ? <ErrorBox text={error} /> : <p>Loading…</p>}</Shell>;
  }

  const shown = snap.statuses.filter((s) => market === "ALL" || s.item.market === market);
  const review = shown.filter((s) => s.state === "NEEDS_REVIEW" || s.state === "STALE");
  const approved = shown.filter((s) => s.state === "APPROVED" || s.state === "WAITING_FOR_CLAUDE");
  const rejected = shown.filter((s) => s.state === "REJECTED");
  const usedMarkets = [...new Set(snap.statuses.map((s) => s.item.market))];
  const ctx: Ctx = { snap, marketName, send, busy };

  const tabs: [Tab, string, number?][] = [
    ["review", "Needs review", review.length],
    ["approved", "Approved", approved.length],
    ["rejected", "Rejected", rejected.length],
    ["history", "History"],
  ];

  return (
    <Shell>
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", alignItems: "center", marginBottom: 20 }}>
        {tabs.map(([id, name, count]) => (
          <button
            key={id}
            onClick={() => setTab(id)}
            style={{
              ...button(tab === id ? "primary" : "plain"),
              borderRadius: 999,
            }}
          >
            {name}
            {count !== undefined ? ` (${count})` : ""}
          </button>
        ))}
        <span style={{ flex: 1 }} />
        <label style={{ fontSize: 14 }}>
          Country:{" "}
          <select value={market} onChange={(e) => setMarket(e.target.value)} style={{ ...field, width: "auto" }}>
            <option value="ALL">All</option>
            {usedMarkets.map((id) => (
              <option key={id} value={id}>
                {marketName(id)}
              </option>
            ))}
          </select>
        </label>
      </div>

      {error && <ErrorBox text={error} />}

      {tab === "review" && <ReviewTab items={review} ctx={ctx} />}
      {tab === "approved" && <ApprovedTab items={approved} ctx={ctx} />}
      {tab === "rejected" && <RejectedTab items={rejected} ctx={ctx} />}
      {tab === "history" && <HistoryTab items={shown} ctx={ctx} />}
    </Shell>
  );
}

interface Ctx {
  snap: DecisionsSnapshot;
  marketName: (id: string) => string;
  send: (r: DecisionRequest) => Promise<boolean>;
  busy: boolean;
}

function Shell({ children }: { children: ReactNode }) {
  return (
    <main style={{ maxWidth: 900, margin: "0 auto", padding: "32px 20px 64px" }}>
      <h1 style={{ marginBottom: 4 }}>Decisions</h1>
      <p style={{ marginTop: 0, color: "#475569" }}>
        Questions that need your call. Only you see <Badge verdict="NEEDS_REVIEW" />. Until you decide, users
        of the checker see the affected results as <Badge verdict="WARN" reason="NOT_YET_VERIFIED" />.
      </p>
      {children}
    </main>
  );
}

function ErrorBox({ text }: { text: string }) {
  return (
    <div style={{ ...card, background: "#fee2e2", borderColor: "#fca5a5", color: "#7f1d1d", padding: 12 }}>{text}</div>
  );
}

function Empty({ text }: { text: string }) {
  return <p style={{ color: "#64748b" }}>{text}</p>;
}

// ---------- Needs review ----------

function ReviewTab({ items, ctx }: { items: ItemView[]; ctx: Ctx }) {
  if (items.length === 0) return <Empty text="Nothing needs review. 🎉" />;
  const batches = [...new Set(items.map((s) => s.batch.batch))];
  return (
    <>
      {batches.map((b) => {
        const inBatch = items.filter((s) => s.batch.batch === b);
        return (
          <section key={b} style={{ marginBottom: 32 }}>
            <BatchHeader title={inBatch[0]!.batch.title} batch={b} count={inBatch.length} ctx={ctx} />
            {inBatch.map((s) => (
              <ReviewCard key={s.item.id} s={s} ctx={ctx} />
            ))}
          </section>
        );
      })}
    </>
  );
}

function BatchHeader({ title, batch, count, ctx }: { title: string; batch: string; count: number; ctx: Ctx }) {
  const [open, setOpen] = useState(false);
  const [note, setNote] = useState("");
  return (
    <div style={{ display: "flex", flexWrap: "wrap", gap: 8, alignItems: "center", marginBottom: 12 }}>
      <h2 style={{ margin: 0, fontSize: 18, flex: 1 }}>
        {title} <span style={{ color: "#64748b", fontWeight: 400 }}>({count})</span>
      </h2>
      {!open ? (
        <button style={button("plain")} onClick={() => setOpen(true)}>
          Approve all suggestions in this batch
        </button>
      ) : (
        <div style={{ ...card, width: "100%", marginBottom: 0 }}>
          <div style={{ marginBottom: 8 }}>
            Approve my suggestion for all {count} questions in this batch. Each is logged separately.
          </div>
          <input
            style={field}
            placeholder="Note (optional)"
            value={note}
            onChange={(e) => setNote(e.target.value)}
          />
          <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
            <button
              style={button("primary")}
              disabled={ctx.busy}
              onClick={async () => {
                if (await ctx.send({ action: "approve_batch", batch, note })) setOpen(false);
              }}
            >
              Approve all {count}
            </button>
            <button style={button("plain")} onClick={() => setOpen(false)}>
              Cancel
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

function ReviewCard({ s, ctx }: { s: ItemView; ctx: Ctx }) {
  const [mode, setMode] = useState<"none" | "as" | "reject">("none");
  const { item } = s;
  const sug = item.suggestion;
  return (
    <article style={{ ...card, borderLeft: `4px solid ${VERDICT_STYLE.NEEDS_REVIEW.border}` }}>
      <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
        <Badge verdict="NEEDS_REVIEW" />
        <strong>
          {ctx.marketName(item.market)} · {item.subject}
        </strong>
      </div>

      {ctx.snap.markets.find((m) => m.id === item.market)?.status === "ACTIVE" ? (
        <div style={{ marginTop: 8, fontSize: 13, color: "#475569" }}>
          Users currently see: <Badge verdict="WARN" reason="NOT_YET_VERIFIED" />
          {item.scope === "CONDITIONS_BELOW_NEAR_LIMIT" ? " (only below 80% of the limit)" : ""}
        </div>
      ) : (
        <div style={{ marginTop: 8, fontSize: 13, color: "#475569" }}>
          This country isn&apos;t live yet, so users don&apos;t see anything from it.
        </div>
      )}

      {s.state === "STALE" && <WhatChanged s={s} ctx={ctx} />}

      <div style={label}>What&apos;s the question</div>
      <div>{item.question}</div>

      <div style={label}>What the law says</div>
      {item.lawSays.map((q, n) => (
        <div key={n} style={{ marginBottom: 10, paddingLeft: 12, borderLeft: "3px solid #e2e8f0" }}>
          {q.english ? (
            <>
              <div>“{q.english}”</div>
              <details style={{ fontSize: 13, color: "#475569" }}>
                <summary style={{ cursor: "pointer" }}>Original wording</summary>
                {q.quote}
              </details>
            </>
          ) : (
            <div>“{q.quote}”</div>
          )}
          <div style={{ fontSize: 13, color: "#475569" }}>
            {q.citation}
            {q.url && (
              <>
                {" · "}
                <a href={q.url} target="_blank" rel="noreferrer">
                  view source ↗
                </a>
              </>
            )}
          </div>
        </div>
      ))}

      <div style={label}>My suggestion</div>
      <div style={{ display: "flex", gap: 8, alignItems: "baseline" }}>
        <Badge verdict={sug.verdict} reason={sug.warnReason} />
        <span>{sug.because}</span>
      </div>

      <div style={label}>What users will see</div>
      <div>
        <Badge verdict={sug.verdict} reason={sug.warnReason} /> “{sug.userMessage}”
      </div>

      <div style={label}>If approved</div>
      <div>{item.ifApproved}</div>

      <div style={label}>Example</div>
      <div>
        {item.example.product} → <strong>{item.example.result}</strong>
      </div>

      <Rules ids={item.cardIds} ctx={ctx} />

      {mode === "none" && (
        <div style={{ display: "flex", gap: 8, marginTop: 16, flexWrap: "wrap" }}>
          <button
            style={button("primary")}
            disabled={ctx.busy}
            onClick={() => ctx.send({ action: "approve", itemId: item.id })}
          >
            ✓ Approve {VERDICT_STYLE[sug.verdict].label}
          </button>
          <button style={button("plain")} onClick={() => setMode("as")}>
            Approve as… ▾
          </button>
          <button style={button("danger")} onClick={() => setMode("reject")}>
            ✕ Reject
          </button>
        </div>
      )}
      {mode === "as" && <ApproveAsForm id={item.id} ctx={ctx} onDone={() => setMode("none")} />}
      {mode === "reject" && (
        <ReasonForm
          prompt="Why are you rejecting this? I'll come back with a new suggestion."
          action="✕ Reject"
          ctx={ctx}
          onCancel={() => setMode("none")}
          onSubmit={(reason) => ctx.send({ action: "reject", itemId: item.id, reason })}
        />
      )}
    </article>
  );
}

function WhatChanged({ s, ctx }: { s: ItemView; ctx: Ctx }) {
  const c = s.changes;
  const name = (id: string) => ctx.snap.cards[id]?.target ?? id;
  return (
    <div style={{ marginTop: 12, padding: 12, borderRadius: 8, background: "#fff7ed", border: "1px solid #fdba74" }}>
      <strong>This came back because something changed since your last decision.</strong>
      <ul style={{ margin: "6px 0 0", paddingLeft: 20 }}>
        {c?.question && <li>The question or my suggestion was reworded.</li>}
        {c && c.cardsChanged.length > 0 && <li>Rules updated: {c.cardsChanged.map(name).join(", ")}</li>}
        {c && c.cardsAdded.length > 0 && <li>Rules added: {c.cardsAdded.map(name).join(", ")}</li>}
        {c && c.cardsRemoved.length > 0 && <li>Rules removed: {c.cardsRemoved.join(", ")}</li>}
      </ul>
      <div style={{ fontSize: 13, marginTop: 6 }}>
        If nothing important changed, approving keeps the result as it was.
      </div>
    </div>
  );
}

function Rules({ ids, ctx }: { ids: string[]; ctx: Ctx }) {
  if (ids.length === 0) return null;
  return (
    <details style={{ marginTop: 16 }}>
      <summary style={{ cursor: "pointer", color: "#334155" }}>
        Changes {ids.length} rule{ids.length === 1 ? "" : "s"}
      </summary>
      <ul style={{ fontSize: 13, color: "#475569", columns: ids.length > 8 ? 2 : 1 }}>
        {ids.map((id) => (
          <li key={id}>
            {ctx.snap.cards[id]?.target ?? id} <span style={{ color: "#94a3b8" }}>({ctx.snap.cards[id]?.citation})</span>
          </li>
        ))}
      </ul>
    </details>
  );
}

function ApproveAsForm({ id, ctx, onDone }: { id: string; ctx: Ctx; onDone: () => void }) {
  const [verdict, setVerdict] = useState<"PASS" | "WARN" | "FAIL">("FAIL");
  const [reason, setReason] = useState<WarnReason>("CONDITIONS_OF_USE");
  const [why, setWhy] = useState("");
  return (
    <div style={{ marginTop: 16, padding: 12, borderRadius: 8, background: "#f8fafc", border: "1px solid #e2e8f0" }}>
      <div style={{ display: "flex", gap: 8, flexWrap: "wrap", marginBottom: 8 }}>
        <label>
          Approve as{" "}
          <select style={{ ...field, width: "auto" }} value={verdict} onChange={(e) => setVerdict(e.target.value as typeof verdict)}>
            <option value="PASS">PASS</option>
            <option value="WARN">WARN</option>
            <option value="FAIL">FAIL</option>
          </select>
        </label>
        {verdict === "WARN" && (
          <label>
            Reason{" "}
            <select style={{ ...field, width: "auto" }} value={reason} onChange={(e) => setReason(e.target.value as WarnReason)}>
              {WARN_REASONS.map((r) => (
                <option key={r} value={r}>
                  {WARN_REASON_LABELS[r]}
                </option>
              ))}
            </select>
          </label>
        )}
      </div>
      <textarea
        style={{ ...field, minHeight: 60 }}
        placeholder="Why this verdict instead of my suggestion? (required)"
        value={why}
        onChange={(e) => setWhy(e.target.value)}
      />
      <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
        <button
          style={button("primary")}
          disabled={ctx.busy || !why.trim()}
          onClick={async () => {
            const ok = await ctx.send({
              action: "approve_as",
              itemId: id,
              verdict,
              warnReason: verdict === "WARN" ? reason : undefined,
              reason: why,
            });
            if (ok) onDone();
          }}
        >
          Approve as {verdict}
        </button>
        <button style={button("plain")} onClick={onDone}>
          Cancel
        </button>
      </div>
    </div>
  );
}

function ReasonForm({
  prompt,
  action,
  ctx,
  onCancel,
  onSubmit,
}: {
  prompt: string;
  action: string;
  ctx: Ctx;
  onCancel: () => void;
  onSubmit: (reason: string) => Promise<boolean>;
}) {
  const [why, setWhy] = useState("");
  return (
    <div style={{ marginTop: 16, padding: 12, borderRadius: 8, background: "#f8fafc", border: "1px solid #e2e8f0" }}>
      <div style={{ marginBottom: 6 }}>{prompt}</div>
      <textarea
        style={{ ...field, minHeight: 60 }}
        placeholder="Reason (required)"
        value={why}
        onChange={(e) => setWhy(e.target.value)}
      />
      <div style={{ display: "flex", gap: 8, marginTop: 8 }}>
        <button
          style={button("danger")}
          disabled={ctx.busy || !why.trim()}
          onClick={async () => {
            if (await onSubmit(why)) onCancel();
          }}
        >
          {action}
        </button>
        <button style={button("plain")} onClick={onCancel}>
          Cancel
        </button>
      </div>
    </div>
  );
}

// ---------- Approved / Rejected ----------

function lastEvent(s: ItemView, actions: DecisionEvent["action"][]): DecisionEvent | undefined {
  return [...s.events].reverse().find((e) => actions.includes(e.action));
}

function ApprovedTab({ items, ctx }: { items: ItemView[]; ctx: Ctx }) {
  if (items.length === 0) return <Empty text="No approved decisions yet." />;
  return (
    <>
      {items.map((s) => {
        const e = lastEvent(s, ["approved", "approved_as"]);
        const d = s.decided;
        return (
          <article key={s.item.id} style={card}>
            <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
              {d && <Badge verdict={d.verdict} reason={d.warnReason} />}
              <strong>
                {ctx.marketName(s.item.market)} · {s.item.subject}
              </strong>
              {s.state === "WAITING_FOR_CLAUDE" && (
                <span style={{ fontSize: 12, color: "#9a3412" }}>Waiting for Claude to apply</span>
              )}
            </div>
            <div style={{ fontSize: 14, color: "#475569", marginTop: 6 }}>
              {d?.asSuggested ? "Approved as suggested" : `Approved as ${d?.verdict} instead of ${s.item.suggestion.verdict}`}
              {e ? ` on ${date(e.at)}` : ""}
              {e?.reason ? `: “${e.reason}”` : ""}
            </div>
            <details style={{ marginTop: 8, fontSize: 14 }}>
              <summary style={{ cursor: "pointer" }}>Question</summary>
              <p>{s.item.question}</p>
              <Rules ids={s.item.cardIds} ctx={ctx} />
            </details>
            <Reopen id={s.item.id} ctx={ctx} />
          </article>
        );
      })}
    </>
  );
}

function RejectedTab({ items, ctx }: { items: ItemView[]; ctx: Ctx }) {
  if (items.length === 0) return <Empty text="Nothing rejected." />;
  const subject = (id?: string) => ctx.snap.statuses.find((x) => x.item.id === id)?.item.subject ?? id;
  return (
    <>
      {items.map((s) => {
        const e = lastEvent(s, ["rejected"]);
        const status =
          s.resolution === "REPLACED"
            ? `Replaced by “${subject(s.replacedBy)}”`
            : s.resolution === "DROPPED"
              ? "Dropped: not checked in this market"
              : s.replacedBy
                ? "Open: a new suggestion is waiting in Needs review"
                : "Open: waiting for a new suggestion from Claude";
        return (
          <article key={s.item.id} style={card}>
            <div style={{ display: "flex", gap: 8, alignItems: "center", flexWrap: "wrap" }}>
              <strong>
                {ctx.marketName(s.item.market)} · {s.item.subject}
              </strong>
              <span style={{ fontSize: 12, color: "#475569" }}>{status}</span>
            </div>
            <div style={{ fontSize: 14, marginTop: 6 }}>
              My suggestion was <Badge verdict={s.item.suggestion.verdict} reason={s.item.suggestion.warnReason} />.
              Rejected{e ? ` on ${date(e.at)}` : ""}: “{e?.reason}”
            </div>
            <Reopen id={s.item.id} ctx={ctx} />
          </article>
        );
      })}
    </>
  );
}

function Reopen({ id, ctx }: { id: string; ctx: Ctx }) {
  const [open, setOpen] = useState(false);
  if (!open) {
    return (
      <button style={{ ...button("plain"), marginTop: 12 }} onClick={() => setOpen(true)}>
        Reopen
      </button>
    );
  }
  return (
    <ReasonForm
      prompt="Why reopen it? It goes back to Needs review; the earlier decision stays in History."
      action="Reopen"
      ctx={ctx}
      onCancel={() => setOpen(false)}
      onSubmit={(reason) => ctx.send({ action: "reopen", itemId: id, reason })}
    />
  );
}

// ---------- History ----------

function describe(e: DecisionEvent, s: ItemView): string {
  switch (e.action) {
    case "approved":
      return `Approved ${VERDICT_STYLE[s.item.suggestion.verdict].label} (as suggested)`;
    case "approved_as":
      return `Approved as ${e.verdict}${e.warnReason ? ` · ${WARN_REASON_LABELS[e.warnReason]}` : ""} instead of ${s.item.suggestion.verdict}`;
    case "rejected":
      return "Rejected";
    case "reopened":
      return "Reopened";
    case "applied":
      return "Claude applied your decision";
  }
}

function HistoryTab({ items, ctx }: { items: ItemView[]; ctx: Ctx }) {
  const [q, setQ] = useState("");
  const rows = items
    .flatMap((s) => s.events.map((e) => ({ e, s })))
    .filter(({ s }) => {
      const text = `${s.item.subject} ${ctx.marketName(s.item.market)} ${s.item.question}`.toLowerCase();
      return text.includes(q.toLowerCase());
    })
    .sort((a, b) => b.e.at.localeCompare(a.e.at));
  return (
    <>
      <input style={{ ...field, marginBottom: 12 }} placeholder="Search by ingredient or country" value={q} onChange={(e) => setQ(e.target.value)} />
      {rows.length === 0 ? (
        <Empty text="No decisions recorded yet." />
      ) : (
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 14, background: "#fff" }}>
          <thead>
            <tr style={{ textAlign: "left", color: "#64748b" }}>
              {["When", "Country", "Question", "Decision", "Reason / note"].map((h) => (
                <th key={h} style={{ padding: 8, borderBottom: "1px solid #e2e8f0" }}>
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map(({ e, s }, n) => (
              <tr key={n} style={{ verticalAlign: "top" }}>
                <td style={{ padding: 8, borderBottom: "1px solid #f1f5f9", whiteSpace: "nowrap" }}>{date(e.at)}</td>
                <td style={{ padding: 8, borderBottom: "1px solid #f1f5f9" }}>{ctx.marketName(s.item.market)}</td>
                <td style={{ padding: 8, borderBottom: "1px solid #f1f5f9" }}>{s.item.subject}</td>
                <td style={{ padding: 8, borderBottom: "1px solid #f1f5f9" }}>
                  {describe(e, s)}
                  {e.by === "claude" ? " (Claude)" : ""}
                </td>
                <td style={{ padding: 8, borderBottom: "1px solid #f1f5f9" }}>{e.reason ?? ""}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  );
}
