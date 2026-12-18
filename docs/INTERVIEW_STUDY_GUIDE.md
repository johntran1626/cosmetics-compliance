# Applied AI Interview Study Guide
**Tailored for:** Clipboard Health, Sales Operations Analyst

---

## Part 0: What the Job Description Tells Us

### The process
| Stage | What it is | What they're really checking |
| --- | --- | --- |
| **Application review** | Your experience and things you've built | *Evidence of building*: link real projects (this one counts) |
| **Take-home** | About 2 hours, a fictional company with a mock website and CRM, 48 hours to finish, AI tools encouraged | Can you direct AI, ship something that works, and catch its mistakes? |
| **Technical walkthrough** | 30 min: demo, explain your decisions, make a small live change | Do you *understand* what the AI built for you? Can you change it safely under pressure? |
| **Manager interview** | 30 min: communication, ownership, judgment, ambiguity | When do you act and when do you ask? What do you do when your system breaks? |

### The phrases that matter most (quoted from the posting)
- *"Write specs and prompts, supervise AI agents, and **rigorously QA their output before it touches production data**."* This is the **Done → Delegate → Check** loop, almost word for word.
- *"Understand **where it can fail** and **how to verify** its work."* Expect "how do you know it's right?" more than once.
- *"Work through ambiguous requests... **figure out what is actually needed**."* The take-home prompt will probably be loose on purpose.
- *"Comfortable being the **last line of defense** before changes affect production systems."* Never write straight to the CRM.
- *"When something you own breaks... **look for the underlying problem**."* Fix the root cause, not just the symptom.

### What the work actually involves
- **Data quality:** merges, deduplication, account mapping, enrichment. This is the most likely theme of the take-home.
- **Salesforce:** objects (Account, Contact, Lead, Opportunity), SOQL, flows.
- **SQL and Python:** "strong pluses."
- **Automations:** scripts, scheduled jobs, Slack bots, small web apps.

### How your cosmetics project maps to the role
| They want | What this project already proves | What it doesn't prove yet |
| --- | --- | --- |
| Directing AI with specs | Schema-first, grounded prompts, required citations | — |
| Verifying AI output | Zod validation on every output, golden-case evals | **The evals run against rule-matching code, not a real LLM.** Fix this or be upfront about it. |
| Data quality | Rule Cards validated when they're loaded | Nothing on dedupe, merges or mapping |
| SQL / Python | — | Neither. The project is TypeScript. |
| CRM / Salesforce | — | Nothing |

**Takeaway:** the project shows *how you think*. It doesn't show the *domain*. The best extra prep is a practice take-home in Python + SQL on a mock CRM (Part 4).

---

## Part 1: Terms in Plain English

### AI and verification
- **Schema / Contract:** A form + strict rules on every field (required or optional, allowed choices) that both your code and the AI must follow.
- **Structured outputs:** A normal AI reply + forced into a fixed JSON format instead of paragraphs.
- **Runtime validation (Zod / Pydantic):** Type checking + done *while the program runs*, so odd AI output gets blocked before it's saved. Pydantic is the Python equivalent of Zod.
- **Grounding:** Asking the AI a question + making it answer *only* from the facts you gave it, with a quote or citation.
- **Golden cases:** Test inputs + the answer you already know is right, written *before* the build.
- **Evals:** Automated tests + aimed at the AI's answers, checking both the answer and the evidence.
- **Hallucination:** An AI answer + stated confidently but not supported by the input.

### Sales ops and data
- **CRM (Customer Relationship Management):** A database of companies and people a sales team talks to + the history of every deal (Salesforce is the biggest one).
- **Account / Contact / Lead / Opportunity:** The core Salesforce records: a company, a person at that company, an unqualified person, and a potential deal.
- **SOQL:** SQL + Salesforce's own version for querying its records.
- **Salesforce Flow:** An automation + built by clicking in Salesforce instead of writing code (like "when a deal closes, alert the manager").
- **Deduplication (dedupe):** Finding records + that are really the same company or person entered twice.
- **Merge:** Combining duplicates + deciding which record survives and which field values win.
- **Account mapping:** Linking records + to the right parent account (for example, contacts to companies, or facilities to their parent health system).
- **Enrichment:** A thin record + extra fields filled in from another source (like facility type pulled from a website).
- **Normalization:** Messy text + cleaned into one standard form (`"Sunrise Care, LLC"` and `"sunrise care"` both become `sunrise care`), so matching works.
- **Dry run:** Running a change + without saving it, so you can review exactly what *would* change first.
- **Idempotent:** A script + safe to run twice: the second run changes nothing and creates no duplicates.
- **Audit log:** A change + recorded with its before value, after value, reason and time, so it can be reviewed or undone.

