# External expansion round 3 (14 Dec 2026)

**Goal:** a verdict plus an expansion. Each reviewer gives a short verdict, then **expands** one entry's plan: finds what is missing and proposes concrete new features and ideas, the way the founder added the Masar driver app ("drivers see upcoming deliveries, Start journey, Delivered, tracking") on 14 Dec. Claude reads each reply on its own and merges what the founder picks into the entry's `plan.md`.

| Entry | Reviewer | Reads | Writes |
|---|---|---|---|
| Masar (Business) | Astra 6.3 high | `docs/plan/business/plan.md` + HAV repo | `docs/reviews/masar-ideas-astra.md` |
| Dubai-io (Personal) | Muse Max | `docs/plan/personal/plan.md` + `architecture.md` | `docs/reviews/dubai-io-ideas-muse.md` |
| Majlis (Societal) | DeepSeek 4 (OpenCode) | `docs/plan/societal/plan.md` | `docs/reviews/majlis-ideas-deepseek.md` |
| Portfolio (all three, run last) | Muse Max | all three `plan.md` | `docs/reviews/portfolio-ideas-muse.md` |

Earlier rounds (reviews, not expansions): commits `b569dae`, `fd6bb96`. After the replies arrive, Claude merges the chosen ideas into each `plan.md` and removes the reply files (git history keeps them).

---

## Block A: contest facts, rules and reply format (every reviewer reads this)

```text
CONTEXT: Create AI Agents Championship (Dubai Chamber of Digital Economy). Facts from the official site and the participant email of 14 Dec 2026:
- Categories: Best Societal AI Agent ("improve communities, society, or everyday life … a real societal challenge … positive change in Dubai and beyond"); Best Personal AI Agent ("help people live better every day … understands individual needs and makes daily life simpler, smarter, and more manageable"); Best Business AI Agent ("public- or private-sector use … transform how an organization works … improves services, operations, decision-making, or customer experiences and delivers measurable value").
- "An AI Agent is more than a chatbot. It can understand a goal, make decisions, use tools and take action."
- Submission deadline: 4 January 2027, 23:59 GST. Each entry submits: a working AI agent prototype, a pitch deck, a 2-minute demo video, and a 6-minute pitch video that includes the demo. English only.
- 12 finalists go to the Grand Finale in Dubai on 6 May 2027, where the agent must be fully working, live on stage, "not an MVP".
- Terms: original work, not copied or taken from an existing repository; the participant is the sole owner; no political, religious or immoral content; comply with UAE law.
- The official judging rubric is not yet available. Do not invent criteria; say when you assume one.
- Today is 14 Dec 2026: 21 days to the deadline. One founder builds three entries with AI coding agents.

PRODUCT RULES THE FOUNDER HAS FIXED:
1. No status such as Delivered, Paid, Booked or Confirmed without an authoritative event (a person's action or a verified provider response). AI text never sets a status.
2. Every number carries its source and date; estimates are labelled; demo or synthetic data is visibly labelled.
3. Nothing is sent, shared or changed without the user's explicit approval of exactly that action.
4. Proactive messages come from deterministic schedules or rules, not from an LLM polling; no background location tracking.
5. Memory about a person is either told by them or shown as a visible guess they can confirm or reject; sensitive traits (religion, health, ethnicity, family, politics) are never inferred.
6. No other company's name, logo or look in the product or the submission; no government branding.
An idea that needs one of these rules bent is still welcome: list it, name the rule, and say what would have to change. The founder decides; do not drop it silently.

HOW TO EXPAND
- Think as every person who touches the product (for example: user, manager, staff, customer, newcomer, maker, judge). Ask: what would they expect that the plan does not give them yet?
- Be concrete: each feature is a small spec someone could build, not a slogan. Reuse what already exists in the plan and the code where you can, and say what you reuse (cite file paths when you have repo access).
- Prefer ideas that make the agent visibly understand, decide, use tools and act, and ideas that produce a measurable result a judge can see.
- Do not invent facts, numbers, laws or contest rules. Mark anything you are unsure of as UNVERIFIED. Use generic pattern names ("last-mile delivery driver app"), never other companies' names, in proposed product copy.
- Plain English. At most 300 lines.

REPLY FORMAT (exactly these sections)
# <Entry> expansion — <your model name> — 14 Dec 2026
## 1. Verdict
One of: Ready to build as planned / Build with changes / Rethink. Then 3–5 lines why: how strong the entry is for its category today, the biggest weakness, and whether the 21-day plan is realistic.
## 2. Gaps (what is missing), ranked
| # | Severity (blocker / major / minor) | Gap | Who notices it (user role / judge) | What to add |
## 3. New features (8–12)
For each feature:
### <n>. <Feature name>
- **Who and what:** the user, what they see and tap, what the agent does.
- **Why it matters:** value for the user, and what a judge sees.
- **Builds on:** existing parts of the plan or code it reuses.
- **Effort:** S / M / L (one developer with AI coding agents). **When:** before 4 Jan / March / May.
- **Rules:** which product rules apply and how the feature stays within them, or which rule it would need bent.
## 4. Top 3 to add before 4 Jan
Why these three, what they push out of the 21 days, and how they change the 2-minute demo.
## 5. Pitch ideas
The opening hook, the "wow" moment, and the one number that proves value.
## 6. Bigger bets for March and May
## 7. Ideas considered and parked, with the reason
## 8. Questions for the founder
```

---

## Round 3b: Dubai-io coding orchestrator, 4 slices (14 Dec)

