"""Stretch 4(a): Helper Record (Job 1).

Counts are computed purely from event tables:
  - ``cm_helper_citations`` (answers cited)
  - ``cm_question_resolutions`` (questions resolved)
  - ``cm_helper_thanks`` (thanks received)

No scores, no levels, no ranking, and no leaderboard.
Seeded rows carry ``provenance='demo_fixture'`` so the UI shows ``Demo data``.
"""
from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from . import store as cm
from .routes import _is_blocked_pair, post_row, profile_by_handle, scope

router = APIRouter(tags=["community-helpers"])

DDL = (
    """CREATE TABLE IF NOT EXISTS cm_helper_citations (
        id TEXT PRIMARY KEY,
        helper_owner TEXT NOT NULL,
        source_post_id TEXT NOT NULL,
        question_id TEXT NOT NULL,
        provenance TEXT NOT NULL DEFAULT 'user_supplied',
        created_at TEXT NOT NULL
    )""",
    "CREATE UNIQUE INDEX IF NOT EXISTS cm_helper_citations_uniq ON cm_helper_citations(helper_owner, source_post_id, question_id)",
    """CREATE TABLE IF NOT EXISTS cm_helper_thanks (
        id TEXT PRIMARY KEY,
        from_owner TEXT NOT NULL,
        to_owner TEXT NOT NULL,
        post_id TEXT NOT NULL DEFAULT '',
        note TEXT NOT NULL DEFAULT '',
        provenance TEXT NOT NULL DEFAULT 'user_supplied',
        created_at TEXT NOT NULL
    )""",
    "CREATE UNIQUE INDEX IF NOT EXISTS cm_helper_thanks_uniq ON cm_helper_thanks(from_owner, to_owner, post_id)",
    """CREATE TABLE IF NOT EXISTS cm_question_resolutions (
        id TEXT PRIMARY KEY,
        question_post_id TEXT NOT NULL,
        helper_owner TEXT NOT NULL,
        resolved_by TEXT NOT NULL,
        provenance TEXT NOT NULL DEFAULT 'user_supplied',
        created_at TEXT NOT NULL
    )""",
    "CREATE UNIQUE INDEX IF NOT EXISTS cm_question_resolutions_uniq ON cm_question_resolutions(question_post_id, helper_owner)",
)


def setup_helpers(store) -> None:
    if getattr(store, "_helpers_ready", False):
        return
    cm.setup(store)
    for stmt in DDL:
        store.db.execute(stmt)
    store.db.commit()
    store._helpers_ready = True


def record_citation(
    store,
    *,
    helper_owner: str,
    source_post_id: str,
    question_id: str,
    provenance: str = "user_supplied",
    created_at: str | None = None,
    citation_id: str | None = None,
) -> None:
    setup_helpers(store)
    cid = citation_id or uuid4().hex
    stamp = created_at or cm.now()
    store.db.execute(
        "INSERT OR IGNORE INTO cm_helper_citations (id,helper_owner,source_post_id,question_id,provenance,created_at) VALUES (?,?,?,?,?,?)",
        (cid, helper_owner, source_post_id, question_id, provenance, stamp),
    )


def _count_with_demo(store, table: str, owner_col: str, target_owner: str) -> tuple[int, int, str]:
    row = store.db.execute(
        f"SELECT COUNT(*), SUM(CASE WHEN provenance='demo_fixture' THEN 1 ELSE 0 END), MAX(created_at) "
        f"FROM {table} WHERE {owner_col}=?",
        (target_owner,),
    ).fetchone()
    return int(row[0] or 0), int(row[1] or 0), (row[2] or "")


