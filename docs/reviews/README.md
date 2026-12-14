# External reviews: round 3 (14 Dec 2026)

**How to use:** for each entry, paste into the reviewer LLM, in this order: **Block A** (contest facts and rules), the entry's **prompt**, then the full text of the entry's `plan.md`. Use one chat per entry. Run the **portfolio prompt** last, in a fresh chat, with Block A and all three plans attached.

| Prompt | Paste with | Save the reply as |
|---|---|---|
| Masar (Business) | `docs/plan/business/plan.md` | `docs/reviews/masar-<llm>.md` |
| Dubai-io (Personal) | `docs/plan/personal/plan.md` | `docs/reviews/dubai-io-<llm>.md` |
| Majlis (Societal) | `docs/plan/societal/plan.md` | `docs/reviews/majlis-<llm>.md` |
| Portfolio (all three) | all three `plan.md` files | `docs/reviews/portfolio-<llm>.md` |

`<llm>` is the reviewer's name in lowercase (gpt, gemini, deepseek, grok, muse…). Two different reviewers per entry; where they agree is signal. After the replies arrive, Claude merges them into each `plan.md` and removes the reports (git history keeps them). Earlier rounds: commits `b569dae`, `fd6bb96`.

---

## Block A: contest facts and review rules (paste first, every time)

```text
CONTEXT: Create AI Agents Championship (Dubai Chamber of Digital Economy). Facts from the official site and the participant email of 14 Dec 2026:
- Categories: Best Societal AI Agent ("improve communities, society, or everyday life … a real societal challenge … positive change in Dubai and beyond"); Best Personal AI Agent ("help people live better every day … understands individual needs and makes daily life simpler, smarter, and more manageable"); Best Business AI Agent ("public- or private-sector use … transform how an organization works … improves services, operations, decision-making, or customer experiences and delivers measurable value").
- "An AI Agent is more than a chatbot. It can understand a goal, make decisions, use tools and take action."
- Submission deadline: 4 January 2027, 23:59 GST. Each entry submits: a working AI agent prototype, a pitch deck, a 2-minute demo video, and a 6-minute pitch video that includes the demo. English only.
- Separate ideas are separate entries under the same email. One idea that fits several categories is submitted once, in one category.
- 12 finalists across four categories go to the Grand Finale in Dubai on 6 May 2027, where the agent must be fully working, live on stage, "not an MVP".
- Terms: original work, not copied or taken from an existing repository; the participant is the sole owner; the agent "has not been used before in any way"; fully commercialised solutions are not eligible; no political, religious or immoral content; comply with UAE law.
- The official judging rubric and Submission Guide are not yet available to us. Do not invent criteria; say when you assume one.
- Today is 14 Dec 2026: 21 days to the deadline. One founder builds all three entries with AI coding agents.

PRODUCT RULES THE FOUNDER HAS FIXED (treat as constraints, but say so if one hurts the entry):
1. No status such as Delivered, Paid, Booked or Confirmed without an authoritative event (a person's action or a verified provider response). AI text never sets a status.
2. Every number carries its source and date; estimates are labelled; demo or synthetic data is visibly labelled.
3. Nothing is sent, shared or changed without the user's explicit approval of exactly that action.
4. Proactive messages come from deterministic schedules or rules, not from an LLM polling; no background location tracking.
5. Memory about a person is either told by them or shown as a visible guess they can confirm or reject; sensitive traits (religion, health, ethnicity, family, politics) are never inferred.
6. No other company's name, logo or look in the product or the submission; no government branding.

HOW TO REVIEW
- Review the plan pasted below as an independent, critical reviewer. Be concrete and specific; skip praise.
- Base every point on the plan's text, the facts above, or public knowledge you are confident in. Mark anything you are unsure of as UNVERIFIED. Do not invent features, numbers, laws or contest rules.
- Every new idea must say: the problem it fixes, the effort (S / M / L for one developer with AI agents), whether it fits before 4 Jan or belongs to March or May, and which product rule (if any) it touches.
- Plain English. At most 250 lines.

REPLY FORMAT (exactly these sections)
# <Entry> review — <your model name> — 14 Dec 2026
## 1. Verdict
Ready to build as planned / Build with changes / Rethink. Then 3 lines why.
## 2. Biggest gaps (max 8, ranked)
| # | Severity (blocker / major / minor) | Gap | Why it matters for judging or for working on 4 Jan | Fix |
## 3. Risks the plan misses or under-rates
## 4. Feasibility in 21 days
What to cut, what to keep, and the order you would build in.
## 5. The 2-minute demo
Rewrite it beat by beat if you would change it. Say what a judge will remember.
## 6. The 6-minute pitch
The story arc, the one number that proves value, and the hardest judge question with a good answer.
## 7. New ideas (max 6)
| Idea | Problem it fixes | Effort | Jan / March / May | Rule touched |
## 8. Questions to ask the organisers or a mentor
## 9. What you could not judge from the plan
```

