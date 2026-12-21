# Cosmetics Compliance Checker

Check a cosmetic product's ingredient list and marketing claims against the official cosmetic regulations of 20 markets. Every finding cites the exact rule it came from.

![Checker result for a night cream in Indonesia: a disease claim and phenoxyethanol over its limit, hydroquinone and a missing halal certificate to check, each with one plain sentence, the official rule and its source](docs/screenshots/checker-fail.jpg)

## What it does

You enter a product: its target market, the ingredients (with percentages if known), the product type (leave-on or rinse-off), the category (skin care, lip product, hair dye...) and any marketing claims. The checker returns:

- **PASS, WARN or FAIL** for the product, and for each ingredient or claim that a rule covers.
- **The rule behind each finding**, cited down to the annex and entry number (for example "EU 1223/2009 Annex III/14"), with the official conditions of use.
- **A reason for every WARN**, so a warning is actionable: near the limit (80% of the cap), percentage missing, banned unless an exception applies, conditions the checker can't verify, a rule not yet in force, and so on.
- **Certificates.** Enter a halal certificate (issuer, number, expiry) and it is shown in the result. Where the law requires one (Indonesia), the product passes that check with it and gets a warning without it.
- **What the check doesn't cover** (notification, labelling language, product information file), so a PASS isn't read as full clearance.

## Markets

| Region | Markets | Source |
| --- | --- | --- |
| North America | United States | 21 CFR (eCFR), color additives and restricted ingredients |
| Europe | European Union | Regulation (EC) 1223/2009, consolidated text, Annexes II-VI |
| Southeast Asia | ASEAN base + Brunei, Cambodia, Indonesia, Laos, Malaysia, Myanmar, Philippines, Singapore, Thailand, Vietnam | ASEAN Cosmetic Directive annexes, with national overlays where a member differs (Indonesia BPOM 25/2025, Thailand) |
| East Asia | China, Japan, South Korea, Taiwan | NMPA STSC 2015, MHLW Standards for Cosmetics, MFDS regulations, TFDA lists |
| South Asia | India | Cosmetics Rules 2020 and BIS IS 4707 Parts 1-4 |
| Middle East | Turkey, Saudi Arabia | TİTCK Cosmetic Products Regulation annexes, SFDA ingredient lists |

The UAE is registered but not live: its ingredient lists are only published in a paid standard (GSO 1943), and the project uses free official sources only.

Each ingredient, claim or certificate gets one plain sentence saying what's wrong, then the official rule text and its source. The page switches between English and Korean.

Every result is one of three: **Pass**, **Check** (needs a closer look) or **Not allowed**.

**Pass:** everything within its limits, halal certificate on file.

![Pass: phenoxyethanol at 0.5% is under the 1% limit, and the halal certificate entered is shown back](docs/screenshots/checker-pass.jpg)

**Check:** hydroquinone is banned except in one use, phenoxyethanol has a limit but no percentage was given, and no halal certificate was entered.

![Check: three items need a closer look](docs/screenshots/checker-check.jpg)

**Not allowed:** "Cures eczema" is a disease claim, and phenoxyethanol at 1.5% is over the 1% limit.

![Not allowed: a disease claim and phenoxyethanol over its limit, each with its rule and source](docs/screenshots/checker-fail.jpg)

**Korean:** the same result with the KR toggle. Official rule text stays in its original language.

![The not-allowed result in Korean](docs/screenshots/checker-verdict-ko.jpg)

## How a check works

```
ingredients + claims
  -> schemas      (Zod: validate input, reject inactive markets)
  -> retrieve     (exact INCI name and alias matching; regional rules inherited, e.g. ASEAN -> Indonesia)
  -> evaluate     (limits by product type and category, dated rules, positive lists)
  -> verdict      (PASS / WARN / FAIL with citations)
```

The verdict is rule-based and deterministic. An LLM can optionally write the verdict, but its output is only accepted if every citation comes from the retrieved rules and it is never milder than the rule-based verdict.

## How the rules are built

Each market's rules are parsed from the official documents (PDF tables, EUR-Lex XHTML, eCFR XML, Word annexes) into JSON **rule cards** in `data/rules/<market>/`. Every card quotes its source, and a shared rule contract checks every market on each test run:

- every quoted passage is found in the saved source file
- every numeric limit appears in the quote
- every ingredient name is printed in the source, or listed in a curated alias file with a note saying how it was verified (for example a CAS-number match in the EU CosIng database)

Golden test cases per market pin known verdicts (a banned ingredient fails, a lookalike claim passes), and tests can pin the date so rules that start or end later are checked on both sides of the date.

## Decisions page

Some rules need a human reading before they can ship as a verdict: wording that could mean two things, a national list that conflicts with another, a limit with conditions the checker can't verify. These go to a local review page instead of being guessed.

![Decisions page with questions waiting for review](docs/screenshots/decisions-page-unslopped.jpg)

Each question suggests a verdict with the official text quoted. The reviewer approves it, approves a different verdict, or rejects it with a reason.

![A question card with its approve and reject buttons](docs/screenshots/decisions-card-buttons.jpg)

Until a question is decided, users of the checker see the affected results as WARN "Not yet verified". Decisions are written to an append-only log; if a rule a decision covers changes later, the approval goes stale and comes back for review. A market can't go live while it has undecided questions.

| Approved | History |
| --- | --- |
| ![Approved tab](docs/screenshots/decisions-approved-tab.jpg) | ![History tab](docs/screenshots/decisions-history-tab.jpg) |

Every approved decision is listed by country, in plain English, in [docs/DECISIONS.md](docs/DECISIONS.md). Terms are explained in [docs/GLOSSARY.md](docs/GLOSSARY.md).

## Run it

Requires Node.js 20+.

```bash
npm install
npm run dev            # checker at http://localhost:3000
npm run decisions      # dev server, opens the decisions page
./scripts/check.sh     # typecheck, ESLint, ruff and the test suite
```

The API takes the same input as the form:

```bash
curl -s http://localhost:3000/api/check \
  -H 'Content-Type: application/json' \
  -d '{"productName":"Night Cream","market":"EU_1223","productType":"LEAVE_ON","productCategory":"SKIN_CARE","ingredients":["Aqua","Hydroquinone",{"name":"Salicylic Acid","concentrationPct":1.9}],"claims":["Cures eczema"]}'
```

Other reports:

```bash
npm run decisions:status   # what has been decided, and which markets are ready
npm run sources:report     # saved sources, in-force dates, rules starting or ending soon
npm run contract:report -- data/rules/eu   # rule-contract failures for one market
```

## Stack

Next.js (App Router), strict TypeScript, Zod, Vitest. The rule builders in `scripts/` are Python.

## Limitations

- This is a screening tool, not legal advice. A qualified regulatory reviewer should confirm results before a product ships.
- It checks ingredients and claims only. Registration, notification, labelling language and packaging are outside its scope and are listed on each verdict. Certificates are taken as entered, not verified with the issuer.
- Claims are checked against each market's published claim rules (ASEAN, China, Japan, Korea, Taiwan, and a few US examples). In the EU, Turkey, Saudi Arabia and India only claims to treat, cure or prevent a disease are matched. Every verdict says how far claims were checked.
- Ingredient matching is by exact INCI name or known alias, with no fuzzy guessing. A misspelled or unknown name gets no finding (except in China, which flags ingredients missing from its inventory), so use INCI names.
