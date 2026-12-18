# Start Here

Everything about how this project works, on one page. Read this first; the other docs go deeper.

---

## 1. What we're building

An AI checker for cosmetics compliance. You enter a product's ingredients (INCI names), its marketing claims, and a market (US FDA or EU 1223/2009). It returns a **PASS / WARN / FAIL** verdict, and every finding cites the exact rule it's based on.

How a check flows through the code:

```
User form (page.tsx)
  → API (api/check/route.ts)           rejects bad input with a 400
  → Retrieve (rag/retrieve.ts)         keeps only rules for this market, then matches ingredients and claims
  → Evaluate (ai/evaluate.ts)          the AI judges using ONLY those rules, and must cite them
  → Validate (schemas/compliance.ts)   the verdict must match the output schema or it's rejected
  → Verdict back to the user
```

**Status:** the thin slice works end to end with 5 hand-picked rules. **Next:** swap in Postgres + pgvector and load the full FDA/EU ingredient lists.

**Important: which "brain" runs the Evaluate step.** `evaluateCompliance` picks one of three:
1. A model passed in by a test (`llmGenerate`), which is how you mock it.
2. OpenAI, if `OPENAI_API_KEY` is set.
3. Otherwise, **plain rule-matching code** (`evaluateFromRules`), with no AI at all.

Without an API key, `./scripts/check.sh` and the app use option 3. So the current evals prove the plumbing and the rules logic work, **not** that a real LLM gives the right verdicts. Testing a real model is still to do.

---

## 2. How we think: Done → Delegate → Check

One loop for a whole project, one feature, or a single prompt.

1. **Done:** decide what finished looks like *before* opening the AI.
2. **Delegate:** hand over one small step, with what to read and what not to touch.
3. **Check:** verify against your definition of done. If it's wrong, fix your instructions, not just the code.

**The one question before every prompt:** *"How will I know if this worked?"*
If you can't answer in one sentence, figure that out first.

### The prompt card
| Line | What it answers |
| --- | --- |
| **Goal** | What should be different when this is done, and why? |
| **Context** | What should the AI read first? |
| **Constraints** | What must not change? |
| **Done when** | How will you check it worked? |

### Four habits
- **Plan before code** on anything big.
- **One change per prompt.** "And also" means two prompts.
- **Predict, then read.** Guess the result before you look; the difference shows what you didn't say.
- **Three "no, fix it" replies means start over** with a better card.

---

## 3. How we work together

| You | The AI |
| --- | --- |
| Decide what we're building and what "done" means | Handles setup, boilerplate and running checks |
| Write the prompt card for each step | Grades your card first: what's vague, missing or guessable |
| Revise the card | Builds the step, then explains each file in plain English |
| Check the result against "Done when" | Runs `./scripts/check.sh`, reviews edge cases like a senior engineer, and asks you one question to test your understanding |
| Say **"move on"** when ready | Waits. It never runs ahead to the next step on its own. |

Other rules:
- No multiple-choice questions. The AI picks the simplest standard option and explains why in 2 sentences.
- Every new term is explained in one plain sentence before it's used, then added to `docs/GLOSSARY.md`.
- The AI keeps `PROGRESS.md` and `FEATURE_MAP.md` up to date.

---

## 4. Where things live

| File | Read it when you want to… |
| --- | --- |
| `docs/START_HERE.md` | get the whole picture (this page) |
| `docs/WORKFLOW_GUIDE.md` | understand the loop in depth, plus the practice drill |
| `docs/GLOSSARY.md` | look up any term in plain English |
| `docs/INTERVIEW_STUDY_GUIDE.md` | prepare for the Clipboard Health take-home and walkthrough |
| `PROGRESS.md` | see what's done and what's next |
| `FEATURE_MAP.md` | see what each `src/` file is responsible for |
| `GEMINI.md` | see the AI's operating rules (from the Antigravity sessions) |

| Code | What it does |
| --- | --- |
| `src/lib/schemas/compliance.ts` | The contract: allowed input and the exact verdict shape |
| `src/lib/rag/ingest.ts` | The 5 Rule Cards, validated |
| `src/lib/rag/retrieve.ts` | Filters by market, then matches ingredients and claims |
| `src/lib/ai/evaluate.ts` | Grounded AI judgment, validated against the schema |
| `src/app/api/check/route.ts` | The POST endpoint |
| `src/app/page.tsx` | The form and results UI |
| `src/lib/evals/` | Golden cases: checks the right verdict **and** the right citation |

---

## 5. Commands

```bash
./scripts/check.sh   # typecheck + tests + evals: run after every change
npm run dev          # start the app at http://localhost:3000
```

---

## 6. Next step, as a prompt card (example)

> **Goal:** Move rule-card search in `src/lib/rag/retrieve.ts` to Postgres + pgvector so we can load the full FDA/EU lists.
> **Context:** Read `retrieve.ts`, `ingest.ts`, and `src/lib/schemas/compliance.ts` first.
> **Constraints:** Keep `retrieveRelevantRuleCards()`'s inputs and outputs the same so `evaluate.ts` and the evals don't change. Filter by market before scoring.
> **Done when:** `./scripts/check.sh` passes, every eval returns the same citations, and a new test proves an EU-only rule never comes back for a US product.
