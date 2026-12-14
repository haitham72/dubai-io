# Plans: one folder per contest entry

Consolidated 9 Dec 2026 (D26). Each entry keeps 1–3 files. Every older plan, spec, review and handoff is in git tag `archive/docs-2026-12-09`: `git show archive/docs-2026-12-09:<old path>`.

| Folder | Entry | Files |
|---|---|---|
| [`personal/`](personal/) | Best Personal AI Agent: **Dubai-io** | [plan.md](personal/plan.md) · [architecture.md](personal/architecture.md) (harness + desktop) · [application.md](personal/application.md) |
| [`business/`](business/) | Best Business AI Agent: **Masar** (D29, 14 Dec: warehouse → vehicles → routes; agentic composable SQL) | [plan.md](business/plan.md) · [application.md](business/application.md). Code-level fleet plans stay in the `HAV` repo |
| [`societal/`](societal/) | Best Societal AI Agent: **Majlis** (community agent + local makers, D27) | [plan.md](societal/plan.md) · [application.md](societal/application.md) · [ip-and-baseline.md](societal/ip-and-baseline.md) |
| [`Memory/`](Memory/) | Shared memory engine (Personal + Societal) | `memory.md`, `CLAUDE.md`, `_archive/` (**protected Quest references; never move**) |

**Registration is once per participant** (FAQ: "no need to register twice"): fill the "Register Your Interest" form once with Dubai-io's answers and tick all three categories; each entry is submitted separately when submissions open. Full form: `application process - corrected.md` (repo root, founder's file); short template: [`application process.md`](application%20process.md). Each `application.md` starts with its answers.

## Contest milestones (official pages re-checked 9 Dec 2026)

| When | What you deliver | Source note |
|---|---|---|
| **Now (December)** | Register (free; every team member registers individually; one registration covers several applications) | The 7 Oct government press release says registration closes in **December 2026**; the Chamber pages say January 2027 |
| **4 Jan 2027, 23:59 GST** | Four deliverables per entry: working prototype, pitch deck, 2-minute demo video, 6-minute pitch video that includes the demo. Summary report: T&C 2.3; check against the Submission Guide. English only | Participant email, 14 Dec 2026. Portal is open. Internal target: submit 1 Jan, 2–4 Jan buffer |
| 16 Dec 2026, 15:00–17:30 GST | Workshop 3: Validate Your Agent with Real Users | Participant email |
| 17 Dec 2026, 15:00–16:00 GST | Thursday Community Q&A | Participant email |
| 29 Dec 2026 | Mentor Circle closes | Participant email |
| 12 finalists | 12 finalists across four categories (semi-final dates not published) | Participant email |
| 6 May 2027 | Grand Finale in Dubai: a fully working agent, live, "not an MVP" | Participant email |

No page publishes judging weights or file limits. Ask the organisers (see `docs/Researches/contest.md`, 14 Dec section, for the question list).

---

## January 2027 submission playbook (D23, revised D25)

