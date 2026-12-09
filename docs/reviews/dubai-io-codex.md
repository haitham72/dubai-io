# Dubai-io review — Codex — 9 Dec 2026
Commit reviewed: 4fefc97 (`origin/main`; one docs commit after the other review’s cf64f40)

**Reviews collected (only one first-pass for this project):**
| Project | Reviewer | Branch or path |
|---|---|---|
| dubai-io | SubQ Savant 1.4 Free | `origin/review/dubai-io-subq-savant` → `docs/reviews/dubai-io-subq-savant.md` (local: `~/VsCode/review-dubai-io-subq-savant/docs/reviews/dubai-io-subq-savant.md`) |
| masar | muse-spark | `origin/review/masar-muse-spark` (listed for completeness; not used as evidence here) |
| majlis | Muse | `origin/review/majlis-muse` (same) |

No Gemini/Devin/Codex first-pass for Dubai-io on `origin/review/*`.

## 1. Verdict
**Ready with fixes.**
The Know/Notice backend is real (approval engine, provenance, fail-closed gates). The January video as written in `application.md` Part 4 is not recordable: no approval/task UI in mobile or desktop, no status bar, no harness, and “follow up until a real answer” is a reminder outbox, not inbound-reply detection. Cut the unbuilt surfaces from the pack and put one Do-pillar flow in `apps/mobile`.

## 2. Top issues (max 8, ranked)
| # | Severity | Issue | Evidence | Fix |
|---|---|---|---|---|
| 1 | blocker | No approval card or task thread in demo clients | `rg -l -i 'Approve\|approval' apps/mobile/src apps/desktop/renderer/src` → empty. UI only in paused `apps/site/app/app/decisions/[actionId]/detail.tsx:76,112`. Backend: `apps/api/app/actions.py:308-346` | Port one approval screen + task thread to mobile; bind `POST /api/actions/{id}/approve` |
| 2 | blocker | Desktop status bar claimed present-tense; not built; pack is internally split | Claim: `docs/plan/personal/application.md:78`. Honest: same file Part 0 / Stage, `docs/plan/personal/plan.md:105`. Window: `apps/desktop/electron/main/window.ts:11-18` (no alwaysOnTop). Builder: `electron-builder.yml:10-14` Windows-only | Strike status bar from January copy and video |
| 3 | major | Harness / personal tools: no code, still sold as ability | `application.md:79`; `plan.md:112` “No harness code is built as of 9 Dec” | Cut per plan.md:48 unless one tool is E2E by 20 Dec |
| 4 | major | “Follows up until a real answer” is not built | `application.md:15,64`. Code: scheduled `check_back` into pull outbox `apps/api/app/tasks.py:347-361,458-462`. No Gmail-reply poller in `apps/api/app/` | Reword to “scheduled check-back the user asked for”, or build inbound evidence before claiming it |
| 5 | major | Vault Confirm/Edit/Not true are static; Lower/API only | `apps/mobile/src/features/vault/VaultScreen.tsx:176-186` vs `:61-73` | Wire the four controls or hide them in the shot |
| 6 | major | Chat does not render You told me / I noticed or provenance | `ChatMessageList.tsx` (fact_id+text); Vault labels only | Show labels + source chip in chat and Today |
| 7 | minor | Dual `GET /api/today` handlers (dead tasks route) | `today_feed.py:640` included first (`main.py:158`); `tasks.py:466` later (`main.py:164`). `test_e4_chat_today.py:626-661` asserts feed **wins**, not a collision bug | Delete or rename the tasks.py route; do not treat as a demo blocker |
| 8 | minor | Test counts in the pack are not reproducible here | `requirements.txt` lists `python-multipart==0.0.22` but the existing `apps/api/.venv` has neither that module nor pip. Memory needs Postgres :5442 | Quote only counts from a locked, documented command |

## 3. Claims check
| Claim (quote) | Verdict | Evidence |
|---|---|---|
| PostgreSQL 17 + pgvector + tsvector | Verified | `apps/memory/docker-compose.yml:9`; migrations under `apps/memory/src/temporal_memory/db/migrations/` |
| 1024-d BAAI/bge-m3 HNSW | Verified | `embed.py:17-21`; `0004_semantic_embeddings.sql` |
| “572 passing Postgres tests” | UNVERIFIED | No Postgres; collection errors without DB |
| “~700 passing tests” (API) | UNVERIFIED here | Other review: 696 pass / 3 fail. This venv: 8 collection errors (`python-multipart`) |
| “1,270+ tests passing” | Partly | Arithmetic on unverified memory + ~700 API |
| Contradiction/supersession, RRF, Lower 0.01 | Verified | Other review’s file:line; not re-litigated |
| FastAPI + LangGraph; Luna never acts | Verified | `apps/api/app/luna/graph.py:13-14`; `actions.py:84-103,308-339` |
| Durable task threads + single-tap approval | Partly | Backend yes; no shipping-client UI (issue 1) |
| Always-on status bar Windows and macOS | False | issue 2 |
| Tools assembled from building blocks | Not found | issue 3 |
| Follows up until a real answer | False as written | issue 4 |
| Zero Sensitive Inference | Partly | Bridge/memory gates; lab layer-1 has no `family` (`apps/api/app/lab/sensitive.py:15-23,40-51`) |
| Connectors default off; Delete my data | Partly | Consent + endpoints exist; live purge UNVERIFIED |
| Complements MIRA | N/A | Positioning only |

