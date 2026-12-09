# Entry 3 Submission Pack — Best Societal AI Agent: **Dubai-io Social**

## Registration form answers: hold your place (9 Dec 2026)

**Not for the one-time sign-up** (that uses Dubai-io's answers, see `../personal/application.md`). Keep these for this entry's own application when submissions open.

The direction is still open ([plan.md](plan.md)). Registration may close in December, so these answers fit both options and can be submitted now.

| Field | Answer |
|---|---|
| Stage | Prototyping |
| AI Agent / App name | /dubai (working name) |
| Industry | Technology & AI |
| Award category | Best Societal AI Agent |
| Why join (66 of 75 words) | "/dubai is a social space for people who live in Dubai, where an AI agent does real work for the community: it connects newcomers with the right people and groups, helps residents share useful local content, and keeps conversations safe and free of scams. Community and messaging are already built; I want the championship's mentors to sharpen its impact and test it with real Dubai communities." |
| Alumni / how you heard | Your own answers |
| WhatsApp channel | Yes: deadline announcements will likely come there |
| Consent | Tick the T&C (this declares sole ownership, T&C 10.4) and the privacy policy |

Section 1 (personal details): your own details, with your **personal** email, not a work one.

---

> **Direction open (D25, 9 Dec 2026).** The founder is choosing between a "/dubai" community agent and a social content-creation agent. This pack describes the earlier Community + Messenger merge and will be rewritten once the direction is decided. Don't paste it into the portal yet.

**Award Category:** Best Societal AI Agent  
**Working Product Name:** `Dubai-io Social` *(Merged Community Public Square + Private Messaging Suite)*  
**Ecosystem Connection:** Shares `temporal_note` memory and verified `cs_*` identity with **Dubai-io** (Entry 1) via explicit opt-in `memory_bridge` controls—forming an integrated personal-and-social AI ecosystem while remaining fully standalone for Societal judging.  

---

## Part 1: Ready-to-Paste Portal Registration Copy

### One-Line Tagline (≤ 120 chars)
> A Dubai-focused social & messaging suite uniting community feeds, context-aware discovery, and AI-assisted group action.

### Short Summary (≤ 150 words)
> Dubai's **4.58 million residents**—nearly **92% expatriates**—often experience social isolation despite hyper-connected apps, aligning directly with **Dubai Social Agenda 33**'s cohesion goals. **Dubai-io Social** bridges public community discovery and private everyday coordination in one unified suite.
>
> It combines a **public square** (Reddit/X/Facebook-style topic feeds, nested discussions, local groups, a 4-stage **Two-Tower Context-Aware Recommender**, and cited **Community-Notes-style fact-checking** grounded strictly in official public sources) with **private circles** (WhatsApp-style 1:1 and group messaging with inline AI decision tracking, voice commands, and one-tap **Share-to-Chat**). Powered by the user-sovereign `temporal_note` memory bridge, users see deterministic `"Why this?"` explanations on every recommendation and keep strict 18+ safety, opt-in consent, and zero cross-user memory leakage.

### Problem Statement
In a city where over 90% of residents come from abroad, two gaps weaken everyday community life:
1. **Disconnected Public Discovery & Private Action:** People discover neighborhood groups, events, or civic guidance in public feeds, then lose momentum when coordinating in separate messaging apps—while misinformation spreads faster than verified answers.
2. **Opaque, Dopamine-Driven Algorithms:** Mainstream social networks optimize outrage over local belonging, hide why content is shown, and offer zero user control over what the platform remembers.

### Proposed Solution
**Dubai-io Social** unites **Community** (public square) and **Messenger** (private circles) around transparent, human-centered AI agents:
- **Public Square (Community):** `For You` / `Following` / `Communities` feeds, up/downvotes, `Hot/Top/New/Rising/Controversial` sorting, nested comment threads, hashtags, and public or invite-only private groups.
- **4-Stage Two-Tower Context-Aware Discovery:** Pairs `pgvector` (`BAAI/bge-m3`) dual-tower embeddings with foreground-only context (`area_coarse`, `device_class`, `time_of_day`, ephemeral `user_state` like `walking` or `driving` safety mode—zero background GPS tracking) and renders deterministic `"Why this?"` chips on every card.
- **Community Answer & Moderation Agents:** Answers public questions strictly from allowlisted official public pages with inline citations (never faking integrations) and assists human moderators with transparent, reversible audit logs.
- **Private Circles (Messenger) + Share-to-Chat:** Seamlessly hands off from a public post or profile into real-time WebSocket 1:1/group chats equipped with **Decision Keeper**, **Action Tracker**, **Project Brief**, and chat-scoped memory (`Off / Session only / Save approved memories`).

### Target Users & Societal Impact
- **Target Users:** Dubai residents, newcomers seeking trusted local circles, interest groups, neighborhood organizers, and community moderators (18+ verified safety boundary).
- **Measurable Societal Impact:** Directly supports **Dubai Social Agenda 33** by turning passive scrolling into verified local connections, reducing misinformation via cited agent answers, and keeping memory & consent transparently in citizens' hands.

---

## Part 2: Summary Report (T&C §2 Deliverable)

### 1. Executive Concept
**Dubai-io Social** is a Meta-style social suite designed specifically for Dubai's multicultural resident community. It resolves a structural split in digital communities: public discovery (`Community`) and private coordination (`Messenger`) operate on one verified identity (`cs_*`) and one user-controlled memory layer (`temporal_note` via `memory_bridge`), while keeping strict privacy boundaries between public feeds, private chats, and cross-user data.

### 2. Core Components & Architecture

| Component | Technical Implementation | Role in Societal Suite |
|---|---|---|
| **Public Square (`apps/community/`, `app/community/`)** | `Next.js 16` + `FastAPI` (`:3060` / `:8060`) + `cm_*` Postgres schema | Full Facebook/X/Reddit social parity: multi-lane feeds, nested comments, votes, reposts/quotes, hashtags, flairs, and moderated public/private groups. |
| **4-Stage Two-Tower Recommender** | `pgvector` HNSW + `BAAI/bge-m3` + context projector (`recommender.py`, `context_profile.py`) | Dual-tower retrieval → safety/driving filters → multi-task + `ContextFit` ranking → diversity re-ranking + deterministic `"Why this?"` explanation. |
| **Private Messaging & AI Workspace (`apps/messenger/`, `app/messenger/`)** | `React/Vite` + `FastAPI` WebSocket (`:5173` / `:8070`) + Origin-bound `cs_ws_tickets` | Real-time 1:1 & group chats, voice control, media/sticker workspace, and **chat-to-action business/group agents** (Decision Keeper, Action Tracker, Brief). |
| **Shared Identity & Memory Bridge** | `apps/api/app/identity/` + `apps/api/app/memory_bridge/` + `temporal_note` (`:8040`) | Single verified `user_id`, per-app/per-chat opt-in consent (`cs_consent_grants`), least-privilege interest DTOs, and cross-app recall with Personal (`Dubai-io`). |
| **Safety, Moderation & Youth Protection** | `is_minor_protected` fail-closed 18+ gate, `sensitive.py` Rule-9 filter, `cm_reports` | Protects community trust: no background geofencing, no health/faith inference, logged reversible moderator actions, and zero cross-user memory leakage. |

### 3. Shared Memory Without Surveillance (Key Differentiator)
- **Public ↔ Private Separation:** Public Community Discovery receives only least-privilege `InterestFeature` topic DTOs when opted in—never raw private DM transcripts.
- **Per-Chat Memory Consent:** Inside private Messenger groups, memory operates in explicit modes (`Off`, `Session only`, or `Save approved memories` requiring group consent).
- **Cross-App Synergy with Personal (`Dubai-io`):** A user's confirmed interests and **Lower-to-0.01** controls in `temporal_note` flow cleanly across their Personal Agent and Social feed—zero duplicate onboarding, 100% user-sovereign.

### 4. Prototype Readiness & Roadmap to May 2027 Grand Final
- **Working Today (Dec 2026):** Full Community social parity + 4-stage Two-Tower recommender + 10-user/7-group real-feed demo seed (`85` API tests, `58` frontend tests, Playwright E2E passing); Messenger real-time WebSocket chat + AI workspace + local sticker cutout + `memory_bridge` tests passing.
- **Jan – May 2027 Accelerator Roadmap:** Unify the Community + Messenger frontend shells into one seamless navigation experience (post-January UI polish), expand live cited civic/community knowledge sources, run multi-user live community pilots, and prepare the May 2027 Grand Final showcase.

---

## Part 3: Pitch Deck Outline (12 Slides)

| Slide | Title | Key Points & Visuals |
|---|---|---|
| **1** | **Dubai-io Social: Belonging, Discovery & Action for Dubai** | Subtitle: *Public Square + Private Circles on Sovereign AI Memory.* |
| **2** | **The Societal Challenge** | 4.58M Dubai residents (~92% expats), social isolation despite endless feeds, misinformation in group chats, and black-box algorithms. |
| **3** | **Aligned with Dubai Social Agenda 33** | Turning digital noise into trusted local groups, verified community answers, and real-world coordination. |
| **4** | **One Suite, Two Complements (Meta-Style Architecture)** | **Public Square** (Reddit/X/FB-style feeds & groups) + **Private Circles** (WhatsApp-style 1:1/group chat & AI workspace) connected by shared identity & memory. |
| **5** | **4-Stage Two-Tower Context-Aware Discovery** | Diagram: `BAAI/bge-m3` Dual Towers → Safety & Driving Filter → Multi-Task + `ContextFit` (coarse area/time/state, zero GPS storage) → `"Why this?"` badge. |
| **6** | **Cited Community Answers & Human-Led Moderation** | Show AI nested reply answering a resident question strictly from allowlisted official public pages with source chips + logged reversible mod actions. |
| **7** | **Seamless Public-to-Private Handoff** | Tapping **Share to Chat** or **Message Author** moves directly from a public Community thread into an encrypted-session Messenger group to plan next steps. |
| **8** | **In-Chat AI Agents for Groups** | **Decision Keeper** + **Action Tracker** + **Project Brief** inside group chat—turning messy group discussions into approved tasks. |
| **9** | **The Connecting Edge: Shared `temporal_note` Memory** | How `Dubai-io` (Personal) and `Dubai-io Social` share consented user memory (`Lower-to-0.01`, Rule-9 filter) with **zero cross-user leakage**. |
| **10** | **Trust, Age Safety & UAE Compliance** | 18+ fail-closed protection, zero background geofencing, per-conversation memory consent, and `Demo data` transparency. |
| **11** | **Prototype Status & Validation** | Real 10-user / 7-group seeded feed, passing WebSocket + Recommender + Memory Bridge test suites across web, mobile (Expo), and desktop (Electron). |
| **12** | **Roadmap to May 2027 Grand Final** | Dec–Jan: Prototype Submission → Feb–Mar: Unified Shell & Visual Polish → Apr: Closed Resident Pilot → May: Live Grand Final Demo. |

---

## Part 4: Launch Feature Video Script (2:45 — Claude / OpenAI Style)

- **0:00 – 0:22 | Hook:**
  - *Visual:* Clean title card: *"4.58 million residents. 92% expats. Why is finding your community in Dubai still broken?"*
  - *Voiceover:* "Social feeds trap you in outrage; messaging apps trap decisions in endless scroll. **Dubai-io Social** brings public discovery and private coordination together—guided by AI you can inspect and control."
- **0:22 – 1:05 | Act 1 — Public Square + Transparent Two-Tower Discovery:**
  - *Visual:* Zoomed capture of Community `FeedScreen` (`For you` / `Communities` / `Hot-Top-New` pills) → hover/click a `"Why this?"` chip on a recommended Dubai group post → open nested comment thread with an AI **Community Answer** citing an official public source chip.
  - *Voiceover:* "In the public square, our 4-stage Two-Tower recommender adapts to your confirmed interests and foreground context—never background tracking—and explains *why* every post appears. Community AI replies cite only verified public sources."
- **1:05 – 1:50 | Act 2 — Share-to-Chat → Private Circles + In-Chat Agents:**
  - *Visual:* Tap **Share to Chat** on the community post → switch seamlessly to the Messenger workspace (`1:1` / group chat) → invoke the **Action Tracker / Decision Keeper** card inside the thread → approve a group action item.
  - *Voiceover:* "Need to coordinate with real people? Hand off directly into Private Circles. Inside chat, built-in agents track group decisions and action items—with explicit per-chat memory consent."
- **1:50 – 2:25 | Act 3 — The Shared Sovereign Memory Edge:**
  - *Visual:* Clean split diagram showing `Dubai-io` (Personal) ↔ `memory_bridge` / `temporal_note` (`Lower-to-0.01`, Rule-9 filter) ↔ `Dubai-io Social` (Public + Private), showing a user lowering a topic in one place and seeing feed transparency update without leaking private chats.
  - *Voiceover:* "And because Dubai-io Social shares the `temporal_note` engine with your Dubai-io personal agent, your consented preferences travel with you—while private chats stay strictly isolated and protected."
- **2:25 – 2:45 | Close:**
  - *Visual:* Architecture summary card (`Public Square · Private Circles · Two-Tower + Cited AI · Sovereign Memory`).
  - *Voiceover:* "**Dubai-io Social** — connected communities without the black box. Built in Dubai for the Create AI Agents Championship."
