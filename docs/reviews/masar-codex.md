# Masar review — Codex — 9 Dec 2026
Commit reviewed: dubai-io `4fefc97` (`apps/masar/` **absent** on `main`) + HAV `d4d2cf7` (`main`; no `masar` branch)

**Reviews collected:**
| Project | Reviewer | Branch or path |
|---|---|---|
| masar | muse-spark | `origin/review/masar-muse-spark` → `docs/reviews/masar-muse-spark.md` (local: `~/VsCode/review-masar-muse-spark/docs/reviews/masar-muse-spark.md`) |
| dubai-io | SubQ Savant | `origin/review/dubai-io-subq-savant` (other project) |
| majlis | Muse | `origin/review/majlis-muse` (other project) |

No second Masar review on `origin/review/*`. Code reviewed read-only in `~/VsCode/HAV`. Never opened `.env`, audio binaries, or generator scenario payloads.

## 1. Verdict
**Ready with fixes** for a January **Ask → proposal → confirm** video on synthetic data — **not** ready to submit until the royal TTS assets and “government fleet” framing are gone, and the entry is imported/rebranded as Masar. Live-ops sentences in `application.md` are false today. Phase 03 by ~20 Dec is not realistic.

## 2. Top issues (max 8, ranked)
| # | Severity | Issue | Evidence | Fix |
|---|---|---|---|---|
| 1 | blocker | Real-person royal voice sample + transcript + 8s clip **still tracked**; Habibi/Chatterbox TTS **is** that reference | `git ls-files 'Plan/audio/*'` → `mohamed bin rashed voice sample.mp3`, `sheikh mohamed bin rashed transcript.txt`, `ref-8s.wav`, `ref-8s.txt`. Forced in `.gitignore:273-278`. `infra/voice/habibi/compose.yml:8-15` mounts `Plan/audio:/voices:ro` and sets `HABIBI_REF_AUDIO=/voices/ref-8s.wav`; Chatterbox same pattern | Replace with a consented non-royal voice; delete the four files; scrub git history before any public video |
| 2 | blocker | Not in dubai-io; still branded HAV | `ls apps/masar` on dubai-io → missing. HAV `README.md:1` “HAV — Vehicle Observation” | Import + rebrand + scrub, or submit from a renamed HAV |
| 3 | major | “for a UAE/Dubai government fleet” in product docs vs application’s own rewrite instruction | HAV `README.md:3`, `ARCHITECTURE.md:3`, `scripts/bench/thinking_budget.py:44`; instruction `docs/plan/business/application.md:5`. Research: `Plan/camera fleet - research/UAE Fleet Video Telematics Architecture.txt:1` “12,432-Vehicle UAE Government Fleet” | Reword to fleet operators; treat that research file as hypothetical or remove org-scale claims |
| 4 | major | Live ops written in present tense; phase 03 untracked, nothing built | `docs/plan/business/application.md:83` vs HAV `Plan/plans/FLEET_LIVE_OPS_PHASE_03.md:2` and `git status` → `??` | Roadmap tense only |
| 5 | major | Personal Gmail + ruling-family fixture names | `scripts/seed_investor_demo.py:248,259` `system722@gmail.com`; `backend/tests/agent/test_record_context.py:26` `Nasser Al Maktoum`; also `Saeed Al Maktoum` in `test_q1_q3_analytics.py:346`; `Royal Protocol` dept `:188` | `@example.com`; clearly fictional names |
| 6 | major | Route wizard not on HAV main; OSRM crash-loop; hav-db down | `feat/routing-wizard` unmerged; `docker ps`: `hav-osrm-osrm-1 Restarting (1)`; `hav-db Exited (255) 8 hours`; `pg_isready :5433` no response | Cut wizard from video; restore DB on demo machine |
| 7 | minor | Count drift | SQL templates `git ls-files 'backend/app/sql/*.sql' \| wc -l` → **110** not 111; alembic `50` files, file `0053_fleet_routing.py` exists; `STATUS.md:9` still says head `0052`; `engine.py:31` default legacy | Fix copy; freeze legacy for the demo |
| 8 | minor | Full backend suite not run here | DB required; AGENTS.md: lead runs DB tests | Lead `python scripts/dev.py test` |