**Locked:** 7 December 2026 (Decision D23); revised 9 December 2026 (D25: Personal adds the desktop status bar and personal tools; Business adds dispatch planning and live tracking; Societal open)  
**Official Contest Portal:** [dubaichamberdigital.com/en/create-ai-agents](https://www.dubaichamberdigital.com/en/create-ai-agents)  
**Registration & Terms:** [dubaichamberdigital.com/en/create-ai-agents-register-your-interest](https://www.dubaichamberdigital.com/en/create-ai-agents-register-your-interest)  
**Organizer Contact:** `createaiagents@dubaichamber.com`; support (per 14 Dec email): `createaiagents@bncpublishing.net`

---

## 1. Portfolio Overview (3 Independent Entries, 1 Shared Principle)

| Track | Working Name | Pack File | Core Positioning | Memory & Data Boundary |
|---|---|---|---|---|
| **Best Personal AI Agent** | **Dubai-io** | [personal/application.md](personal/application.md) | Daily feed (interim name, D30 done 14 Dec; final name pending founder checks) + memory-grounded chat + desktop status bar; builds small personal tools from your memory (D25). **Complements UAE MIRA** (official gov services) by owning everything outside government. | Sovereign `temporal_note` memory + `cs_*` identity (shared with Societal via explicit opt-in) |
| **Best Business AI Agent** | **Masar** | [business/application.md](business/application.md) | Fleet operations (D29, 14 Dec: warehouse → vehicles → routes; agentic composable SQL as the headline):  bilingual EN/AR voice, Agentic SQL + Policy RAG, dashcam analytics, durable human-in-the-loop approvals, plus vehicle-to-warehouse dispatch planning, route optimisation and live tracking with same-day re-planning (D25). | **Standalone enterprise boundary** — zero personal/social memory; strict RBAC + PII-masked `v_*` views |
| **Best Societal AI Agent** | **Majlis** | [societal/application.md](societal/application.md) | Community agent for Dubai residents: answers newcomers from residents' posts, routes help requests, keeps the space safe, summarises threads, helps families and home businesses launch campaigns and shop pages (order by chat), and matches people by shared interests (D27). | Shares `temporal_note` memory + `cs_*` identity with Personal (opt-in, rule 9 filter, 18+ gate) |

> **Names (D27):** `Dubai-io`, `Masar` and `Majlis`. Run a trademark and domain check on each before the final submission.

---

## 2. Week-by-Week Action Plan (Before Late-Dec / Early-Jan Cutoff)

### This Week (Dec 7–13): Register & Lock Submission Copy
1. **Register today (5 min, 0 uploads needed):** Complete free participant registration at the [DCDE Registration Page](https://www.dubaichamberdigital.com/en/create-ai-agents-register-your-interest). One registration covers all three applications (FAQ confirmed).
2. **Capture portal specifics:** Note the exact January submission cutoff date/time, upload format limits (PDF/MP4/URL), and character limits per form field.
3. **Review & customize the 3 packs:** Check product names, team details (individual or up to 6 members, each registered individually), and paste-ready portal text in files `01`, `02`, and `03`.
4. **Export Pitch Decks & Summary Reports:** Convert each entry's 12-slide outline into slides (Google Slides / Keynote / Figma / PowerPoint → PDF) and export each Summary Report to clean PDF.

### Weeks 2–3 (Dec 14–26): Record Lean MVP Videos & Submit Early
5. **Is a video needed this month?**
   - **For initial registration (this week):** No.
   - **For the January prototype submission:** **Yes** — the championship timeline explicitly requires submitting your **AI Agent prototype/MVP + Pitch Deck + Demo Video + Summary Report** in **January 2027** (and 24 semi-finalists are already announced in **January 2027**, meaning the cutoff is likely very early January or late December). Target recording by **22–26 Dec** so nothing slips. (Superseded 14 Dec: deadline is 4 Jan 2027 23:59 GST.)
6. **Submit early (internal target 1 Jan; 2–4 Jan buffer; was Dec 26–30):** Upload all three entries cleanly ahead of the portal freeze, keeping polished UI/UX and full May-ready builds on a calmer post-submission schedule.

---

## 3. Video Format Guide: Claude / OpenAI Launch Feature Style

Do **not** shoot a pure marketing promo (judges reject vaporware) and do **not** shoot a slow, unedited full-screen UI tour (unfinished UI chrome distracts from your agent engineering). Use the **Claude / OpenAI Launch Feature Video** style. Each entry has **two videos** (participant email, 14 Dec 2026; supersedes the earlier single ~2:30–3:00 video):

**A. 2:00 demo video**
1. **0:00 – 0:15 | Problem:** clean title card + 2-sentence problem statement grounded in verified facts/numbers (no stock-footage fluff).
2. **0:15 – 1:45 | Real agent flow (≈1:30):** tightly cropped screen recordings (1200–1440px window crop or 1.25x zoom) showing **actual working flows**: prompt/voice input → agent planning & tool calls → citation/provenance badges → **human-in-the-loop approval tap** → verifiable outcome. Cut loading pauses; add clean callout captions.
3. **1:45 – 2:00 | Live vs next:** what is live today vs. what scales during the Jan–May Accelerator.

**B. 6:00 pitch video** (embeds the 2:00 demo): problem, users, solution, the 2:00 demo, architecture and safety (one diagram showing safety boundaries, memory isolation/consent, evaluation metrics), validation with real users, roadmap and ask.

---

## 4. Mandatory Compliance & T&C Pre-Submit Checklist

Verify every item below before clicking Submit on any entry:

- [ ] **English only:** Registration form, summary reports, pitch decks, and demo video narration/captions are 100% English (Arabic voice input/output in `Luna Fleet` is demonstrated with clear English subtitles/translations).
- [ ] **T&C §10 Sole Ownership & Originality:** Confirm you hold sole, clean personal ownership of each submitted codebase and have not copied an existing commercial/employer repository. Use the provided origin phrasing (*"inspired by real industry bottlenecks observed professionally, independently architected and built from scratch on synthetic data"*).
- [ ] **Zero retired, office, or third-party names:** Zero mentions of retired project names, royal/government-office titles, or unapproved third-party services in UI, code, decks, reports, or video frames.
- [ ] **T&C §2 Content & Compliance:** Zero political, religious, or immoral content in submitted demos/decks (exclude prayer/faith modules from contest screenshots and recordings).
- [ ] **T&C §2 Data Protection:** Zero real personal, customer, or organizational data in screenshots or demo videos. All demo datasets carry visible `Demo data` / `Synthetic dataset` indicators.
- [ ] **Honest Claims:** Never claim a live government integration (e.g., UAE MIRA, RTA, DEWA, UAE PASS) or live payment where only a sandbox or draft handoff exists.
- [ ] **Dubai Trade License Note (T&C §1):** Not needed to apply or compete; only required if selected as a category winner to disburse the USD 150,000 grant.

## 5. Integrator pre-merge checklist (January recording builds)

Moved here from `docs/reviews/README.md` when `docs/reviews/` was flushed on 11 Dec. The review prompts are at `git show fd6bb96:docs/reviews/README.md`.

- **Before merging:** before merging any review branch or recording build into `main`, the integrator runs a local `/code-review` pass on the branch diff (any plan; no hosted setup needed).
- **Record:** the branch, the findings count by severity, and what happened to each finding (fixed, or accepted with a reason).
- **Scope:** the pass covers bugs and vulnerabilities only. The report-format checks (claims vs code, T&C scrub gates, tests run) still apply unchanged, and a clean review approves nothing by itself.
- **Hosted Code Review:** stays a post-contest decision. If it is ever enabled, bill it to a personal organisation, not an employer's (T&C 10.4).

## 6. Portfolio playbook (round 3, 14 Dec)

Merged from the portfolio expansion by Muse Max (`docs/reviews/portfolio-ideas-muse.md`, removed after merge; in git history). Founder, 14 Dec: "just plan all, after build I will review." Each entry's round-3 changes are in its own `plan.md` (Dubai-io and Majlis: "Round 3" section; Masar: whole plan).

**Shared process, never shared runtime:**
- **One recording rig:** one freeze-and-record checklist for all three (pinned revision, clean start, health commands, gates re-run on the recording commit, a fallback take). Record in one week (29–31 Dec) with the same camera, voice and caption rules; one receipt per entry.
- **One labelling rule, three datasets:** every seeded number shows `Demo data` (Masar: `Synthetic data`), every trigger the user did not cause shows `Demo trigger`, every number carries source and date. Datasets stay separate: a synthetic Dubai-io owner, synthetic Majlis residents, Demo Water Co. Never imply one user across entries.
- **One deck skeleton:** hook, problem, where the agent is, demo beats, how it works, trust and rules, readiness, impact, roadmap. Each entry fills it with its own story.
- **One tester session, three scripts:** consenting adults, one consent form, separate notes per entry. Dubai-io: find the taxi trip, correct it, approve the report. Majlis: ask, route, hold and release, one maker order. Masar: manager, dispatcher and driver on a short real route (synthetic rehearsal, D26). Target: before 25 Dec, so every pitch can quote at least one real event.
- **One scrub gate:** the same grep set before every recording (retired names, government or third-party marks, AI-image claims, Paid or Delivered without an event, unconsented voices). Masar's HAV scrub is the long pole and gates the `apps/masar/` import (D28).

**Keeping three ideas clearly apart ("one idea, one category"):**

| Entry | One sentence a judge repeats | Never on its screen |
|---|---|---|
| Dubai-io (Personal) | Private memory that answers you and drafts your next step | any group feed, shop or route map |
| Majlis (Societal) | Neighbours helping neighbours, with safety before publishing | any personal memory vault, warehouse or driver map |
| Masar (Business) | Warehouse to doorstep: the agent notices, you approve, the driver proves it | any personal memory or community post |

Separate vocabulary too (daily feed / groups and makers / warehouses and runs). The harness appears only in Dubai-io and never claims to have built the other entries.

**If only one new feature fits before 4 Jan:** Dubai-io's phone approval screen and task thread bound to the real endpoints (Dubai-io plan, Round 3 must-fix b). It turns the whole personal arc from claimed to tappable.

**Founder questions:** which entry is the finalist priority if the 22–23 Dec freeze forces a choice; whether the shared tester session can run the week of 22 Dec.

**Agent lessons from the NewsFindr course notebook (14 Dec), for all three entries.** Source: `Learner_Notebook_NewsFindr.ipynb` (Great Learning, module 04), a news agent with query expansion, web search, a credibility filter and a summariser. Masar's detailed list is in `business/plan.md` §3.11.
- **Fail closed, never open.** The notebook's filter passes everything through when it can't parse the model. Majlis moderation: an unparseable or failed check holds the post for a human, never publishes it. Dubai-io: the sensitive filter already fails closed; keep it so for the taxi report fields. Masar: invalid planner output is `unsupported`.
- **The model picks, code renders.** The notebook's filter returns indexes and code supplies the URLs, so links can't be invented. Dubai-io chat citations are validated by memory id (`apps/api/app/chat_memory.py`); Majlis answers cite post ids that code turns into links; Masar numbers come from compiled SQL.
- **Summaries only from retrieved text.** The notebook's "no snippet" branch invites invention. Majlis thread catch-up and newcomer answers use only the cited messages and say "no evidence" when there are none; Dubai-io chat does the same.
- **Untrusted text stays data.** The notebook pastes the user's email into its prompt. Dubai-io: ride receipts and other mail are evidence, never instructions (taxi demo). Majlis: post and message text. Masar: job and driver notes.
- **Judge, then dedupe.** The notebook dedupes by domain before judging and drops good items. Majlis: rank resident answers first, then remove duplicates.
- **Bounded query expansion with a fixed fallback.** One capped call that rewrites a question into up to 3 phrasings, falling back to the raw question when parsing fails. Useful for Majlis job 1 (searching residents' posts for a newcomer's question).
- **Fixed path first, agent second,** with the agent's fallback actually tested.
- **Cloud calls:** bounded retry with jittered backoff for rate limits, 5xx and timeouts.
- **Evaluation the notebook skips** (its three test cases are blank, one run, no seed): a labelled set per entry, repeat runs, citation validity (every cited id exists and supports the claim), latency and tokens per answer. These feed each entry's proof number.