---

## Part 2: How to Think: Done → Delegate → Check

**The one question:** *"How will I know if this worked?"*

| Step | What you do | In Clipboard's own words |
| --- | --- | --- |
| **Done** | Work out what's actually needed. Define the output and write golden cases with known answers. Write down your assumptions. | *"Figure out what is actually needed"* |
| **Delegate** | Give the AI one small step: what to read and what not to touch. Ask for a plan first on big tasks. | *"Write specs and prompts, supervise AI agents"* |
| **Check** | Run the checks, read what changed, and look at a sample of the output yourself. Use a dry run before anything is written. | *"Rigorously QA their output before it touches production data"* |

### The prompt card
- **Goal:** What should be different when this is done, and why?
- **Context:** What should the AI read or know first?
- **Constraints:** What must not change?
- **Done when:** How will you check it worked?

### Lines to memorize
| Step | Say it like this |
| --- | --- |
| **Done** | *"Before I prompt, I decide what the output looks like and write a few test cases I already know the answer to."* |
| **Delegate** | *"I give the AI one small step at a time, with the files it needs and what it can't touch."* |
| **Check** | *"Nothing touches the CRM until it passes my test cases and I've read a dry-run diff."* |

---

## Part 3: Walkthrough #1: Cosmetics Compliance Checker (This Project)

Use this in the application and the manager interview as **evidence of building**.

**Goal:** Check a cosmetic product's ingredients and marketing claims against US FDA and EU 1223/2009 rules.

### Done (defined first)
- **Setup:** strict TypeScript, Vitest, and `./scripts/check.sh`, a red or green light in about a second.
- **Contract (`src/lib/schemas/compliance.ts`):**
  - **Input:** `productName`, `market` (`"US_FDA"` or `"EU_1223"`), `ingredients` (at least 1), `claims` (optional).
  - **Output:** `status` (`PASS` / `WARN` / `FAIL`), `summary`, and `findings`, each with a **required `citation`**, so the AI can't invent rules.
- **Golden cases:** one per branch: Hydroquinone (EU, FAIL), Salicylic Acid (EU, WARN), Titanium Dioxide (US, WARN), "cures eczema" (US claim, FAIL), Glycerin (PASS).

### Delegate
- **5 hand-picked Rule Cards** instead of thousands of PDFs, each validated when loaded.
- **Retrieve:** `retrieveRelevantRuleCards` filters by market *first*, so an EU ban never fails a US product.
- **Evaluate:** `evaluateCompliance` gives the model only the matched cards and validates its answer with `ComplianceVerdictSchema.parse()`.
- **Expose:** the API route, then the UI.

### Check
- Evals assert **both** the right verdict **and** the right citation, plus blank-input rejection and market isolation.

### Be ready for "how do you know the AI is right?"
Answer honestly: *"The evals run against a rule-based fallback, so they prove the pipeline and the rules logic. The next step is running the same golden cases against the real model, plus cases built to break it: reworded claims, ingredient synonyms, an ingredient that's in no rule, and prompt injection."* Knowing where your own verification falls short is exactly what they're hiring for. Better still, close the gap before the interview.

---

## Part 4: Walkthrough #2: Practice Take-Home (Mock CRM + Website)

**Practice scenario:** *"A fictional healthcare staffing company has a messy CRM of facilities and a mock website for each. Clean up duplicates, enrich each account with facility type and size, and map facilities to parent organizations. QA everything before it touches the CRM."*

**Recommended stack:** Python + SQLite (or pandas) + Pydantic. It practices the SQL and Python they mention, and the mock CRM will probably come as a CSV, a database or a simple API.

### Done (~25 min): the step most candidates skip
- **Read the prompt twice and write down what's actually being asked.** List your assumptions in the README (for example: "two accounts with the same domain are duplicates unless their addresses differ"). This is your answer to "high judgment under ambiguity."
- **Rule zero:** never write directly to the CRM. Produce a **dry-run diff** first.
- **Contract (`EnrichedAccount`):**
  - `qaStatus`: `AUTO_APPROVE` | `NEEDS_HUMAN_REVIEW` | `REJECT`
  - `facilityType`: `SNF` | `ALF` | `HOME_HEALTH` | `HOSPITAL` | `UNKNOWN`
  - `isDuplicateOf`: nullable account ID
  - `parentAccountId`: nullable (for account mapping)
  - `confidence`: `HIGH` | `MEDIUM` | `LOW`
  - `evidenceQuote`: a **required** exact quote from the website
