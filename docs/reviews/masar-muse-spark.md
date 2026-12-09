# Masar review — muse-spark — 9 Dec 2026
Commit reviewed: dubai-io cf64f40 (branch review/masar-muse-spark; origin/dev/masar does not exist, so based on origin/main which equals all dev/* at this commit) + HAV d4d2cf7 (code source; apps/masar/ does not exist in dubai-io)
Note: paths below marked HAV/ are in github.com/haitham72/HAV @ d4d2cf7. I never opened .env files, audio/video, or generator scenario data.

## 1. Verdict
Ready with fixes.
The Ask-to-proposal-to-confirm core runs end to end on synthetic data with 44 typed tools, 6 specialists and fingerprinted approvals, all verified in code. The January video must use only what is merged on main, not the route wizard or live ops. Three eligibility blockers must be fixed before recording: the royal-named TTS voice asset, the "government fleet" framing, and the missing dev/masar import/scrub.

## 2. Top issues (max 8, ranked)
| # | Severity (blocker / major / minor) | Issue | Evidence (file:line or command + output) | Fix |
|---|---|---|---|---|
| 1 | blocker | Royal voice asset tracked in git and mounted as the TTS reference voice: mp3 + transcript named after the Dubai ruler, and ref-8s.* cut from it. T&C 2.5 and voice-cloning risk. | HAV: `git ls-files 'Plan/audio/*'` → `mohamed bin rashed voice sample.mp3`, `sheikh mohamed bin rashed transcript.txt`, `ref-8s.wav`, `ref-8s.txt`; transcript lines 3-7 (first-person speech as the ruler); `infra/voice/habibi/compose.yml:8` + `infra/voice/chatterbox/compose.yml:8` mount `Plan/audio:/voices:ro`; `Plan/audio/ref-8s.txt` = transcript lines 1-3; D-76 in `Plan/plans/DECISIONS.md:84` | Replace with a consented non-royal reference voice, delete all four files, scrub from history before any submission or demo. |
| 2 | blocker | `origin/dev/masar` does not exist and `apps/masar/` was never imported, so Masar cannot be reviewed or submitted from dubai-io as specified; code is still branded HAV. | `git worktree add ../review-masar-muse-spark -b review/masar-muse-spark origin/dev/masar` → `fatal: invalid reference: origin/dev/masar`; `ls apps/masar` → No such file; HAV `README.md:1` `# HAV — Vehicle Observation (POC)` | Do the HAV import + Masar rebrand + scrub onto dev/masar now, or submit from HAV after renaming. |
| 3 | major | "For a (UAE/Dubai) government fleet" wording in 3 places contradicts application.md's own reword instruction and suggests the agent was built for a specific organisation (T&C 10.4). | HAV `README.md:3`, HAV `ARCHITECTURE.md:3`, HAV `scripts/bench/thinking_budget.py:44`; instruction at `docs/plan/business/application.md:5` | Reword all to "for fleet operators"; keep public-sector fleets as target users only. |
| 4 | major | Application describes live ops in present tense ("follows each run, predicts arrivals, raises alerts, drafts a re-plan") but phase 03 is an untracked proposal with nothing built. | `docs/plan/business/application.md:83` vs HAV `Plan/plans/FLEET_LIVE_OPS_PHASE_03.md:2` (`proposed 2026-12-09; nothing built`; `git status` → `??` untracked) | Move live-ops sentences to roadmap tense in application.md. |
| 5 | major | Real personal data + royal surname in tracked files weaken "zero real personal data": founder Gmail seeded as demo contact email; "Nasser Al Maktoum" test fixture. | HAV `scripts/seed_investor_demo.py:248,259` + `backend/tests/test_notifications_email.py:159-160` (`system722@gmail.com`); HAV `backend/tests/agent/test_record_context.py:26` (`Nasser Al Maktoum`) | Use @example.com in tracked files; rename fixture to a clearly fictional name. |
| 6 | major | Route planning is not demoable on main: wizard UI + wiring live on 3 unmerged branches; OSRM container crash-loops; no depot/jobs UI on main. | HAV `git log --oneline -1 feat/routing-wizard` → `c19a8b2` (unmerged); no `/routes` page on main (`git ls-files` has no routes wizard); `docker ps` → `hav-osrm-osrm-1 Restarting (1)` | Merge 2D + fix OSRM, or cut the video to Ask → proposal → confirm (recommended). |
| 7 | minor | Count and engine drift in application copy: 111→110 templates; "52 migrations" vs 50 files with head 0053; LangGraph presented as the engine but demo runs legacy. | HAV `git ls-files 'backend/app/sql/*.sql' \| wc -l` → 110; `ls backend/alembic/versions/*.py \| wc -l` → 50, head `0053_fleet_routing`; `backend/app/agent/engine.py:31` defaults legacy; `STATUS.md:11` (`AGENT_ENGINE=legacy` kept for demo) | Update numbers; qualify LangGraph as runtime-switchable, default legacy. |
| 8 | minor | Backend suite (1963 tests) unverified live: DB required and not running; 3 known failures + 9 ruff errors already on record. | `pg_isready -h localhost -p 5433` → no response; `pytest --collect-only` → 1963 tests, 124 files, exit 0; `ruff check app tests` → `Found 9 errors`; HAV `STATUS.md:71` lists 3 known failures | Lead runs `python scripts/dev.py test` on the demo machine; fix OSRM first. |

## 3. Claims check
| Claim (quote) | Verified / Partly / Not found / False | Evidence |
|---|---|---|
| "routes each question to a small specialist" + 6 named specialists | Verified | HAV `backend/app/agent/specialists.py:31-144` (all 6 keys) |
| "44 typed domain tools", "only pre-approved, parameterised queries", never raw SQL | Verified | HAV `backend/app/agent/tools_specs.py` = 44 `ToolSpec(` entries; `tools.py` docstring (no free-form SQL, D-12) |
| "111 parameterized SQL templates" | Partly | HAV `git ls-files 'backend/app/sql/*.sql'` = 110 files |
| "answers with numbers, charts, maps and dashcam clips" | Verified | HAV `agent/answer_blocks.py`, `features/map/FleetMap.tsx`, `features/ask/answer-blocks/blocks/AccidentVideoStrip.tsx` |
| "each traceable to its data" | Verified | HAV `tools.py` (template envelope evidence); Turn Log `routes_admin.py` (`/api/v1/admin/agent-turns`) |
| "manager picks warehouse, vehicles, jobs; solver proposes vehicle-to-route" | Partly | HAV 2A–2C merged (`db7ddf3`, `routes_route_plans.py`, migration `0053_fleet_routing`); wizard unmerged (issue 6) |
| "never changes a record on its own ... proposal ... tap ... audit log" | Verified | HAV `proposals/service.py`; `audit_events` append-only (ARCHITECTURE.md:475); D-13 |
| "privacy-masked views ... hidden by role" | Verified | HAV `v_*` views; `hav_analytics` NOLOGIN + 5s timeout + read-only (`0009_views_roles.py:315-327`); `policy.py:17` roles; 0 `licence_number` in 0009; `card_last4`/`policy_last4` |
| "fingerprinted against the live data and re-checked before it commits" | Verified | HAV `fn_precondition_fingerprint` (`proposals/service.py`, `0003_workflow.py`, `0009_views_roles.py`) |
| "bilingual ... Arabic voice for field teams" | Partly | HAV EN/AR i18n + Habibi AR TTS (`voice/tts.py`); but default AR ref voice is the royal sample (issue 1) |
| "runs on local models with a cloud fallback" | Verified | HAV LM Studio default, Cloud opt-in (ARCHITECTURE.md:20,81) |
| "built and demonstrated entirely on synthetic data", "seed 42" | Partly | HAV seed 42 (`generator/full/config.yaml:2`); but real Gmail + royal audio tracked (issues 1, 5) |
| "316,953 (generated) trips" | UNVERIFIED | HAV README:8, STATUS:10, ARCHITECTURE:107 agree; no DB to recount |
| "LangGraph human-in-the-loop ... PostgresSaver (interrupt/resume)" | Partly | HAV `agent/graph.py:8,81` StateGraph + `graph_checkpoints.py:11-46` PostgresSaver/interrupt; opt-in, demo runs legacy |
| "voice read-back challenges", voice only for "reversible reassignments" | Verified | HAV `readback_challenges` table; `VOICE_CONFIRMABLE_KINDS={"reassignment"}` (`authz/policy.py:97`) |
| "append-only audit logs, automated owner notifications" | Verified | HAV audit trigger; `notify_assignment_confirmed` wired (`proposals/service.py:44`); live delivery UNVERIFIED |
| "Whisper STT + EN/AR TTS" | Verified | HAV `voice/adapter.py:50-72` Whisper; `voice/tts.py` Kokoro/Habibi/Google; live run UNVERIFIED |
| "PostGIS/OSRM trip replay, 3-clip dashcam strips, 16:9" | Verified | HAV `trips.path` + replay; `accident_videos` tool; strip component + `aspect-ratio: 16 / 9` (`answer-blocks.css:725`) |
| "versioned HTML executive reports" | Verified | HAV `app/reports/` versions (ARCHITECTURE.md:211) |
| "Policy RAG + hybrid pgvector+FTS cache + date/entity fast paths" | Partly | HAV `ask_cache.py`, `time_window.py` verified; RAG retriever disabled without embeddings (ARCHITECTURE.md:213) |
| Token/perf figures ("17.2k→1.4-3.3k", "~80%", "sub-second", "1-second reset", "100% clip coverage", "<1s verification") | UNVERIFIED | STATUS-sourced; no live run; `reset_demo.py` exists but shows no timing |
| "solver (open-source VROOM over OSRM distance matrix)" | Verified | HAV `pyvroom==1.15.2` (`pyproject.toml:23`); `routing/solver.py`, `routing/matrix.py`; `infra/osrm/compose.yml` |
| "follows each run, predicts arrivals, raises alerts, drafts re-plan" | False | HAV phase 03 "nothing built", file untracked (issue 4) |
| "52 database migrations" | False | HAV 50 revision files, head `0053_fleet_routing` (issue 7) |
| "AssignWizard multi-hop transfers" | Verified | HAV `features/assign/AssignWizard.tsx`; `proposals/transfer.py` |
| "6-turn executive rehearsal script" | Partly | HAV `--investor-demo` present (`scripts/agent_questions.py:453`); live run UNVERIFIED |
| "zero personal consumer memory ... scoped to role" | Verified | HAV no memory store; `scope.py` fails closed |
| Video flow "Take DXB V 92000 from Rashed and give to Ahmed" + disambiguation + fingerprint + confirm + email | Partly | HAV transfer chain + picker (STATUS D-85) + fingerprint + email wiring; end-to-end live UNVERIFIED |
| Roadmap (May live final, SaaS tiers, GCC, telematics) | N/A (future) | Clearly roadmap; per-vehicle price is "Claude's assumption" (application.md:21, founder to confirm) |

## 4. Tests run
- `cd ../HAV/backend && .venv/bin/python -m pytest --collect-only -q` → 1963 tests in 124 files collected, exit 0, no collection errors.
- `HAV_TEST_DB_SUFFIX=review01 .venv/bin/python -m pytest tests/voice/test_tts_cache.py -q -p no:cacheprovider` → 4 passed (offline, no DB).
- `HAV_TEST_DB_SUFFIX=review01 .venv/bin/python -m pytest tests/test_event_contract.py -q -p no:cacheprovider` → ERROR (psycopg OperationalError: no Postgres at :5433). Proves DB-backed tests cannot run here.
- `cd ../HAV/frontend && npm run test:unit` → 179 passed, 0 failed, 0 skipped.
- `cd ../HAV && backend/.venv/bin/python scripts/question_bank_check.py` → exit 0, 164-question EN/AR router table, no failures.
- `cd ../HAV/backend && .venv/bin/ruff check app tests` → `Found 9 errors` (STATUS.md records 7 older files; close).
- Environment: `pg_isready -h localhost -p 5433` → no response; API :8000 no response; LM Studio :1234 no response; `docker ps` shows no hav-db and `hav-osrm-osrm-1 Restarting (1)`.
- Not run: full backend suite (needs Postgres; review rules forbid starting services or changing DBs; HAV AGENTS.md reserves DB tests for the lead). Known failures on record: `tests/agent/test_report_request.py::test_make_me_a_report_saves_a_row_and_repeats_as_new_version` + 2 in `tests/reports/test_reports.py` (STATUS.md:71), plus 1 order-dependent flaky (STATUS.md:58).

## 5. Contest fit (score 1–5 each, one line why)
| Criterion | Score | Why |
|---|---|---|
| Category definition | 4 | Fleet ops is a clean Business entry; "government fleet" framing narrows it unnecessarily. |
| Real problem (Identify) | 5 | Spreadsheet-and-phone-call fleet work is real; a real client saw it and its rejection is honest signal. |
| Agent behaviour: plans, uses tools, acts (Build) | 4 | Specialist routing + 44 tools + governed proposals; LangGraph and re-planning are not the default path yet. |
| Measurable impact (Validate) | 3 | KPIs are defined (phase 03 §9) but every number so far is synthetic; no before/after from a real fleet. |
| Originality | 4 | Specialist-routed agentic SQL + fingerprint governance is distinctive; VROOM/OSRM/Whisper reuse is proper open source. |

## 6. Rules, IP and legal risks
- T&C 10.4 (never used, sole owner): application.md already warns to keep it undeployed with no client contract; verify no PO/handover exists. "For a government fleet" wording (issue 3) and the research note describing a 12,432-vehicle deployment with RTA/Asateel/NESA references (`Plan/camera fleet - research/UAE Fleet Video Telematics Architecture.txt`) could read as prior client work; confirm that file is hypothetical research and scrub any real-org detail.
- T&C 2.4 (original work): the royal speech transcript is someone else's words (issue 1); STATUS.md notes "US crash clips accepted as-is" and 18 vehicle cutouts — confirm licences for every clip/image before the video.
- T&C 2.5 (political/religious, UAE law): the royal voice sample + transcript + Maktoum fixture (issues 1, 5) are the highest risks; remove all three. No other political/religious content found in tracked text (41 "government" hits reviewed; rest are generic kinds/labels).
- Data protection: founder Gmail in seed (issue 5); phase 03 position data is personal data but its plan already limits tracking to active runs with 30-day retention.
- Third-party terms: Google order-confirm is a documented accepted demo risk (D-91); OSM attribution ("© OpenStreetMap contributors" + ODbL link) must appear wherever OSRM output shows, including the video.

## 7. The January demo
Simplest 2–3 minute flow (all on merged main, no wizard, no live ops):
1. (0:00–0:50) Voice/text in Arabic: "which vans are free tomorrow at Al Quoz?" → step pills stream (routing → specialist → SQL template) → KPI cards + table + map. Shows bilingual agentic SQL.
2. (0:50–1:50) "Take DXB V 92000 from Rashed and give to Ahmed" → disambiguation picker → proposal card with precondition fingerprint → tap Confirm → audit entry + owner email. Shows governed action.
3. (1:50–2:30) Executive Turn Log replay of both turns + versioned HTML report export. Shows traceability.
Hide from the video: tool counts, engine switch, Settings/Local Runtime, 3D map, Google compare, RAG answers, route wizard, anything labelled internal (driver id suffixes).
Must be fixed by 22 Dec: royal voice swap (blocker — it is the AR TTS voice), "government fleet" wording, Gmail→example.com seed, DB snapshot restored on the demo machine, OSRM fixed or map shots pre-recorded, engine frozen on legacy, full `dev.py test` green by the lead, rehearsal script run twice.

## 8. The one change that matters most
Replace the royal-named TTS reference voice and purge all royal-named assets from the repo and its history. It is simultaneously an eligibility risk (T&C 2.5), a legal/reputational risk (a cloned leader's voice), and a demo defect (it voices the Arabic demo). Everything else is copy edits or scope cuts.

## 9. What you could not check
- Any live run: no DB, API, LM Studio, or voice/OSRM services running (all UNVERIFIED live behaviour: answer quality, voice, maps, replay, email delivery, RAG, 3D follow mode).
- Dataset counts and contents: 316,953 trips, 100% dashcam coverage, seed contents (generator scenarios and data files are off-limits; no DB to recount).
- All perf figures: token reduction, sub-second accuracy, 1-second reset, <1s verification, OSRM quality.
- The 3 unmerged routing branches beyond their log lines (wizard/wiring code not reviewed in detail).
- A route-by-route audit that every write goes through proposal→confirm→audit (pattern verified, exhaustive audit not done).
- The `.env` files, audio files, and the HAV `tests/` root dir beyond the bank check (all off-limits or out of scope).
- dubai-io `dev/masar` and `apps/masar/` (do not exist) and any submission-portal behaviour.