## 4. Tests run
- `cd apps/api && <dubai-io apps/api .venv> -m pytest -q` (worktree has no `.venv`; used main checkout venv read-only): **interrupted, 8 collection errors** — `RuntimeError: Form data requires "python-multipart"`. venv has no `pip`, so I did not install it.
- Scoped (same interpreter): `pytest -q tests/test_community_*.py tests/test_messenger_*.py tests/test_identity_*.py tests/test_memory_bridge_*.py` → **1 failed, 234 passed, 4 skipped**. Failure: `test_community_two_tower.py::test_benchmark_2000_posts_under_150ms_and_trained_weights` — `ModuleNotFoundError: numpy` from `scripts/train_community_two_tower.py:24`.
- `cd apps/memory && … pytest -q`: **22 collection errors**, interrupted (Postgres / deps). Did not start Postgres.
- Mobile Jest / desktop Vitest: no `node_modules` in this worktree. Not run.

Compared with SubQ Savant: they reported 696/3/23 on a **fresh** venv and two known hindsight failures plus numpy. I could not reproduce 696. Numpy failure **confirmed**. Known hindsight failures **UNVERIFIED** this run (collection never reached them).

## 5. Contest fit (score 1–5 each, one line why)
- **Category definition: 4** — Personal memory + brief + approved action is the right bucket.
- **Real problem: 3** — Founder story only; no user evidence in-repo.
- **Agent behaviour: 3** — Registry + approval + honest `UNKNOWN_STATUS` exist; demo clients cannot show Do.
- **Measurable impact: 2** — Test counts, no outcome metric.
- **Originality: 3** — Visible memory + fail-closed sensitive + evidence-bound status; crowded category.

## 6. Rules, IP and legal risks
Rules 1, 6, 7 hold in `actions.py` (snapshot hash, no second dispatch, `UNKNOWN_STATUS` on unverified adapter). Rule 9: close lab family gap. Rule 2: provenance stored, under-shown in mobile. T&C 2.4: do not ship design boards with third-party marks (`architecture.md` already flags this). Video must be synthetic/`Demo data` until E0–E4 is done. T&C 10.4: tick only if this agent has not been used for a client.

## 7. The January demo
Record what runs, on labelled Demo data:
1. 0:00 title. 2. Mobile Today 3:4 cards with Because / as_of / Demo data. 3. Chat from memory with source chips. 4. Vault: I noticed → Confirm (only if wired) or Lower; Why. 5. Connect statuses. 6. Close on trust rules — **no desktop pill**.
Must fix by 22 Dec if the script keeps Act 2: mobile approval + one task thread. Otherwise rewrite Act 2 to Vault+Today only and drop status bar/harness/follow-until-reply from the form.

## 8. The one change that matters most
Ship **one Do flow in `apps/mobile`** (draft → exact approval card → registered adapter → honest status → optional check-back), and strike every present-tense claim the clients cannot show.

**January ranked fix list (max 10):** 1. Mobile approval + task thread. 2. Strike status bar. 3. Strike harness. 4. Reword follow-up. 5. Wire or hide Vault controls. 6. Chat fact/guess labels. 7. Demo data labels everywhere. 8. Drop colliding tasks `/api/today`. 9. Re-measure tests on a complete venv + Postgres; quote those numbers. 10. Close lab `family` category.

## 9. What you could not check
Live OAuth, E0–E4 private data, Postgres 572, full API 696, mobile/desktop JS tests, gold-month e2e, MIRA pages, pitch deck/video.

## 10. Review of the other reviews
| Reviewer | Their finding (short quote) | Confirmed / Refuted / Unclear | Your evidence |
|---|---|---|---|
| SubQ Savant | “No approval card or task-thread UI in the clients that will be demoed” | Confirmed | empty grep on mobile/desktop src; site-only Approve at `detail.tsx:76,112` |
| SubQ Savant | Desktop status bar “False today” | Confirmed | `window.ts:11-18`; `plan.md:105`; `electron-builder.yml` has `win:` only |
| SubQ Savant | Harness zero code | Confirmed | `plan.md:112` |
| SubQ Savant | Vault Confirm/Edit/Not true static | Confirmed | `VaultScreen.tsx:176-180` vs API Lower `:61-73` |
| SubQ Savant | Chat missing You told me / provenance | Confirmed | Chat list vs Vault labels |
| SubQ Savant | “Two `/api/today` routes collide” as AC-2 production gap | Refuted as a live routing bug | Feed included first; `test_e4_chat_today.py:626-661` asserts **not** shadowed. Dead second handler is minor |
| SubQ Savant | 696 passed / 3 failed / 23 skipped | Unclear | Their fresh venv vs this venv missing `python-multipart`; numpy fail confirmed |
| SubQ Savant | 572 memory tests | Unclear | Same: no Postgres here |
| SubQ Savant | Rules 1/6/7 respected | Confirmed | `actions.py:308-339`; `luna/graph.py:13-14` |
| — (missed) | Follow-up until a real answer | — | `tasks.py` check-back only |