- **5 golden accounts:**
  1. A clean SNF website → `AUTO_APPROVE`, `SNF`, with a real quote.
  2. A broken or vague website → `UNKNOWN` + `NEEDS_HUMAN_REVIEW`. It never guesses.
  3. A duplicate (`"Sunrise Care"` vs `"Sunrise Care, LLC"`, same domain) → `isDuplicateOf` is set.
  4. The wrong website (not healthcare) → `REJECT`.
  5. A facility owned by a larger health system → `parentAccountId` is set.

### Delegate (~50 min, one step per prompt)
1. **Load and normalize** names, domains and phone numbers. Plain code, no AI.
2. **Dedupe with plain code first:** exact matches on normalized domain and name. Use the AI only for fuzzy cases, and send those to review.
3. **Enrich with the AI:** give it only the page text and the record. Require structured output with `evidenceQuote`.
4. **QA gate in code:** check that `evidenceQuote` really appears in the page text. If it doesn't, the record goes to `NEEDS_HUMAN_REVIEW`, whatever the AI said.
5. **Write outputs:** `changes.csv` (the dry-run diff), `review_queue.csv`, and a short QA summary with counts by status.

### Check (~20 min)
- Golden accounts pass. **Read 10 random rows yourself.** Saying that out loud shows you don't just trust the tests.
- Run the script twice; the second run changes nothing (it's idempotent).
- Break-it cases: "skilled nursing" appearing only in a job ad, a page with almost no text, and two facilities sharing a parent company's domain.

### README (~10 min)
Assumptions, how to run it, what's automated and what goes to a human, known limits, and what you'd do with more time.

### Python and SQL to have ready
- `GROUP BY` + `HAVING COUNT(*) > 1` to find duplicates
- `LEFT JOIN ... WHERE right.id IS NULL` to find records with no match
- Normalizing in Python: `.lower().strip()`, removing suffixes like `LLC` and `Inc`, and pulling the domain out of a URL
- Validating every AI response with a Pydantic model

---

## Part 5: The 30-Minute Technical Walkthrough

### Demo your system in 4 minutes
1. **Problem and risk:** *"If the AI wrote straight to the CRM, hallucinations and bad matches would corrupt live sales data."*
2. **Done:** *"I wrote down my assumptions, then defined the output: a QA traffic light and a required evidence quote. I picked 5 accounts with known answers: a clean match, a duplicate, a broken site, the wrong industry and a parent mapping."*
3. **Delegate:** *"Anything deterministic, like normalizing and exact dedupe, I did in code. The AI only handles what needs judgment, and it's grounded on the page text."*
4. **Check:** *"Code verifies the evidence quote, I read a sample by hand, and nothing is applied until it's reviewed as a dry-run diff."*

### The live change
When they ask *"Add a field (for example `hasOpenNursingRoles`) or change a rule"*, run the loop **out loud**:
1. **Done:** *"First I'll define what right looks like."* Add the field to the schema and add one golden-case assertion. It should fail.
2. **Delegate:** prompt the AI with the schema file and tell it not to touch anything else.
3. **Check:** run the checks. The new assertion passes, the old ones still pass, and you look at one real output.

**Know your own code.** They'll ask "why did you do it this way?" about lines the AI wrote. Before the walkthrough, make sure you can explain every file in one sentence.

---

## Part 6: The Manager Interview (Ownership, Judgment, Ambiguity)

Prepare **3 short stories from your own experience**, each told as **Situation → what you did → result → what you changed so it doesn't happen again**:

1. **Ambiguity:** a loosely defined request where you worked out what was really needed. Include *when you asked* and *when you just acted*.
2. **Ownership:** something you built or owned that broke, and how you fixed the **root cause**, not just the symptom.
3. **Catching an AI mistake:** a time AI output looked right but wasn't, how you caught it, and the check you added afterwards. The cosmetics project can supply this one.

**Act or ask:** act when the change is reversible and low-impact; ask when it touches production data, can't be undone, or depends on a business decision that isn't yours.
