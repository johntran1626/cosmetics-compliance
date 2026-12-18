# Feature Map — Cosmetics Compliance v2

An AI-powered cosmetics regulatory compliance checker that validates product ingredient lists (INCI) and marketing claims against cosmetic regulations (e.g., FDA MoCRA, EU Regulation 1223/2009) using hybrid RAG and strict structured outputs.

## System Architecture

| Layer | Target File(s) | Purpose | Key Concepts |
| --- | --- | --- | --- |
| **1. Schemas & Contracts** | `src/lib/schemas/compliance.ts` | Define and validate all inputs (product name, market, INCI list with optional %, product type leave-on/rinse-off, product category, claims) and structured compliance verdicts (pass/warn/fail, citations, severity). | Zod, runtime validation, TypeScript type inference, structured outputs |
| **2. Knowledge Ingestion** | `src/lib/rag/ingest.ts` | Parse regulatory annexes and prohibited/restricted ingredient lists into searchable chunks and store their vector embeddings in Postgres. Ruled PDF tables (China STSC, Taiwan TFDA) are read from the PDF's drawn rules and word boxes (`scripts/china_stsc_tables.py`, `scripts/taiwan_pdf_tables.py`); every card quotes its source and a provenance test finds each quote in the saved file. | Chunking, embeddings, `pgvector` |
| **3. Hybrid Retrieval** | `src/lib/rag/retrieve.ts` | Retrieve exact regulatory clauses matching an ingredient or claim by combining keyword search (exact INCI match) and semantic vector search. Rules are inherited down the market lineage (ASEAN → member state); a national overlay card can replace an inherited card for its own market (`overrides`). Genus/species entries match by anchored `namePatterns`; a card with a past `supersededOn` date is no longer retrieved. | Hybrid RAG, full-text search, cosine similarity, Reciprocal Rank Fusion (RRF) |
| **4. AI Compliance Engine** | `src/lib/ai/evaluate.ts` | Send the user's product data + retrieved regulatory clauses to the LLM and force a schema-validated verdict with grounded citations. A rule with a future `effectiveDate` gives WARN with its start date until it is in force. Softened claim wording ("helps") lowers a banned claim to WARN unless the card sets `noSoftening` (China). Permitted (ALLOWED) cards can be limited to or barred from product categories (Japan tar colors) or limited to rinse-off products (Korea colorants). A limit marked `otherwise` ("other products", Korea) applies only when no category-specific limit matches. | Structured outputs, grounding, prompt engineering |
| **5. API Endpoint** | `src/app/api/check/route.ts` | Next.js App Router POST endpoint that validates incoming requests, runs the compliance engine, and returns typed JSON. | Next.js Route Handlers, HTTP status codes, `curl` smoke tests |
| **6. Web UI** | `src/app/page.tsx` | Clean form (market, product type, product category, ingredients with %, claims) for submitting a cosmetic formula/label and viewing color-coded compliance findings with regulatory citations. | React, Next.js App Router, client/server boundaries |
| **7. Evals Harness** | `src/lib/evals/run.ts` | Automated test suite of golden cosmetic formulas (known banned ingredients, tricky drug-vs-cosmetic claims) to measure precision and recall over time. | LLM evals, golden datasets, regression testing |

## Verification & Quality Gates

- `./scripts/check.sh` — Runs `tsc --noEmit` (strict TypeScript) and `vitest run` after every change.
- `curl` smoke tests — Verifies live API endpoints return valid schema-compliant JSON and proper error codes on bad input.
