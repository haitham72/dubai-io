# Founder decisions for Entries 2 and 3

**Recorded 23 Nov 2026** (founder's answers to Claude Code, verbatim where quoted). This file **overrides** `docs/submissions/CLAUDE.md` and every brief wherever they disagree. The founder's starting inputs were removed on 24 Nov (D15). Add new decisions on top; never delete old ones (mark them superseded).

## D1 — Business entry: IP and name

> "mirsal belongs to the office, i create seperate design/app, the features i added in mirsal-redesign are all mine, they are even not implemented due to complexity"
>
> "the word mirsal should never be mentioned again"

- **Ownership:**
  - The **office owns the old product and its brand.**
  - The redesign repo (`github.com/haitham72/Mirsal-redesign`) is the founder's own separate design and app. **Every feature the founder added there is the founder's**, and none of them was ever implemented in the office app.
- **M0 = reuse the founder-authored code and features, fully rebranded.**
  - The P1 IP lane still lists every file or asset that may come from the office product: logos, icons, brand graphics, copy, and any code copied from the office app.
  - Those are excluded or rebuilt.
  - The founder confirms that list before anything is imported.
  - The import is a **snapshot** (`git subtree add --prefix=apps/messenger <repo> master --squash`), followed straight away by a rebrand commit. The old repo history stays in the source repo.
- **The old name is retired.** The entry's working name is **Messenger** until the founder picks a new one.
  - Paths: `apps/messenger/`, `apps/api/app/messenger/`, `docs/submissions/messenger/`. Lane prefix `mg/`, table prefix `mg_`, tests `test_messenger_*`.
  - The old name must not appear in the UI, code identifiers, package names, routes, `@`-skills, the deck, the video or any new doc.
  - The only exceptions are the source-repo URL and local paths that already exist. *(The founder's filed inputs in `founder-inputs/` were a third exception until they were removed on 24 Nov, D15.)*
  - Planning docs may cite the redesign repo's own file paths so builders can find code; they never use the old name as the product's name.
  - Gate: `git grep -n -i -e "m[i]rsal" -- apps/messenger apps/api/app/messenger` prints nothing.

## D2 — Persocial

> Community replaces Persocial.

Dubai-io Community is the new home of the Persocial idea; Persocial stops as a separate project. Nothing has to be imported from it.

## D3 — The three apps and the messaging boundary

> "image facebook for community, but the messages is whatsapp 'mirsal-redesign', while dubai-io is the memory agentic companion like 'chatgpt'"

| App | Is like | Owns |
|---|---|---|
| Dubai-io / Quest (Entry 1) | ChatGPT | The memory-based agentic companion |
| Dubai-io Community (Entry 2) | Facebook | Feed, profiles, posts, groups, discovery, community agents |
| Messenger (Entry 3) | WhatsApp | **All person-to-person messaging** (1:1, groups, media, stickers) and the chat-to-action business agents |

- Community builds **no messenger of its own**. Its Inbox is notifications (replies, mentions, group activity) only. A "message this person" action hands off to the Messenger once shared identity exists.
- The parked `chat_*` tables in `apps/api/app/communities.py` are not extended into a chat product.

## D4 — The Messenger's current design

> AI workspace (19 Nov) is current.

The redesign's latest design is current: commit `6b45ba4`, "AI workspace replaces Updates tray". The founder spec's line about keeping the compact Updates tray is outdated.

## D5 — Memory engine: temporal_note

> The other PC's main "is using completly rewritten temporal_note mcp instead of hindsight or honcho".

- Memory for all three entries is the rewritten **temporal_note** engine: `apps/memory/`, package `temporal_memory` (HTTP API `api/app.py`, MCP server `mcp/server.py`, contract `models.py`, Forget `privacy/forget.py`).
- **Hindsight and Honcho are not used.** The founder inputs' mentions of Hindsight, `MemoryBackend` and `ScopeGuard` mean temporal_note. Hindsight's `AC-1` / `MEM-01` gates do not apply to these entries.
- `apps/api/app/memory_bridge/` is a client of temporal_note and never a second engine. Until temporal_note is on `main`, the bridge's tests use a clearly named fake with the same interface.
- The other PC's `main` builds Dubai-io's **iOS and desktop apps** and is far ahead of `origin/main`. These branches therefore only add new files in new folders (`docs/submissions/CLAUDE.md` §1–§2). *(Corrected by D15: that work is on the pushed branches `memory`, `ios` and `desktop`, not on an unpushed `main`.)*

## D6 — The sticker Builder service is excluded

- The sticker Builder service (`D:\Vscode\mirsal-builder-io`) began as an office-assigned task, and its ownership is **contested**.
- The Messenger uses **nothing** from it: no code, prompts, system design, emoji-bank data or MCP adapter.
- This supersedes the old O1. The sticker rules themselves are in D7.

## D7 — Stickers: founder-made packs, and image-plus-background-removal only

> "stickers will only be manually created 'by mirsal-builder' to populate the emojis, but will be allowed to create 'stickers' by adding images and removing background not ai higgsfield"

- **Built-in emoji and sticker packs** are made **manually by the founder** with the Builder and supplied as finished asset files (for example under `apps/messenger/public/packs/`). Agents never run, call, copy or integrate the Builder.
- **User-made stickers:** the user adds an image, the app removes its background, and the result is saved as a sticker. Background removal runs locally where possible, with a licence-checked model; failures are honest.
- **No AI image or sticker generation** in the Messenger: no Higgsfield-style text-to-image or sticker generation.

## D8 — Messenger M0 confirmed; import and rebrand may start (23 Nov)

- **Keep (the founder's own):**
  - concept sheets (`Slides/*.jpg`, output grid);
  - screen frames (`screens/`: 4 screens, Layer 0–10, GPT design/01), but **not** the dynamic-island reference scrapes, which stay excluded;
  - video clips (`media/videos/`);
  - motion-graphics audio and photos.
- **But** any image or frame that visibly shows the old name or logo is excluded from the shipped app, because a text grep cannot find it.
- **Drop:** the Diwan connector and the Nadi connector (code, UI hooks, tests, demo data); the cleaner's `remove-ai-watermarks` dependency and any feature that removes AI watermarks or provenance marks; `lib/higgsCli.ts` and any Higgsfield API or CLI use ("there is no higgsfield at all").
- **User stickers:** any subject, not people only. Use a general background-removal model (U²-Net class, licence recorded, local where possible), with MediaPipe Selfie Segmentation only as a fallback.
- **Early start:** MG-B1 (snapshot import) and MG-B2 (rebrand) are approved now. Every other Messenger slice waits for the full gate.

## D9 — Community product rulings (23 Nov)

- **Visual authority:**
  - **Layout and content:** the Higgsfield v3 Community frames in `design/references/v3-higgsfield/`: desktop `l01`, `l05`, `l08`, `l09`, and phone `m02`, `m04`, `m08`, `m09`. Strip any "r/dubai"-style naming and drop the Stories rail. `m04`'s private chat is a hand-off to the Messenger (D3).
  - **Visual style:** `design/20-11-2026/`, the look the founder has moved the iOS app to, so Community reads as part of the Dubai-io family.
  - Higgsfield is never used inside any product.
- **Ages: all ages, with an age gate.**
  - The age band is self-declared at sign-up and never inferred.
  - Under-18 accounts get protections by default: no cross-app personalisation, no memory writes, private-by-default profiles, not discoverable or searchable by adults outside shared groups, and moderation priority on reports involving them.
  - Before CM-B3 the planner sources the UAE's official child digital-safety and child-data requirements (for example parental consent, and any minimum age) and proposes the under-13 policy. If a requirement cannot be met by 18 Dec, it stops and asks.
  - Testers in the multi-user test are consenting adults.
- **Private groups:** invisible to non-members. Members invite and a moderator approves. There is one owner, with named moderators (pin, remove), and every moderator action is logged and reversible by the owner.
- **Demo Scene C:** one official public-information topic, answered only from that authority's own public pages (allowlisted publishers), with no claim of any integration. A non-civic fallback topic is rehearsed too.

## D10 — Operations (23 Nov)

- **Demo and tests by 18 Dec:** through a secure tunnel from the founder's PC (no spend). It is used for the videos and for a test with at least 5 consenting adults per entry.
- **Accounts:** a separate Supabase **staging** project for both entries (sign-up disabled, test users only). Its Auth and RLS SQL is applied by a script from each app's own folder (`apps/community/supabase/`, `apps/messenger/supabase/`). `supabase/migrations/` stays frozen.
- **Memory team hand-off:** the temporal_note change requests (CR-TM-1…4: records, forget, resolve, context/search routes, plus the two fixes) go to the other team as **one hand-off file**, `docs/submissions/shared/handoff-temporal-note.md`. Our builds use a clearly named `FakeTemporalMemoryClient` until theirs lands.
- **Recommended founder action:** ask the organisers in writing (createaiagents@dubaichamber.com) whether a founder's own earlier prototype may be reused in an entry.

## D11 — Approval gate (23 Nov)

- **Approved:** the shared contract and B0 slices (`shared-slices.md`), the Community roadmap, and the Messenger's remaining slices MG-B3…MG-B9. Builds may start. UI slices still need the founder's visual review of a staged preview.
- **Ages (supersedes D9's all-ages ruling, after Community's N1):** **adults only (18+)** for the demo and the launch. Under-15s may not hold social-media accounts even with parental consent, and self-declared age is not enough verification. That is Community's finding on u.ae (Cabinet Resolution 106 of 2026), to be confirmed with legal advice.
  - D9's under-18 protections stay in the plan, and B0 keeps a fail-closed `is_minor_protected` flag.
  - Teens are admitted only after UAE legal advice **and** an approved age-verification method; that is a new founder decision.
- **Name:** build under the working name **Messenger**. The founder picks the final name and mark before the deck and video (MG-B7/MG-B8).

## D12 — Clarifications (23 Nov, later)

- **"Prototype" means the founder's own pre-existing code, not an application.** No application has ever been submitted. The open point is only the contest rule that an entry "must not be copied or taken from an existing repository": the Messenger imports the founder's own redesign repo, whose first commit is 4 Oct 2026, before the 7 Oct launch. Codex researches the official wording (research R1). Writing to the organisers is optional and the founder's call.
- **temporal_note (amends D5):** the other team is **rebuilding temporal_note to replace Hindsight, Honcho, mem0 and GraphRAG**, so the interface on `origin/memory` may change. `memory_bridge/` stays a thin client behind one interface, and all contract tests run against `FakeTemporalMemoryClient`. Re-check the interface when the rebuild is pushed.
- **Supabase (amends D10):** **local Supabase in Docker first** (the Supabase CLI with the repo's existing `supabase/` config, which is not edited), **then a hosted project** later. Each entry's Auth and RLS SQL is applied by script from its own folder, into its own schema. `supabase/migrations/` stays frozen.
- **Hand-off (amends D10):** the founder has no access to the other PC for now, so the hand-off happens from here. `docs/submissions/shared/handoff-temporal-note.md` is on GitHub (`origin/contest-shared`), and the founder shares that path. No `pc2-main` snapshot is possible yet: gate 5 is skipped until one exists, and the zero-conflict rule (add files only) is the protection.
- **Name:** parked. Build as "Messenger"; no name work until the founder raises it.

## D13 — Demo infrastructure: own server + Cloudflare Tunnel, no hosting (24 Nov)

> "lets go with cloudflare tunnel, but for now, everything runs through my own server, no hosting for this moment"

- **Everything runs on the founder's own server or PC**: APIs (Community :8060, Messenger :8070), web apps, local Supabase in Docker, and the memory bridge. There is **no hosting** for now: no Vercel, no cloud containers, no hosted Supabase. This supersedes D12's "hosted project later" until the founder says otherwise.
- **Public access is through a named Cloudflare Tunnel** (`cloudflared`) on a domain whose DNS is on Cloudflare, gated by Cloudflare Access with an email allowlist of the testers (Codex research R3). No port is opened on the router.
- The packaging slices (Community CM-B12, Messenger MG-B8) write the tunnel runbook and scripts in their own folders. The shared part goes under `docs/submissions/shared/tunnel/`. No secrets or tunnel credentials go into the repo.
- WebSockets (the Messenger's :8070) must work through the tunnel. The Origin-bound WS tickets must accept the tunnel hostname as an allowed Origin, set through env and never hard-coded.

## D14 — Community visual direction: a native social app, not a website (24 Nov)

> Founder on the first Community build: "they look awfull, almost like claude basic website, instead of threads/x.com/reddit/facebook/instagram/ios style"

- **Bar:** Community must look and feel like a top social app: the interaction patterns of Threads, X, Reddit, Facebook groups and Instagram, with iOS conventions. It must use original branding and assets, with no marks or logos of those products.
- **Visual authority for both layout and look:** the v3 Community frames in `design/references/v3-higgsfield/`, desktop `l01`, `l05`, `l08`, `l09` and phone `m02`, `m04`, `m08`, `m09`. This **supersedes D9's "style from design/20-11-2026"** for Community: the serif headings, cream background and gold accents it produced read as an editorial website.
- **Banned in Community UI:**
  - serif display type; cream or beige page backgrounds; gold accent chrome;
  - website-style page titles with subtitles ("Feed / People and communities you follow");
  - boxed text buttons for actions ("Like · 12");
  - letter-only avatars where an image is expected; grey placeholder boxes standing in for images;
  - ISO dates in the feed;
  - text-only tab bars;
  - full-width warning banners as layout.
- **Required:**
  - a system sans font (SF Pro on Apple, Inter elsewhere);
  - an icon-led action row (vote or like, comment, share, overflow);
  - relative times;
  - community headers with image, member count and Join/Joined;
  - New / Top / Hot sort pills;
  - post cards with a bold title, a body preview and media;
  - AI answers as nested replies with source chips and an `Estimate` pill where relevant;
  - a floating iOS-style tab bar with icons on the phone;
  - three columns on desktop (left nav with a Post button; feed with For you / Following; right rail with "Ask Dubai-io privately" and "Communities for you");
  - `Demo data` as a small pill, never a banner.
- **Demo imagery:** licensed photos (for example under the Unsplash licence) stored locally with a `CREDITS.md`, labelled Demo data. No hotlinks, no AI-generated images, no real identifiable private people.
- **Process:** design-first. Rebuild the Feed screen (phone and desktop) first, capture it side by side with `m02` and `l08`, and **stop for the founder's approval** before restyling the other screens.

## D15 — Three separate products in one repo; starting inputs removed (24 Nov)

> "they are 3 completly different projects, should not be mono repo for now, they share memory layer per user, they are like meta 'facebook/whatsapp/muse'"
>
> Layout: "same repo, separate fodlers, while developing work in different branches". Shared layer: "inside dubai-io repo".
>
> On the starting inputs: "these were scratchpad to start the project, feel free to superseed and remov them"

- **Three different products**, like Meta's family of apps: Dubai-io (ChatGPT-like, Entry 1), Community (Facebook-like, Entry 2) and Messenger (WhatsApp-like, Entry 3). They are not one codebase.
- **They share only the per-user layer:** one verified `user_id` (`apps/api/app/identity/`) and one memory engine, temporal_note (`apps/memory/` on `memory`), reached only through `apps/api/app/memory_bridge/`. **That layer lives in this repo** (dubai-io).
- **Same repo, own folders, own branches.** Dubai-io lives on `main` plus `memory` / `ios` / `desktop`. Community lives on `societal` (`apps/community/`, `apps/api/app/community/`, `docs/submissions/community/`). Messenger lives on `business` (`apps/messenger/`, `apps/api/app/messenger/`, `docs/submissions/messenger/`). The shared layer is on `contest-shared`.
- ~~**Never merged into one tree.** `societal` and `business` are never merged into `main` or into each other, and there are no separate GitHub repos for now.~~ **Superseded by D16.** This supersedes the canon patches' "apply after the contest portfolio is merged" assumption: entry paths are described on `main` as living on their branches.
- **Known coupling beyond the shared layer:** the entry backends also import Dubai-io's `app.actions` (the approval and registered-action engine, rules 6–7) and `app.lab.sensitive` (the Rule-9 filter). That is acceptable in one repo and keeps the guardrails identical. If the products are ever split into separate repos, these two move into the shared layer together with identity and memory.
- **Corrects D5 and D12:** this PC's Dubai-io work is on the pushed branches `memory`, `ios` and `desktop`, and its `main` has no unpushed work, so no `pc2-main` will come. Gate 5 checks against those three branches; they merged cleanly with `contest-shared`, `societal` and `business` on 24 Nov.
- **The starting inputs are superseded and removed:** `02_DUBAI_IO_COMMUNITY_PLAN.md`, the Messenger plan and `IDE_INGEST_TWO_SUBMISSIONS_PROMPT.md`, formerly `shared/founder-inputs/`. They were scratchpad. The specs are now each entry's approved `DELIVERY_ROADMAP.md` and `IMPLEMENTATION_GAP_MATRIX.md`, read through this file. Old citations resolve in history: `git show e7870c6:docs/submissions/shared/founder-inputs/<file>`.
- **Status, 24 Nov:** per the founder, the builds are done and waiting for tests. On 24 Nov, after merging `origin/main` → `contest-shared` → both entries, the API suites passed (517 / 582 / 545; the only failure, `test_ops`, comes from a missing `redis` package on that PC). Community's 9 vitest tests and its build passed. Messenger's typecheck, store and photo-window checks and its build passed.

## D16 — Monorepo: finished branches merge into `main` (24 Nov, later)

> "basically, the contest is mono repo, but any feature dev is done in branch" · on where finished branches go: "Everything merges to main"

- `contest` is **one monorepo**. `main` ends up holding all three products, each in its own folders. Dubai-io: `apps/web`, `apps/site`, `apps/mobile`, `apps/desktop`, `apps/memory`, `apps/api`. Community: `apps/community`, `apps/api/app/community`. Messenger: `apps/messenger`, `apps/api/app/messenger`.
- **Every feature is built on a branch.** The product branches (`memory`, `ios`, `desktop`, `contest-shared`, `societal`, `business`) **merge into `main` once their gates pass** (§4 of `docs/submissions/CLAUDE.md` plus each app's own tests). Lane branches (`cs/`, `cm/`, `mg/`, `mem-wp*`) merge into their product branch first.
- **The integrator (Claude) merges into `main`;** agents never commit to, push or merge into `main` themselves. On `CLAUDE.md` / `PLAN.md` / `docs/` overlaps, keep both sides. `apps/web` stays frozen. `main` is never force-pushed.
- Still true from D15: the products are **separate apps** sharing only the per-user layer (identity + temporal_note). No imports between apps.

## D17 — Topic vocabulary: fixed general topics, expanded subtopics, LLM-proposed words (25 Nov)

> "fix general topics first and expand sub topics as well, but let llm propose to backend that new words may be added, as world is canvas that never ends, but every thing is traced to a source and branch at some point"

- Replaces the hard-coded `_SYNONYM_GROUPS` (MORNING.md (removed 26 Nov; see git history) §E #4). General topics are the ontology roots and first branches (`docs/references/residence-ontology-tree.md`): fixed, edited only by the founder. Subtopics are curated and expanded. The extraction LLM may propose new words only as children of an existing word, with a cited source record. The backend validates each proposal (branch, source, Rule 9) and keeps accepted words per user (provenance `inferred`). Forgetting the last source removes them. Work package: `apps/memory/upgrade/prompts/E10_topic_tree.md` (removed 26 Nov; see git history) (Gemini).

## D18 — No forget, only lower weights (25 Nov)

> "i am so opposed to the whole 'forget' thing, i only allow 'lower weights' not forget"

- Applies now to all new work: no new delete paths. Learned vocabulary terms and inferred subjects decay to the weight floor instead of being deleted (E10 §4 rewritten; MORNING.md (removed 26 Nov; see git history) §E #6 and the #18 deletion sweep dropped).
- Open: whether to remove the existing user-tapped Forget / source-revoke erasure (E8). Pending founder, given the user-erasure points (UAE PDPL right to erasure; YouTube API policy on deleting data after a user revokes access) and canon Rule 9 / ARCHITECTURE §7, which still list Forget. Canon docs are NOT changed by this entry. *(Settled 25 Nov 2026 by D19 below.)*

## D19 — Never forget (lower weights to formula minimum); "Delete my data" purges external queries & Redis immediately with de-identified training backup (25 Nov)

> "- never forget, lower weights to a minimum weight you come up with the formula
> - delete my data successfully removes the data from external queries and from reddis immediately, but backup is kept for training as mentioned in faqs"

- **Item & source controls (replaces Forget everywhere):** Every item/source Forget control becomes **Lower** (with **Restore**). Nothing is deleted or tombstoned on normal memory operations. Unified weight formula:
  $$w_{\text{eff}}(t, k, c) = \max\Big(w_{\min},\; w_{\text{base}} \cdot c \cdot 2^{-\frac{\max(0,\, t - 30)}{30}} \cdot 0.5^{k}\Big)$$
  where $w_{\min} = 0.01$ (hard floor), natural age-decay floor is $0.05$, surface visibility threshold for Chat / Today / recommender retrieval is $\tau_{\text{surface}} = 0.10$, $t$ is age in days (confirmed `user_supplied` / `provider_confirmed` items have zero time decay), $c$ is confidence, and $k$ is user "Not true" / dismissal half-life steps. An explicit **Lower** sets weight directly to $w_{\min} = 0.01$: the item immediately drops below $\tau_{\text{surface}} = 0.10$ (leaving Chat context, Today cards, and recommendations) while remaining visible in Memory Vault as `"Lowered"` and restorable. Work package: `apps/memory/upgrade/prompts/E13a_lower_weights_delete_my_data.md` (Codex).
- **Explicit recall & reinforcement (D19b amendment, 25 Nov):** *"memories should be 100% callable if user triggers them, this call adds back to their score/weights."* Lowered (`0.01`) and aged (`0.05`) memories stay excluded from passive/unsolicited surfaces (`< 0.10`), **but remain 100% callable** whenever the user explicitly searches, asks for, opens, or triggers them (`include_lowered=True` / explicit recall trigger). Every explicit user trigger adds back to the item's weight ($w_{\text{new}} = \min(1.0, \max(0.35, w_{\text{eff}} + 0.25))$, clearing `lowered_at` and resetting the age clock).
- **Account-level "Delete my data":** Synchronously purges all owner keys from Redis and in-process caches, revokes active app sessions and memory device tokens, bumps generation/version fences, and excludes the owner from every external query, API read, MCP tool, and UI surface immediately. Simultaneously retains an isolated, externally unreachable, de-identified training backup row set per the user-facing FAQs (explicitly excluding Google Workspace / YouTube-restricted data under Google API Limited Use policy). Settles D18's open question.

## D20 — Canon patches finalized and archived (25 Nov)

> "idk what you are talking about, but if they are succesffuly done and stale then finalize them"

- Missing valid pieces from `docs/submissions/shared/canon-patches/` (`PLAN.patch.md` (removed 26 Nov; see git history) `### NEVER` additions and `ARCHITECTURE.patch.md` (removed 26 Nov; see git history) §4 `cs_*`/`cm_*`/`mg_*` rows, §7 Cross-App Memory via `temporal_note`, §9.3 Verified Cross-App Identity, and §10 D3/D6/D7 exclusions) are merged into canon; already-superseded `CLAUDE.patch.md` (removed 26 Nov; see git history) and `docs-status.patch.md` (removed 26 Nov; see git history) and all four `.patch.md` files are moved via `git mv` into `docs/archive/canon-patches-2026-11-25/`.

## D21 — Similar-query clustering and logical agent for shared vocabulary proposals (25 Nov)

> "there should be a function that quries most similar quiries and propose them by logical agent"

- Extends D17: adds a similarity query function (`find_similar_queries_and_terms` over `BAAI/bge-m3` cosine similarity + folded lexical matching) and a logical-agent proposer (`propose_shared_vocab_promotions` through `core/extract.py`) that groups anonymised recurring unknown queries/terms across multiple distinct owners (`>= 3` owners, Rule-9 filtered, zero raw PII) and stages canonical EN/AR/Arabizi shared-vocabulary proposals (`shared_vocab_proposals` table) for human/integrator approval rather than auto-editing curated `vocab/tree.json`. Work package: `apps/memory/upgrade/prompts/E13b_similar_queries_vocab_agent.md`.

## D22 — Dubai Community Facebook/Reddit replica + Real Two-Tower Recommender + Context-Aware Usage Profile (25 Nov)

> "we are building facebook/reddit replica for dubai community, plan for it and check recommender systems/two tower recommendation/ logic for populating profile usage understanding coupled with location/mobile/time of day/userState like walking standing sitting driving etc"

- Expands Entry 2 (`apps/community/`, `apps/api/app/community/`) into full Facebook + Reddit social parity while preserving D3 (zero P2P messaging inside Community), D11 (18+ gate), and D14 (light mode, no shadows, native social UI).
- Replaces `scripts/run_two_tower_recommender.py` (which is a 10-query Tavily search prototype) with a real 4-stage **Two-Tower Recommender** (`pgvector` HNSW + `BAAI/bge-m3` + E10 topic tree + calibrated multi-task ranker + diversity + deterministic `Why this?`) and a **Context-Aware Profile Usage Understanding** projector combining opt-in foreground `area_coarse`, `device_class`, `time_of_day`, and `user_state` (`stationary|sitting|standing|walking|running|driving|unknown`) — strictly foreground-only (zero background geofencing per Rule 8), zero health inference (Rule 9), driving safety filter, and ephemeral Redis TTL. Plan: `docs/submissions/community/FACEBOOK_REDDIT_RECOMMENDER_PLAN.md`; work packages: `E14a_community_social_parity.md` (removed 26 Nov; see git history) and `E14b_community_two_tower_context.md` (removed 26 Nov; see git history).

## D23 — Portfolio Rearrangement & Submission-First Lock (7 Dec 2026)

> Founder (7 Dec 2026): UAE announced MIRA (government concierge, live March 2027), so government-assistant framing is retired. Lock the 3-entry submission packs first while building out polished demos at a slower pace.

- **Best Personal AI Agent — `Dubai-io` (working name):** "Dots" personal life + multi-harness coding/work agent for UAE residents, builders, and newcomers. Complements UAE's MIRA (which handles official government transactions) by owning private life, daily work, and multi-harness coding orchestration (learning patterns across Claude Code, Codex, and Antigravity — original architecture, zero code copying) on user-sovereign `temporal_note` memory. Demo polish continues at a slower pace after January submission.
- **Best Business AI Agent — `Luna Fleet` (working name):** Standalone Enterprise Agentic Fleet Operations platform (rebranded from the standalone vehicle-operations POC; supersedes Messenger as the Business track entry). Built on Agentic SQL + Policy RAG + human-in-the-loop operations (44 typed tools, 6 domain specialists, 111 SQL templates, PostGIS/OSRM, bilingual EN/AR voice, dashcam video analytics, LangGraph `PostgresSaver` `interrupt/resume` proposals, precondition fingerprints, strict RBAC + PII-masked `v_*` views, synthetic `seed 42` dataset). **Zero personal memory** (completely standalone enterprise system — personal/social memory has no place here). Zero retired/office/royal names; framed cleanly for T&C §10 sole ownership.
- **Best Societal AI Agent — `Dubai-io Social` (working name):** Meta-style social suite merging Community (`apps/community/`, FB/X/Reddit feeds, groups, 4-stage context-aware Two-Tower recommender, cited fact-checking) and Messenger (`apps/messenger/`, WhatsApp-style 1:1/group chat, voice, AI workspace, share-to-chat) for Dubai social cohesion (aligned with Dubai Social Agenda 33). Shares `temporal_note` memory + `cs_*` verified identity with Personal (`Dubai-io`) via `memory_bridge` with explicit opt-in, Rule-9 sensitive filter, Lower-to-`0.01`, and 18+ safety guardrails.
- **Submission-first lock:** Produce complete, ready-to-submit portal registration copy, T&C §2 summary reports, 12-slide pitch deck outlines, and Claude/OpenAI-style 2.5–3 min launch feature video scripts under `docs/plan/` first.

## D24 — January portfolio locked: the harness is not entered (9 Dec 2026) [partly superseded by D25]

> Founder (9 Dec 2026): "dubai-io is ai-assistance + harness and fleet is buisness, OR buisness is the harness that creates fleet demo in minutes while dubai-io is memory grok bot style only, this is the golden question." The founder asked Claude for guidance; Claude recommended option C below and the founder approved it.

- **Personal — `Dubai-io`:** memory + a Grok-style chat + the daily "Dots" feed for Dubai residents. No harness, Workspace, shell registry or coding agent. Supersedes D23's "multi-harness coding/work agent" and the 9 Dec harness-as-face decision (`PLAN.md` §2).
- **Business — `Luna Fleet`** (D23, unchanged). The founder confirms it is fully their own IP (T&C §10).
- **Societal — `Dubai-io Social`** (D23, unchanged): Community + Messenger merged, so D3's "no P2P messaging inside Community" no longer applies. D1 (naming gate) and D7 (no AI stickers) carry over.
- **The harness + IDE** (hub-and-spoke orchestration, composable shells and backends, Workspace) is **not a January entry**: LATER, as the founder's build tool and a possible later product.
- Why: the Business rubric ("transform how an organization works, measurable value") fits the fleet system. January needs working prototypes and the harness has no code. Personal stays one story for residents.

## D25 — Personal keeps the harness; Business adds live fleet operations; Societal stays open (9 Dec 2026, later)

> Founder (9 Dec 2026): "i own every thing i developed everything" · "dubai-io ai assistant + harness + dynamic island for windows/mac" · "for buisness the fleet system that has google matrix of wich vehicles in wich warehouses and prepare routes like amazon/uber" · "social will stay couple of sessions untill decided".

- **Ownership:** the founder states they own everything they developed. D6 still records the sticker Builder's ownership as contested until the founder decides to use it.
- **Personal — `Dubai-io`:** memory + chat + daily Dots, plus a **desktop status bar** on Windows and macOS (a small always-on pill: next deadline, today's Dots, task status; submissions say "desktop status bar", not Apple's "Dynamic Island"), plus **the harness** as a secondary capability: "builds small personal tools from your memory". The January video shows the harness only if one tool works end to end by about 20 Dec. Working doc: `docs/plan/personal/architecture.md` and 7 concepts (review in its §15). Supersedes D24's "harness not entered".
- **Business — the fleet** (repo `github.com/haitham72/HAV`; contest working name `Luna Fleet`, name open): phase 02 planning (warehouse → vehicles → routes → assignment; OSRM matrix + VROOM; Google Routes live check, HAV D-91) and proposed phase 03 live operations (tracking, ETAs, alerts, same-day re-planning) in `HAV/Plan/plans/FLEET_LIVE_OPS_PHASE_03.md`. Submission copy says "last-mile dispatch and route optimisation", not other companies' names.
- **Societal — open.** Story: "/dubai" (posts + chat). Test for any option: "where is the agent?". Options: (a) a /dubai community agent (answers newcomers from posts, routes help requests, keeps it safe, summarises threads); (b) a social content-creation agent (posts, emojis/stickers, competitor checks, short films via the Higgsfield CLI, organised as nested skills). Option (b) touches D6/D7 and the `PLAN.md` NEVER items on the sticker Builder and AI sticker generation, so choosing it needs an explicit founder decision to lift them. Decide within the next few sessions.

## D26 — Docs consolidated to one folder per entry; Dubai-io skills serve business work; register once (9 Dec 2026)

> Founder (9 Dec 2026): "i need 3 subfolder 1 for each contest, 1-3 plan files … there is absolutly no reason for 200 md files if nothing was build" · "dubai-io connection to emails/slack/etc will have skills also for buisnesses as we are adding harness to it" · on the fleet: the client rejected the app "because it had too much complex and advanced features".

- **Docs:** `docs/plan/{personal,business,societal}/` with 1–3 files each; `docs/` keeps about 20 files. Everything older is in git tag `archive/docs-2026-12-09`. No new docs without the founder's OK.
- **Dubai-io skills:** the connectors (mail, calendar, work chat such as Slack) get skills for the user's own business or freelance work through the harness. The contest pitch stays personal; every skill asks before sending (rules 6–7).
- **Fleet:** the client did not adopt it and it is not deployed. It stays undeployed until the contest ends (T&C 10.4). The pitch leads with one simple workflow.
- **Registration:** the "Register Your Interest" form is a one-time participant sign-up (FAQ: "no need to register twice"); it uses Dubai-io's answers and ticks all three categories. Each entry is submitted separately when submissions open.

## D27 — Societal locked: Majlis (community agent + local makers); fleet named Masar (9 Dec 2026)

> Founder (9 Dec 2026): chose the community agent ("Option A"), then "add the media part skill … helping small buisnesses create their media campaign, also part of it is helping push shopify' style apps for the communities, family creates hand made stuff, etc". Answers (AskUserQuestion, 9 Dec): own photos now, AI images later; shop page + order by chat; names **Majlis** (Societal) and **Masar** (fleet).

- **Societal — `Majlis`** (مجلس, gathering place): a community agent for people who live in Dubai. Jobs: (1) answer newcomers from residents' posts, with citations, or route the question to the right group; (2) route help requests to the right group or volunteers, open the chat, and follow up until resolved; (3) keep it safe: catch political, religious and hateful posts and scams before publishing, with the reason shown (T&C 2.5); (4) summarise long threads; (5) **local makers**: help families and home businesses (handmade goods and similar) launch a **campaign** (posts written by the agent, laid out with the maker's **own photos** and templates) and a **shop page** with fixed prices where **orders arrive as chat requests the maker confirms**. (6) **friends and families matching** (founder, 9 Dec: "matching friends and families based on ethnicity and interests"): match by shared interests, neighbourhood, life stage and languages the user chooses to list; family details only when the user states them (rule 9). **Community of origin only by the user's own opt-in** (founder, 9 Dec: "what is wrong with matching new indian family to community of indians living close by without revealing location or address?"): a family states the community it would like to connect with (stored `user_supplied`, shown as "You told me", editable and removable). The agent **never infers** community, ethnicity or nationality from names, photos, language or messages; matching is **mutual opt-in** (only families and groups who also chose to be discoverable for that community); location is **coarse only** (area, never an address); it is used only for this introduction, never for feed ranking or ads, and nobody is excluded from anything because of it.
- **No AI images in January.** D7 and the NEVER line stay intact; AI campaign images (Higgsfield) are revisited for May.
- **No payments in January.** Nothing ever shows "Paid" (rule 1); payments need a real adapter with evidence (rules 4 and 6). Fixed prices only: no bidding, quotes or negotiation (NEVER). This lifts the "merchant onboarding held until after submission" hold for the maker shop flow only.
- **Makers:** the agent asks each maker to confirm they hold a valid home-business licence before their shop goes live; it never invents licence names or requirements.
- **Naming:** `Majlis` replaces the working names "Dubai-io Social" and "/dubai". It must never look official (rule 5): independent visual identity, no government marks. The fleet's contest name is **`Masar`** (مسار, route), replacing "Luna Fleet". Run a trademark and domain check on both before the final submission.
- Supersedes D25's "Societal — open" and the Hayy/Qafila suggestions.

## D28 — Monorepo; branches are short-lived (9 Dec 2026)

> Founder (9 Dec 2026): "use branches or use monorepo?, branches are for coding and features, spwan as many branches as you like but remove them" · "hav should be merged into masar branch and rebranded".

- `main` is the only long-lived branch; each project is a folder (`apps/mobile` + `apps/desktop` for Dubai-io, `apps/community` + `apps/messenger` for Majlis, `apps/masar` for Masar). The per-project `dev/*` branches are removed.
- Branches are for coding, features and reviews, and are deleted after merging.
- Masar enters the monorepo at `apps/masar/` as one clean snapshot, only after HAV is rebranded and scrubbed on its own short-lived `masar` branch (no real person's voice; no royal, ruling-family or government-office names).

### D29 — Masar returns to warehouse → vehicles → routes; agentic composable SQL is its headline (14 Dec 2026)
> Founder (14 Dec 2026): "re-focus on warehous-vehicles again, with specific criteria of agentic-composable-sql" · "i need this skill here for this 'masar' aswell".
- Masar's January entry is the fleet: warehouse (depot) → vehicles → routes → assignment, with live tracking as in D25. Its technical headline is **agentic composable SQL**: a local model fills one strict QuerySpec form and a deterministic compiler writes the SQL; the model never writes SQL; unsupported questions get an honest "can't answer yet" (HAV `Plan/plans/fleet_agent_architecture.md` §17).
- Supersedes the 11 Dec proposal "a Dubai company operations agent; fleet is the first pack" (draft D29-1..D29-10 in `docs/plan/business/plan.md` §9), which was never recorded; it stays a possible May direction, not January scope. It also supersedes the "generalized, sanitized project" wording in the 14 Dec portal handoff.
- The `composable-sql` skill (`.claude/skills/composable-sql/`) grows the QuerySpec generally (new metric/filter/grouping, never one-off handlers), with sanitized packets, a hard leak check before any external send, founder approval before code, and base-table oracles. Its denylist and failure log live outside the repo (`G:\Haitham\lab-data\composable-sql\masar\`).
- State on 14 Dec (HAV Windows clone): QuerySpec stage 1 (fines count/amount) is merged; stage 2 (executor + parity oracle, commits `92d8f49`/`a25b180`) and routing wiring (`13e135b`) are not in this clone; stage 3 (question → spec planner, off/shadow/serve flag) is not built; QuerySpec has no warehouse/vehicle/route metrics yet.

### D30 — Dubai-io's proactive assistant is an original feature built in parallel (14 Dec 2026)
> Founder (14 Dec 2026): "for dubai-io, huge part of it was to create ai-assistant like dots/duet/muse before their release, now they are released then this is original feature to be used in the app".
- The proactive, memory-grounded assistant stays a core Dubai-io feature, presented as Dubai-io's own original implementation.
- Dated evidence in this repo: proactive pipeline (consented scheduler/outbox reminders) and user-given memory on 9 Oct 2026 (`82dd0e1`); visible inferred hypotheses on 13 Oct; the 22 Oct reframe (`476bf77`) studied OpenAI Dots, Grok Bot and Claude Duet. Public launches: Meta Muse 8 Sep, OpenAI Dots 29 Sep (secondary sources), Claude Duet 21 Oct 2026.
- Pitch wording: "built independently, in parallel with the big labs' launches; Dubai-io is the local, trust-first version". Do not claim "first" or "before them" unless earlier dated evidence outside this repo is added.
- The daily feed's name **"Dots"** is now an OpenAI product name: it must be replaced in all submission material (deck, videos, `application.md`) before recording. New name: open (founder to choose).

### D31 — Masar driver app with live tracking, in January (14 Dec 2026)
> Founder (14 Dec 2026): "for masar, add that in dashboard or in client mobile app 'drivers' they see their upcoming deliveries and their 'start journey' and delivered and tracking, same like amazon warehouse". Feature-ledger answer: **Implement full now**.
- Drivers get their own role and a phone page in the HAV web dashboard (served over LAN HTTPS, which browser geolocation requires): today's deliveries, Start journey, Delivered with proof, live tracking and ETAs. Managers see progress on the live map.
- Pulls HAV phase 03 live operations (real phone GPS, ETAs) into January; the 9 Dec plan had a simulated live day for January and real GPS for May. Runs in parallel with D29 and competes with it for the same 21 days.
- Rules: "Delivered" only from the driver's own tap with proof (rule 1); location only between Start journey and End journey and only while the page is open, never in the background (rule 8); ETAs are labelled estimates (rule 2); simulated positions are labelled Demo data. Submission copy describes the pattern ("last-mile delivery driver app"), never another company's name or look (D25).

## Founder to-dos (not agent work)

- Share `docs/submissions/shared/handoff-temporal-note.md` (on GitHub) with the memory team.
- Local Supabase in Docker is running (verified by Antigravity, 23 Nov). There is no hosted project for now (D13).
- Have a domain on Cloudflare and `cloudflared` installed on the server before packaging (D13).
- Optional: email the organisers about reusing one's own pre-contest code, after Codex's research R1.
