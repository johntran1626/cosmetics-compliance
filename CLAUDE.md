# Cosmetics Compliance: project rules

Rules for anyone (person or AI agent) changing this project. Personal workflow notes go in
`CLAUDE.local.md`, which is gitignored.

## Verify every change
- Run `./scripts/check.sh` (typecheck, ESLint with zero warnings, ruff, Vitest) and fix failures before calling anything done.
- Keep `PROGRESS.md` and `FEATURE_MAP.md` current.

## Project facts
- Stack: Next.js App Router, strict TypeScript, Zod, Vitest; Python scripts build the rule files.
- Pipeline: `src/lib/schemas/compliance.ts` → `src/lib/rag/ingest.ts` → `src/lib/rag/retrieve.ts` → `src/lib/ai/evaluate.ts` → `src/app/api/check/route.ts`. Results page: `src/app/page.tsx`, `src/app/VerdictView.tsx`.
- Markets and what each one doesn't check: `src/lib/markets/registry.ts`.

## Rules for rule cards
- Every rule card needs an exact citation and quotes copied from a saved official source (`data/sources/`). Existing eval citations must not change unless the source changed.
- Every rule file must pass the rule contract (`src/lib/evals/contract/`): quotes found in the saved source, limits stated in a quote, names printed in the source. Report: `npm run -s contract:report -- <path>`.
- After rebuilding rule files, `python3 -I scripts/verdict_diff.py 'data/rules/<market>/*.json'` must show no verdict changes unless they are intended.
- Free official sources only. Don't buy standards or use paid data.

## Judgement calls
- A reading of the law that isn't stated word for word in a cited source (a new market, a status that isn't verbatim) never ships as a verdict on its own. Add it as a question in `data/decisions/items/<market>.json`; a person decides it at `npm run decisions` (local only). Until then the checker shows "Not yet verified".
- Approved decisions are logged in `data/decisions/log.jsonl` and summarised by country in `docs/DECISIONS.md`. `npm run decisions:status` lists what's open.
- A market goes live only when its questions are decided.