---

## Prompt: Masar (Business)

```text
ENTRY: "Masar", Best Business AI Agent. An operations agent for companies that deliver from their own warehouses: managers ask questions in English or Arabic and get exact answers through "agentic composable SQL" (the model fills one strict query form; a deterministic compiler writes the SQL; unsupported questions are refused honestly); a solver proposes warehouse → vehicle → route plans that a manager approves; drivers use a phone page to start the journey, mark deliveries with proof, and share location only during the journey; the manager tracks the day live and re-plans.

Pay special attention to:
- Is "composable SQL" a convincing agent for judges, or does it read as a reporting tool? What makes the agent visibly decide and act?
- The planner that turns a question into the form is not built yet. Is the build order in §5 realistic? What is the smallest version that still proves the headline?
- The driver app and live tracking were added on 14 Dec. Is building both tracks in 21 days wise? What would you cut first?
- Measurable value: are the metrics in §4 the right ones for a business judge, and can they be measured honestly on synthetic data plus a small real-user test?
- Eligibility: the code base was shown to one client earlier (not adopted, not deployed). How should the entry handle the "not used before / not taken from an existing repository" terms?
- Driver privacy (employee location), proof of delivery and data protection in the UAE.

The full plan follows.
```

## Prompt: Dubai-io (Personal)

```text
ENTRY: "Dubai-io", Best Personal AI Agent. A personal AI agent for people who live and work in Dubai: a memory the user can see and correct (facts they told it, and guesses shown for confirmation), a chat grounded in that memory, a proactive daily feed of what needs attention, a small desktop status bar, and, as a secondary capability, building small personal tools from the user's memory. Everything with a side effect waits for a one-tap approval. It complements the UAE government's own assistant (MIRA), which handles official services.

Pay special attention to:
- Since September 2026, large labs have launched proactive personal agents (Meta Muse, OpenAI Dots, Claude Duet). The founder designed similar ideas in parallel. How should Dubai-io differentiate so a judge does not ask "why not just use those?" The daily feed is currently called "Dots" and must be renamed: suggest 3 names that are not existing AI product names (mark them UNVERIFIED for trademark).
- Which single personal outcome should the 2-minute demo show, and does the memory make that outcome visibly better?
- Is the harness (tool building) a strength or a distraction for January?
- Privacy and trust: are the memory rules strong enough, and are they visible enough to impress judges?

The full plan follows.
```

## Prompt: Majlis (Societal)

```text
ENTRY: "Majlis", Best Societal AI Agent. A community agent for people who live in Dubai: it answers newcomers' questions from residents' posts (with citations) or routes the question to the right group or people; routes help requests and follows up; screens posts for scams and hateful, political or religious content before publishing; summarises long threads; helps home businesses and families launch a campaign and a simple shop page where orders arrive as chat requests the maker confirms; and matches people and families by shared interests, neighbourhood, life stage and languages they choose to list. Community of origin is used only when a family opts in, matching is mutual opt-in, and location is coarse only. Recommendations use a two-tower model.

Pay special attention to:
- "Where is the agent?": what makes this more than a social feed with a recommender? What should the agent visibly decide and do?
- Matching by community of origin, even when opt-in: is it a societal benefit or a risk under the contest's content rules and UAE norms? How should it be framed or limited?
- Moderation before publishing: is it feasible and accurate enough to show, and how should false positives be handled?
- Cold start: with few or no real users, how can the demo and the impact claims stay honest?
- Is the scope (Q&A, help routing, moderation, summaries, makers' shops, matching) too wide for 21 days? Which one or two jobs carry the entry?

The full plan follows.
```

## Prompt: Portfolio (run last)

```text
PORTFOLIO REVIEW: one founder is entering three separate entries (Dubai-io for Personal, Majlis for Societal, Masar for Business) with 21 days left. Dubai-io and Majlis share an identity and memory layer; Masar shares nothing with them. All three plans follow.

Answer, in this order, in at most 120 lines:
1. Are these genuinely three different ideas under the "one idea, one category" rule? Where could a judge see overlap, and how should each submission avoid it?
2. Is entering all three realistic by 4 Jan? If one entry must get less polish, which one and why?
3. A shared delivery schedule for the three: what to build in parallel, what to record together, and what each video must not share.
4. The three highest-risk items across the portfolio (eligibility, privacy, honesty of claims), with a fix for each.
5. Which entry has the best chance of reaching the 12 finalists, and what single change would raise that chance most?
```