def build_helper_record(store, *, target_owner: str, handle: str) -> dict:
    setup_helpers(store)
    cited_total, cited_demo, cited_at = _count_with_demo(
        store, "cm_helper_citations", "helper_owner", target_owner
    )
    res_total, res_demo, res_at = _count_with_demo(
        store, "cm_question_resolutions", "helper_owner", target_owner
    )
    thx_total, thx_demo, thx_at = _count_with_demo(
        store, "cm_helper_thanks", "to_owner", target_owner
    )
    total_demo = cited_demo + res_demo + thx_demo
    total_all = cited_total + res_total + thx_total
    has_demo = total_demo > 0
    provenance = (
        "demo_fixture"
        if (total_all > 0 and total_demo == total_all)
        else ("mixed" if has_demo else "user_supplied")
    )
    latest = max((t for t in (cited_at, res_at, thx_at) if t), default=cm.now())
    return {
        "handle": handle,
        "owner": target_owner,
        "answers_cited": cited_total,
        "questions_resolved": res_total,
        "thanks_received": thx_total,
        "demo_counts": {
            "answers_cited": cited_demo,
            "questions_resolved": res_demo,
            "thanks_received": thx_demo,
        },
        "has_demo_data": has_demo,
        "provenance": provenance,
        "as_of": latest,
    }


class ThanksIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    post_id: str = Field(default="", max_length=100)
    note: str = Field(default="", max_length=300)


class ResolveQuestionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    helper_handle: str = Field(min_length=1, max_length=60)


@router.post("/api/community/helpers/{handle}/thanks")
def send_thanks(handle: str, request: Request, body: ThanksIn | None = None):
    payload = body or ThanksIn()
    store, owner = scope(request)
    with store.lock:
        setup_helpers(store)
        target = profile_by_handle(store, handle)
        if not target:
            raise HTTPException(404, "Helper profile not found")
        target_owner = target[0]
        if target_owner == owner:
            raise HTTPException(400, "You cannot thank yourself")
        if _is_blocked_pair(store, owner, target_owner):
            raise HTTPException(404, "Helper profile not found")
        pid = (payload.post_id or "").strip()
        if pid and not post_row(store, pid):
            raise HTTPException(404, "Post not found")
        tid = uuid4().hex
        stamp = cm.now()
        store.db.execute(
            "INSERT OR IGNORE INTO cm_helper_thanks (id,from_owner,to_owner,post_id,note,provenance,created_at) VALUES (?,?,?,?,?,'user_supplied',?)",
            (tid, owner, target_owner, pid, payload.note.strip(), stamp),
        )
        cm.notify(
            store,
            target_owner,
            owner,
            "thanks",
            f"thanks:{owner}:{target_owner}:{pid}",
            text="A neighbour thanked you for helping!",
            post_id=pid or None,
        )
        store.db.commit()
        rec = build_helper_record(store, target_owner=target_owner, handle=target[1])
        return {
            "thanked": True,
            "helper_handle": target[1],
            "thanks_received": rec["thanks_received"],
            "record": rec,
            "as_of": stamp,
        }


@router.post("/api/community/posts/{post_id}/resolve-question")
def resolve_question(post_id: str, body: ResolveQuestionIn, request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_helpers(store)
        prow = post_row(store, post_id)
        if not prow or prow[6]:
            raise HTTPException(404, "Question post not found")
        if prow[1] != owner:
            raise HTTPException(403, "Only the question author can mark who resolved it")
        helper = profile_by_handle(store, body.helper_handle)
        if not helper:
            raise HTTPException(404, "Helper profile not found")
        if helper[0] == owner:
            raise HTTPException(400, "You cannot mark yourself as the helper")
        rid = uuid4().hex
        stamp = cm.now()
        store.db.execute(
            "INSERT OR IGNORE INTO cm_question_resolutions (id,question_post_id,helper_owner,resolved_by,provenance,created_at) VALUES (?,?,?,?,'user_supplied',?)",
            (rid, post_id, helper[0], owner, stamp),
        )
        store.db.commit()
        rec = build_helper_record(store, target_owner=helper[0], handle=helper[1])
        return {
            "resolved": True,
            "post_id": post_id,
            "helper_handle": helper[1],
            "questions_resolved": rec["questions_resolved"],
            "record": rec,
            "as_of": stamp,
        }


@router.get("/api/community/profiles/{handle}/helper-record")
def get_helper_record(handle: str, request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_helpers(store)
        target = profile_by_handle(store, handle)
        if not target:
            raise HTTPException(404, "Profile not found")
        if target[0] != owner and _is_blocked_pair(store, owner, target[0]):
            raise HTTPException(404, "Profile not found")
        if target[7] == "private" and target[0] != owner:
            raise HTTPException(404, "Profile not found")
        return {"record": build_helper_record(store, target_owner=target[0], handle=target[1])}