Founder, 14 Dec: Dubai-io's coding menu in VS Code should have an orchestrator that talks to multiple agents signed in via hooks; "review now, build for March" (it stays LATER for January, D25). Design: `docs/plan/personal/architecture.md` (§4.5 Workspace, §5 harness, §7 adapters, §15 Claude's 9 Dec review), concept images in `docs/plan/dubai-io harness/`.

Every slice reviewer reads the **whole** `architecture.md` but writes only about its slice. Reply format: Block A, with two changes: section 4 is "Top 3 for the March build" (not before 4 Jan), and add a final section `## 9. Seams`: anything that depends on another slice (contracts, events, approvals, memory) so Claude can join the four replies.

| Slice | Covers | Reviewer | Writes |
|---|---|---|---|
| Runtime | Orchestrator loop (classify, split, fan out, merge), adapter lifecycle for Claude Code, Codex, Gemini and OpenCode CLIs, detecting install and sign-in without reading credentials, hooks and event streams, cancel/resume, token and cost tracking, provider terms for automating signed-in CLIs | Astra 6.3 high | `docs/reviews/dubai-io-orch-runtime-astra.md` |
| Product | Where the coding menu lives (VS Code extension, Electron Workspace or Code-OSS), the user flow (goal → proposed split → pick agents → run → review queue → merge), why it is a *personal* agent feature, the 7 concept images (keep / fix / drop, with §15.3), the March pitch beat | Muse Max | `docs/reviews/dubai-io-orch-product-muse.md` |
| Safety | One writer per workspace, worktrees and file locks, approval before merge / push / send, secrets never passed to agents, one agent's output treated as data by the next (no prompt injection across agents), budgets and a kill switch, failure paths, completeness of §10.1 tests, mapping to rules 1–10 | DeepSeek 4 (OpenCode) | `docs/reviews/dubai-io-orch-safety-deepseek.md` |
| Repo fit | What exists today (`apps/desktop` Electron and its IPC allowlist, `apps/api` tasks and actions, memory bridge), the January one-tool slice vs the March orchestrator, contradictions between `architecture.md`, `PLAN.md` and code, build order and test plan; the founder's Claude Report extension (`g:\Haitham\VsCode\ide-companio`, read-only) as a reusable piece for activity and status | Codex | `docs/reviews/dubai-io-orch-repo-codex.md` |

---

## Entry directions

### Masar (Business)

```text
ENTRY: "Masar". An operations agent for companies that deliver from their own warehouses. Managers ask in English or Arabic and get exact answers through agentic composable SQL (the model fills one strict query form; a compiler writes the SQL; unsupported questions are refused honestly). A solver proposes warehouse → vehicle → route plans that a manager approves. Drivers use a phone page: today's deliveries, Start journey, Delivered with proof or Not delivered with a reason, location shared only during the journey. The manager tracks the day live and re-plans.

Expand in these directions:
- Each role's day, end to end: dispatcher, warehouse staff, driver, operations manager, executive, and the customer receiving the delivery. What does each still lack?
- The warehouse side before the van leaves, and the return to the warehouse after the run.
- What happens when things go wrong during the day, and how the agent proposes the fix.
- Making composable SQL visibly agentic: the agent noticing something from the compiled numbers and proposing an action.
- Measurable value a business judge can see in a 2-minute demo.
```

### Dubai-io (Personal)

```text
ENTRY: "Dubai-io". A personal AI agent for people who live and work in Dubai: a memory the user can see and correct, a chat grounded in that memory, a proactive daily feed of what needs attention (currently named "Dots", which must be renamed because it is now another company's product name), a desktop status bar, and, as a secondary capability, building small personal tools from the user's memory. Every side effect waits for a one-tap approval. It complements the UAE government's own assistant, which handles official services.

Expand in these directions:
- A Dubai resident's week: work, home, family logistics, money, car, errands, newcomers' first month. What would make them open the app every day?
- What only a Dubai-local, trust-first agent can do that large global personal agents (launched Sept–Oct 2026) do not.
- Ways to make the visible memory feel useful, not just safe.
- Three new names for the daily feed (mark them UNVERIFIED for trademark).
- One personal outcome that a 2-minute demo can show end to end.
```

### Majlis (Societal)

```text
ENTRY: "Majlis". A community agent for people who live in Dubai: answers newcomers' questions from residents' posts with citations, or routes the question to the right group or people; routes help requests and follows up; screens posts for scams and hateful, political or religious content before publishing; summarises long threads; helps home businesses and families launch a campaign and a simple shop page where orders arrive as chat requests the maker confirms; matches people and families by shared interests, neighbourhood, life stage and languages they choose to list (community of origin only by mutual opt-in, coarse location only). Recommendations use a two-tower model.

Expand in these directions:
- Each person's journey: newcomer, long-time resident who answers, volunteer, home maker, moderator, family looking to connect.
- What the agent decides and does on its own (within approval rules), beyond a feed and a recommender.
- Social impact a judge can measure, even with few real users at first.
- Safety, trust and cold-start ideas that are also features users would like.
```

### Portfolio (run last)

```text
PORTFOLIO: one founder, three entries (Dubai-io Personal, Majlis Societal, Masar Business), 21 days left. Dubai-io and Majlis share an identity and memory layer; Masar shares nothing with them.

In at most 150 lines: ideas that help all three at once (recording, demo data, deck structure, user testing in one session); how to keep the three clearly different ideas under the "one idea, one category" rule; and, if only one entry can get a new feature before 4 Jan, which feature in which entry would most raise its chance of reaching the 12 finalists.
```