## 3. Claims check
| Claim | Verdict | Evidence |
|---|---|---|
| 6 specialists | Verified | `specialists.py:31-144` keys: driver_assignment, accidents_dashcam, fines_compliance, fuel_tolls_trips, approvals_policy, fleet_analytics |
| 44 typed tools, no raw SQL | Verified | `rg -c 'ToolSpec\(' tools_specs.py` → 44 |
| 111 SQL templates | Partly | 110 files |
| Numbers, charts, maps, dashcam | Verified | Other review’s paths; not re-opened |
| Proposal + fingerprint + audit | Verified | `proposals/service.py`; D-13 |
| Fingerprinted vs live data | Verified | `fn_precondition_fingerprint` |
| Bilingual AR TTS | Partly | Pipeline exists; default AR ref is royal sample (issue 1) |
| Local models + cloud fallback | Verified | ARCHITECTURE (docs) |
| Synthetic seed 42; 316,953 trips | Partly / UNVERIFIED | seed in generator config; trip count not recounted (no DB) |
| LangGraph interrupt/resume | Partly | Code present; demo `AGENT_ENGINE=legacy` (`STATUS.md:11`, `engine.py:31`) |
| Whisper + EN/AR TTS | Verified (code) | live UNVERIFIED |
| “follows each run… re-plan” | False | phase 03 untracked |
| 52 migrations | False | 50 revision files |
| Zero real personal data | False | Gmail + royal audio + Maktoum fixtures |
| Video “Take DXB V 92000…” | Partly | Wiring in STATUS; live UNVERIFIED |

## 4. Tests run
- `cd ~/VsCode/HAV/backend && .venv/bin/python -m pytest --collect-only -q` → exit 0 (no collection errors). This pytest `-q` did not print a single “N tests collected” line; muse-spark’s **1963 / 124 files** is therefore **Unclear**, not re-counted.
- `HAV_TEST_DB_SUFFIX=review01 … pytest tests/voice/test_tts_cache.py -q -p no:cacheprovider` → **4 passed**.
- `cd frontend && npm run test:unit` → **179 passed, 0 failed**.
- `python scripts/question_bank_check.py` → exit 0 (EN/AR bank printed).
- `ruff check app tests` → **Found 9 errors** (matches muse-spark; STATUS still says 7).
- `pg_isready -h localhost -p 5433` → no response. `hav-db` exited; OSRM restarting. Full suite not run (rules: do not start services / change DBs).

## 5. Contest fit (score 1–5 each, one line why)
- **Category: 4** — Business fleet agent; government-fleet wording hurts eligibility optics.
- **Real problem: 5** — Spreadsheet ops + honest client “too complex” is signal.
- **Agent behaviour: 4** — Specialists + typed SQL + governed writes; live re-plan unbuilt.
- **Measurable impact: 3** — KPIs planned; all numbers synthetic.
- **Originality: 4** — Governance + specialist SQL is distinctive; VROOM/OSRM/Whisper are libraries.

## 6. Rules, IP and legal risks
**Plan/audio:** still tracked. **TTS from that clip:** yes — Habibi and Chatterbox `REF_AUDIO` = `ref-8s.wav` (D-76 explicitly committed the sample). T&C 2.5 / voice-cloning / political-figure risk.

