# Masar: review for the January video (10 Dec 2026)

**What I checked.** dubai-io `1738724` (local checkout = `g:\Haitham\VsCode\contest`). HAV `main` = `d4d2cf7` ("final handoff"), local checkout at `g:\Haitham\VsCode\HHAV - His higness agentic vehicles`. `git ls-remote` shows GitHub has the same `main`, plus only `feat/routing-wizard` (`c19a8b2`) and `docs/handoff-20261208`. So **nothing changed since the 9 Dec reviews**. Docker was not running on this PC, so I did not check anything at runtime.

> [!IMPORTANT]
> **`Plan/plans/FLEET_LIVE_OPS_PHASE_03.md` is not in the repo.** It is not on GitHub (any branch), not in the git history (`git log --all -- "*LIVE_OPS*"` returns nothing), and not on disk on this PC. Three places point to it anyway: [application.md:3](file:///g:/Haitham/VsCode/contest/docs/plan/business/application.md#L3), [:42](file:///g:/Haitham/VsCode/contest/docs/plan/business/application.md#L42) and [CLAUDE.md:84](file:///g:/Haitham/VsCode/contest/CLAUDE.md#L84). Phase 03 is therefore **not green. It has not even been written down in the repo.**

---

## 1. Built vs proposed

| Area | Claim (application.md) | Repo truth at `d4d2cf7` | Status |
|---|---|---|---|
| Agentic SQL (specialist router, typed tools, SQL templates, read-only role, masked `v_*` views) | 6 specialists, 44 tools, **111** templates | 6 specialists ship (D-86). **110** `.sql` templates (`git ls-files backend/app/sql/*.sql`) | **Built.** Fix the count |
| Hybrid Q/A cache | pgvector + FTS RRF | `ask_cache.py`. The key binds role + scope hash + data_version + locale (`ask_cache.py:145-218`) | **Built** |
| Policy RAG | "role-filtered SOP retrieval", "FTS + vector schema" | [retriever.py](file:///g:/Haitham/VsCode/HHAV%20-%20His%20higness%20agentic%20vehicles/backend/app/rag/retriever.py): **FTS only** (`'simple'` config, no Arabic stemming). Chunk embeddings are null ("pgvector comes later"). The corpus is **20 docs (10 EN/AR pairs)**, and every doc allows all four roles | **Built, but thin.** The role filter exists in code, but the data never exercises it |
| HITL proposals (fingerprint, row locks, receipts, audit, owner email) | "durable LangGraph proposal engine" | The proposal service and transfer chains are built (D-89/D-90). LangGraph `interrupt()` exists (`graph_checkpoints.py:37`), but `AGENT_ENGINE=legacy` is the default and the demo setting | **Built.** LangGraph is **opt-in**, not the engine |
| Bilingual voice | Whisper STT + EN/AR TTS | Built. The Arabic TTS (Habibi) reference voice is `Plan/audio/ref-8s.wav`, which is tracked and is the **royal sample** | **Built but blocked** for any recording |
| Phase 02 routing: 2A data | merged | `0053_fleet_routing.py`, `availability.py`, `capacity.py`, `seed.py` | **Merged** (`db7ddf3`) |
| Phase 02 routing: 2B engine | merged | OSRM `/table` client, `pyvroom==1.15.2`, independent checker, baseline, fixed-order mode, Salik estimate | **Merged.** Not re-run here (see note) |
| Phase 02 routing: 2C API | merged | `POST /api/v1/routes/plans` is mounted (`api/v1/__init__.py:55`) | **Merged** |
| Phase 02 routing: 2D wizard + Google | "wizard in progress" | `/routes` UI only on `feat/routing-wizard` (4 commits, unmerged). The Google live-traffic/compare backend is **only on the founder's machine** (`feat/routing-wiring`, `fix/routing-wiring-completion` `f04f097` WIP). Neither is pushed | **Not merged** |
| Phase 02 routing: 2E agent tool | planning by voice/chat | `propose_route_plan` is not in `backend/app` | **Not built** |
| Phase 03 live ops (tracking, ETAs, alerts, same-day re-plan) | [application.md:83](file:///g:/Haitham/VsCode/contest/docs/plan/business/application.md#L83) says it in the present tense ("Masar follows each run…") | No plan file, no code | **Proposed only** |
| Stale doc | – | [FLEET_ROUTING_PHASE_02.md:3](file:///g:/Haitham/VsCode/HHAV%20-%20His%20higness%20agentic%20vehicles/Plan/plans/FLEET_ROUTING_PHASE_02.md#L3) still says "nothing built". [STATUS.md:9](file:///g:/Haitham/VsCode/HHAV%20-%20His%20higness%20agentic%20vehicles/STATUS.md#L9) and README:51 still say head is `0052` | Fix |

> [!WARNING]
> **Demo-machine risk.** D-76 makes this Windows PC the main machine. Here, `backend/.venv` has no `vroom` module, so every `tests/routing/*` file fails at import (`ModuleNotFoundError: No module named 'vroom'`). I did not run `uv sync`. Before routing appears anywhere, confirm that `pyvroom 1.15.2` installs on Windows (if it has no `win_amd64` wheel, run the backend in Docker or WSL).

---

## 2. OSS map: what to reuse and what to build

| Layer | Reuse (licence) | Already built in HAV | Still to build | Avoid |
|---|---|---|---|---|
| Road matrix / routes | **OSRM** self-hosted (BSD-2). OSM data under **ODbL**: show attribution on every map shot | `/table` client, cache, redaction | OSRM `/match` (map-matching) for phase 03 | Google output stored past its terms (§6.5 risk is accepted for the demo only) |
| VRP solver | **VROOM via pyvroom** (BSD-2) | Mapping, independent checker, NN baseline, objective, plan mode | Re-solve from the current position for phase 03 (vehicle `start` = live point, in-progress steps fixed) | **OR-Tools** (Apache-2.0) only when pooled shuttles with per-passenger ride time arrive (May+). No Timefold or custom heuristics |
| DB | **Postgres 16 + PostGIS + pgvector + btree_gist** exclusion constraints | 50 migrations, masked views, append-only audit, reservations | Phase 03: `vehicle_positions` (time-partitioned), alert events | TimescaleDB/Kafka: overkill at demo scale |
| GPS ingest (phase 03) | **Traccar** server + Traccar Client phone app (Apache-2.0), or a synthetic-trip replayer for January/Feb | – | Ingest adapter, ETA from OSRM route, late/stopped/breakdown rules, a `replan` proposal kind | Building a tracking app from scratch |
| Agent framework | **Keep the custom TurnRunner** as the default. **LangGraph** (MIT) `PostgresSaver` stays opt-in until it passes the same rehearsal twice. Pydantic for tool schemas | Both engines, engine switch, Turn Log | Nothing for January | Adding CrewAI/AutoGen/another framework |
| LLM runtime | Qwen3.5 local models (check each model's licence). LM Studio is **free but not OSS**: name llama.cpp server / Ollama (MIT) as the portable path | LM Studio + cloud fallback | – | – |
| Policy RAG | Postgres FTS now. Embeddings via nomic-embed (Apache-2.0) or bge-m3 (MIT), **in a separate instance from dubai-io's** | Loader, role filter, citations | Add 1–2 **manager-only** synthetic docs so the role filter is visible. Embeddings: May | Sharing dubai-io's `temporal_note`/bge-m3 service |
| STT | **Whisper large-v2** (MIT), local Docker | Done | – | – |
| TTS EN | **Kokoro-82M** (Apache-2.0) / Chatterbox (MIT) | Done | – | – |
| TTS AR | **Habibi-TTS**: its licence is not recorded in DECISIONS. Verify it; F5-TTS-family checkpoints are often CC-BY-NC, which is fine for a contest demo but a blocker for commercial use. Fallback: **Chatterbox Multilingual (MIT)** | Server, tashkeel-light, digit normalisation | **A consented, non-royal reference voice** | XTTS-v2 (non-commercial CPML), Mishkal (GPL, already rejected) |

---

## 3. How the January video lines up

**Rule:** the video shows only what is on `main` and passes rehearsal twice. Phase 03 is not green, so the video has **no live tracking, no "simulated live day" and no route wizard**. Routing gets one roadmap line.

**The one simple workflow** (founder lesson): *"A vehicle has to come off the road today. Get its driver back on the road, by the rules, with a manager's approval."* This is the "recover from a breakdown" story, and it runs on what already works:

- **Agentic SQL**: finds the problem and who it affects.
- **Policy RAG**: the corpus already has *"Vehicle assignment eligibility and comparable stock"* and *"Reassignment proposal, confirmation and audit"* in EN and AR.
- **HITL**: the reassignment proposal, then confirm, then audit, then email. It reuses the existing investor-demo seed (`reset_demo.py`).

Wording fixes so the narration matches the repo:
- Say "a durable proposal engine that re-checks live data before it commits", **not** "LangGraph", unless `AGENT_ENGINE=langgraph` passes the rehearsal twice.
- Say "pre-approved query templates". Don't put "44/111" on screen unless the numbers are re-counted (110 templates).
- Change [application.md:83](file:///g:/Haitham/VsCode/contest/docs/plan/business/application.md#L83) and [:117](file:///g:/Haitham/VsCode/contest/docs/plan/business/application.md#L117) to roadmap tense, and drop "simulated live day for the January demo".

---

## 4. Risks

### 4a. Overclaiming (application.md vs repo)

| # | Claim | Where | Fix |
|---|---|---|---|
| 1 | Live ops in the present tense | :83, :19 ("Next come…" is fine), :117 | Roadmap tense. Remove the January "simulated live day" |
| 2 | Phase 03 plan "proposed 9 Dec" with a link | :3, :42, CLAUDE.md:84 | Commit the file to HAV, or remove the references |
| 3 | 111 SQL templates / 52 migrations | :67, :104, :116, :128, :134, :147, :155 | 110 templates. 50 revision files, head `0053` |
| 4 | "LangGraph human-in-the-loop" as the engine | :69, :81, :103, :129, :150, :155 | "opt-in LangGraph orchestration; proposal service enforces approval" |
| 5 | "Role-filtered SOP RAG" | :80, :106, :153 | True in code, but every doc is open to all roles. Add restricted docs or soften the claim |
| 6 | "Hybrid pgvector + FTS" for policy | :80 | Policy RAG is FTS only. Hybrid applies to the Q/A cache |
| 7 | "Arabic voice for field teams" | :17, :82, :132 | Blocked until the royal reference voice is replaced |
| 8 | "Synthetic only / zero real personal data" | :17, :86, :111 | False while `Plan/audio/*` (4 files), the Gmail address and the Maktoum/"Royal Protocol" fixtures are tracked. `git ls-files "Plan/audio/*"` still returns all 4 files today |
| 9 | Perf/tokens ("~80%", "17.2k→1.4–3.3k", "sub-second", "1-second reset", "316,953 trips", "100% clip coverage") | :67, :79, :105, :116, :134 | Measure once on the demo DB and keep the command output, or remove the figure |
| 10 | "Production-grade prototype", "feature-complete" | :97, :116 | "Functional MVP" (matches the form answer) |
| 11 | Route planning "manager picks warehouse…" in the *solution* answer | :16 | Only the backend is built. Say "an optimisation backend proposes…; the planning screen is in progress" |
| 12 | "for a UAE government fleet" | HAV README:3, ARCHITECTURE:3 | Still unchanged at `d4d2cf7` |

### 4b. Bilingual / voice scope
- Arabic **text** in and out works, and the AR policy docs exist. Arabic **TTS** is blocked by the reference voice. **January minimum:** one Arabic turn (voice in via Whisper, Arabic text answer citing the AR doc). Add Arabic TTS only after a consented voice is swapped in and listened to.
- FTS uses the `'simple'` config: Arabic retrieval only matches literal tokens. Test the exact Arabic question you will speak (spelling variants, ة/ه, أ/ا).
- Seed data still has English or empty `name_ar` fields (STATUS:66). Keep Arabic shots on screens that don't show those fields.
- Voice confirm only works for `reassignment`, and only after read-back. Don't show voice confirming anything else.

### 4c. Separation from dubai-io `memory_bridge`
- [ARCHITECTURE.md:130](file:///g:/Haitham/VsCode/contest/ARCHITECTURE.md#L130) says *"All three entries reach `temporal_note` exclusively through `memory_bridge`"*. That was written when the three entries were Dubai-io, Community and Messenger. Since D27, "three entries" reads as **Dubai-io, Masar and Majlis**, which contradicts "zero personal memory". Reword it: "Dubai-io and Majlis (`apps/community`, `apps/messenger`). Masar never calls `memory_bridge`, `identity` or `temporal_note`."
- **D28 import to `apps/masar/`** (queued): both APIs default to **:8000**, and both repos use a root `.env`. Masar needs its own `.env.masar`, its own DB and compose project name, and no imports from `apps/api`. Add a guard: `git grep -n -E "memory_bridge|temporal_note|cs_users|app\.identity|:8040" -- apps/masar` must return nothing, and Masar's network must not reach `:8040`.
- HAV's own `thread_memory.py` stores turn transcripts. That is **working context for one conversation thread, not a profile**. Describe it that way and state how long it is kept. The routing plan (§8) requires stop locations to be redacted before they reach turn context.

---

## 5a. Demo script (2:30): "Back on the road, by the rules"

Persona: **fleet manager**. Data: investor-demo seed after `python scripts/reset_demo.py`. A "Synthetic data" badge stays visible throughout.

| Time | Beat | On screen | Voiceover (gist) |
|---|---|---|---|
| 0:00–0:12 | Hook | One line: *"A vehicle fails inspection at 7am. Its driver has a shift at 8."* | "Today that's three phone calls and two spreadsheets." |
| 0:12–0:45 | **Ask (Agentic SQL)** | Typed: *"Which vehicles are off the road or failing compliance this week, and who drives them?"* Step pills (router → specialist → template), then a table plus KPI. Hover to show template name and as-of | "Masar only runs pre-approved, parameterised queries on masked views. Every number traces back to its query." |
| 0:45–1:05 | **Policy RAG** | *"What's the rule for giving him a replacement?"* The answer cites *Vehicle assignment eligibility and comparable stock* (ref + section) | "Policy answers come from the fleet's own procedures, with the source shown." |
| 1:05–1:15 | **Arabic** | The same policy question spoken in Arabic (Whisper), with an Arabic answer citing the AR doc | "In English or Arabic." |
| 1:15–1:50 | **Propose → confirm** | *"Give Rashed a comparable vehicle from stock."* Disambiguation picker, then a **proposal card** (before/after, read-back), then **Confirm** tap, then the audit row and the email arriving at an `@example.com` inbox | "The agent drafts. A human decides. Nothing changes until the tap, and every change is logged." |
| 1:50–2:10 | **Safety proof** (pick one, whichever passes rehearsal) | **A)** Stale data: change the vehicle in a second tab, then Confirm gives "data changed, re-propose". **B)** Switch to the *viewer* persona: plates are masked and there is no Confirm button | "It re-checks live data before committing / it shows each role only what that role may see." |
| 2:10–2:24 | Roadmap (one card) | "Built: route-plan optimiser backend. Next: planning screen, live tracking with same-day re-planning." | Roadmap tense only |
| 2:24–2:30 | Close | Masar · مسار | "Audited fleet decisions, in plain language." |

Cut from January: the route wizard, maps that depend on OSRM health (use pre-recorded clips only if OSRM is healthy *and* OSM attribution is visible), dashcam strips (until clip licences are confirmed), the engine switch, and the tool/template counts.

## 5b. Test checklist (all must pass before recording)

**Eligibility and hygiene (blockers)**
- [ ] `git ls-files "Plan/audio/*"` returns nothing, and history is purged. The compose comments "(gitignored)" are wrong today, so fix them too
- [ ] Habibi/Chatterbox point at a **consented** reference voice. The consent note is on file
- [ ] `git grep -n -i -E "government fleet|maktoum|royal|sheikh|dubai police|bin rashed|gmail\.com"` returns zero hits (or only reviewed false positives)
- [ ] HAV README/ARCHITECTURE say "for fleet operators"
- [ ] Nothing gives the client rights (T&C 10.4). The app stays undeployed

**Runtime**
- [ ] Demo DB: restore `hav-2026-12-06-signoff-0052.dump`, then `alembic upgrade head` (= `0053`), then `reset_demo.py`. **Do not seed routing data**
- [ ] `GET /api/v1/health` reports PostGIS and pgvector. `hav-db`, Whisper and TTS are healthy (OSRM too, only if a map is shown)
- [ ] `AGENT_ENGINE=legacy`, and the ask cache is warm *and* tested cold

**Functional (run each script twice; results must be identical)**
- [ ] The 3 scripted EN turns plus the AR turn give the same numbers on two sequential runs (cache bypassed once, cache hit once)
- [ ] Policy answer cites the correct doc ref in EN and AR. The exact spoken Arabic phrasing retrieves the AR doc
- [ ] After adding a manager-only doc, a viewer cannot retrieve it
- [ ] Proposal → Confirm writes exactly **one** audit row. Replaying the same idempotency key does not write a second. The same key with a changed body returns 409
- [ ] Stale precondition: a mutation between proposal and confirm makes the commit fail with a clean UI message (beat A)
- [ ] Viewer/analyst persona: plate, licence and VIN are masked. Propose/Confirm is not offered (beat B). A cached manager answer is not served to the viewer
- [ ] Email goes to the `@example.com` address only. The `notification_email_sent` audit row shows outcome `success`
- [ ] Voice confirm is rejected for any proposal kind other than `reassignment`

**Gates**
- [ ] `python scripts/dev.py test` (ruff + full pytest with Postgres + frontend lint/typecheck) passes. The 3 known failures and 1 flaky test are fixed or listed
- [ ] `npm run test:unit` passes, and `scripts/question_bank_check.py` passes
- [ ] Every figure in the narration or deck has a saved command output (trip count SQL, token measurement, reset timing)
- [ ] 390 px EN/AR screenshots of the screens shown have no overflow or RTL breaks

## 5c. Defer to the May Grand Final

| Item | Gate to promote it |
|---|---|
| **Route planning as workflow #2** (2D wizard + 2E `propose_route_plan`) | Wizard merged, the 2E 20-question EN/AR set has 0 wrong numbers, and pyvroom runs on the demo machine |
| Google live traffic / optimisation comparison | Branch pushed and reviewed, a non-persistence test exists, and Service Specific Terms are checked |
| **Phase 03 live ops**: replayed synthetic day, then Traccar phone GPS, ETAs, alerts, re-plan proposal | Plan committed, then the simulator green, then the real phone |
| LangGraph as the default engine | Same rehearsal green twice under `langgraph` |
| pgvector embeddings for policy RAG, Arabic recall eval | Before/after recall on an AR question set |
| Arabic TTS polish, 3D follow mode, dashcam strips | Voice consent, Map ID check, clip licences |
| QuerySpec stage 2, multi-tenant onboarding, telematics/fuel-card adapters, OR-Tools pooled shuttles | Post-January roadmap |

---

## 6. What the founder must provide

1. **`Plan/plans/FLEET_LIVE_OPS_PHASE_03.md`**: paste it or commit it to HAV. Otherwise the application has to stop citing it.
2. HEAD SHAs and `git status` for `feat/routing-wiring`, `fix/routing-wiring-completion` (`f04f097`?) and `feat/queryspec-stage2` (`92d8f49`?). None of them are on GitHub.
3. Whether live migration `0053` was applied, plus the output of `uv run alembic current` on the demo DB.
4. A run log of `python scripts/agent_questions.py --investor-demo` on the demo machine, plus `python scripts/dev.py test` output.
5. The Habibi-TTS licence and the name and consent of the replacement Arabic voice.
6. Confirmation of the per-vehicle subscription assumption ([application.md:21](file:///g:/Haitham/VsCode/contest/docs/plan/business/application.md#L21)).