**Remaining royal / ruling-family / government-office names** (`git grep -n -i -E "maktoum|sheikh|bin rash(e|i)d|hamdan|diwan|royal|dubai police|government fleet"` excluding bulky geo JSON):
- Product copy: `README.md:3`, `ARCHITECTURE.md:3`, `thinking_budget.py:44` government fleet.
- Audio filenames (issue 1).
- Fixtures: Nasser Al Maktoum, Saeed Al Maktoum, Royal Protocol.
- Issuers: Dubai Police in seed/tests/generator (`seed_investor_demo.py:327-329`, `generator/full/build.py:291`).
- Roads: Sheikh Zayed / Sheikh Maktoum Bin Rashid comments in `road_network.py:81,112,143`; Salik id `salik-maktoum`.
- Toll catalog OSM names (Sheikh Khalifa Bridge, etc.) in `generator/geo/gates.uae.v1.json`.
- D-03: fictional **royal-household** roles still in scope as Tier 3 (`DECISIONS.md:334`).
- Research: 12,432-vehicle UAE Government Fleet txt:1.
No `hamdan` / `diwan` hits in HAV app code (those are Majlis).

T&C 10.4: keep undeployed; “government fleet” + VIP users in AGENTS.md can read as prior client work. Dashcam “US crash clips accepted as-is” (STATUS) needs licences. OSM attribution on any map shot.

## 7. The January demo
Simplest 2–3 min (merged main only): AR/EN ask “which vans are free tomorrow at Al Quoz?” → specialist + SQL pills → KPI/table/map; then “Take DXB V 92000 from Rashed and give to Ahmed” → picker → fingerprint → Confirm → audit. Hide wizard, live ops, engine switch, tool-count brag, internal ids.
Must fix by 22 Dec: royal voice purge, wording, Gmail, DB restore, OSRM or pre-record maps, freeze legacy, two rehearsals.

Phase 03 January slice (simulated live day → re-plan → tap): **not feasible** by ~20 Dec (plan untracked, OSRM unhealthy, wizard unmerged).

## 8. The one change that matters most
Purge the royal-named voice assets and stop using them as TTS reference. Everything else is copy or scope.

**January ranked fix list (max 10):** 1. Delete/replace Plan/audio + history. 2. Point TTS at a consented voice. 3. Import/rebrand Masar. 4. Drop government-fleet wording + 12,432 research claim. 5. Past-tense live ops. 6. Gmail → example.com. 7. Rename Maktoum fixtures. 8. Cut wizard/live-ops from video. 9. Restore demo DB; fix or skip OSRM. 10. Correct 110 templates / 50 migrations / LangGraph-opt-in.

## 9. What you could not check
Live Ask quality, maps, email, RAG, 3D follow, trip recount, perf figures, audio contents (not opened), unmerged wizard code in detail, dubai-io `apps/masar/` (does not exist).

## 10. Review of the other reviews
| Reviewer | Their finding (short quote) | Confirmed / Refuted / Unclear | Your evidence |
|---|---|---|---|
| muse-spark | Royal voice tracked + mounted as TTS | Confirmed | `git ls-files Plan/audio/*`; `habibi/compose.yml:8-15` |
| muse-spark | `apps/masar/` never imported | Confirmed | no tree on `origin/main` |
| muse-spark | Government fleet wording | Confirmed | README:3, ARCHITECTURE:3, thinking_budget.py:44 |
| muse-spark | Live ops present tense vs untracked phase 03 | Confirmed | application.md:83; `?? FLEET_LIVE_OPS_PHASE_03.md` |
| muse-spark | Gmail + Nasser Al Maktoum | Confirmed | seed_investor_demo.py:248; test_record_context.py:26 |
| muse-spark | Wizard unmerged; OSRM Restarting | Confirmed | docker ps; extra: `hav-db Exited` |
| muse-spark | 111→110; 52 vs 50 files | Confirmed | wc -l sql=110; alembic=50 |
| muse-spark | 1963 tests collected | Unclear | collect-only exit 0; no printed total this run |
| muse-spark | frontend 179 passed | Confirmed | `npm run test:unit` |
| muse-spark | ruff 9 errors | Confirmed | `Found 9 errors` |
| — (missed) | D-03 royal-household still in product scope; Saeed Al Maktoum; Royal Protocol; 12,432-vehicle research title | — | DECISIONS.md:334; test_q1_q3_analytics.py:188,346; research txt:1 |
