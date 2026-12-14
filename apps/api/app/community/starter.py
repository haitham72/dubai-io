"""Job 1: Newcomer Starter Path & Resident-Cited Answers.

Four-step newcomer intake:
  1. District (validated against DUBAI_AREAS; district-only, never address)
  2. Languages (user-stated)
  3. Weekly need
  4. One question -> agent retrieves from permission-checked published resident
     posts (with post-ID citations, or honest "Not enough evidence"), stages an
     approval snapshot, posts ONLY after explicit user tap, and suggests two
     public groups (joining requires its own explicit tap).
"""
from __future__ import annotations

import json
import re
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from ..actions import fingerprint
from . import impact, store as cm
from .routes import (
    POST_COLS,
    _blocked_owners,
    _post_held_or_upheld,
    _post_removed,
    create_checked_post,
    group_row,
    is_active_member,
    notify_mentions,
    post_row,
    present_post,
    profile_by_owner,
    require_group,
    scope,
)

router = APIRouter(tags=["community-starter"])

_WORD_RE = re.compile(r"[a-z0-9]{2,}")
_STOPWORDS = frozenset({
    "the", "and", "for", "with", "near", "from", "that", "this", "what", "where",
    "when", "how", "who", "are", "you", "can", "find", "good", "best", "need",
    "help", "have", "has", "any", "into", "about", "dubai", "week", "looking",
})

_QUERY_SYNONYMS: dict[str, tuple[str, ...]] = {
    "doctor": ("clinic", "gp", "medical", "pediatrician", "healthcare"),
    "clinic": ("doctor", "gp", "medical", "hospital"),
    "family": ("kids", "pediatrician", "children", "clinic"),
    "plumber": ("maintenance", "leak", "pipe", "handyman", "repair"),
    "moving": ("movers", "relocation", "packing", "truck", "furniture"),
    "school": ("nursery", "curriculum", "admissions", "education"),
    "rent": ("tenancy", "ejari", "lease", "deposit", "apartment"),
    "baker": ("bakery", "bread", "cake", "pastry", "homemade"),
}

DDL = (
    """CREATE TABLE IF NOT EXISTS cm_starter_drafts (
        id TEXT PRIMARY KEY,
        owner TEXT NOT NULL,
        district TEXT NOT NULL,
        languages TEXT NOT NULL DEFAULT '[]',
        weekly_need TEXT NOT NULL,
        question TEXT NOT NULL,
        answer_json TEXT NOT NULL DEFAULT '{}',
        suggested_groups_json TEXT NOT NULL DEFAULT '[]',
        revision INTEGER NOT NULL DEFAULT 1,
        snapshot_hash TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'draft',
        post_id TEXT,
        group_id TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )""",
)


def setup_starter(store) -> None:
    if getattr(store, "_starter_ready", False):
        return
    cm.setup(store)
    impact.setup_impact(store)
    for stmt in DDL:
        store.db.execute(stmt)
    store.db.commit()
    store._starter_ready = True


def _tokens(text: str) -> list[str]:
    out: list[str] = []
    seen: set[str] = set()
    for w in _WORD_RE.findall((text or "").lower()):
        if w in _STOPWORDS or w in seen:
            continue
        seen.add(w)
        out.append(w)
    return out


def _bounded_query_expansions(question: str, district: str = "") -> list[list[str]]:
    """Expand question into at most 3 bounded phrasing token sets, falling back to raw tokens."""
    raw = _tokens(question)
    if not raw:
        return [[]]
    try:
        variants: list[list[str]] = [raw]
        syn_tokens: list[str] = []
        for tok in raw:
            syn_tokens.append(tok)
            for alt in _QUERY_SYNONYMS.get(tok, ())[:2]:
                if alt not in syn_tokens:
                    syn_tokens.append(alt)
        if syn_tokens != raw:
            variants.append(syn_tokens[:12])
        if district:
            dist_tokens = raw + [t for t in _tokens(district) if t not in raw]
            if dist_tokens not in variants:
                variants.append(dist_tokens[:12])
        return variants[:3]
    except Exception:
        return [raw]


def _norm_text_fp(text: str) -> str:
    return " ".join((text or "").strip().lower().split())


def search_resident_answers(
    store,
    owner: str,
    question: str,
    *,
    district: str = "",
    max_results: int = 3,
) -> dict:
    """Retrieve permission-checked published resident posts and build cited excerpts."""
    cm.setup(store)
    expansions = _bounded_query_expansions(question, district)
    base_tokens = set(expansions[0])
    expanded_tokens = {t for group in expansions for t in group}
    district_tokens = set(_tokens(district))

    if not base_tokens:
        return {
            "answered": False,
            "summary": None,
            "citations": [],
            "honest_notice": "Not enough evidence in resident posts yet. You can post your question to a suggested group below.",
            "provenance": "user_supplied",
        }

    blocked = _blocked_owners(store, owner)
    active_groups = {
        r[0]
        for r in store.db.execute(
            "SELECT group_id FROM cm_group_members WHERE owner=? AND status='active'",
            (owner,),
        ).fetchall()
    }

    rows = store.db.execute(
        f"SELECT {POST_COLS} FROM cm_posts WHERE deleted=0 AND COALESCE(publish_state,'published')='published' ORDER BY created_at DESC, id DESC"
    ).fetchall()

    scored: list[tuple[float, tuple]] = []
    for row in rows:
        pid, author, gid, text, *_rest = row
        if author in blocked or _post_held_or_upheld(row) or _post_removed(store, pid):
            continue
        if gid:
            grp = group_row(store, gid)
            if grp and grp[4] == "private" and gid not in active_groups:
                continue
        hay_tokens = set(_tokens(text))
        direct_hits = base_tokens & hay_tokens
        if not direct_hits:
            continue
        expanded_hits = expanded_tokens & hay_tokens
        dist_hits = district_tokens & hay_tokens
        score = len(direct_hits) * 2.0 + len(expanded_hits) * 0.5 + len(dist_hits) * 1.2
        # Require meaningful topical match (at least 2 overlapping tokens or 1 specific non-district token + context)
        non_dist_direct = direct_hits - district_tokens
        if not non_dist_direct:
            continue
        if len(base_tokens) >= 2 and len(direct_hits) < 2 and len(expanded_hits) < 2:
            continue
        scored.append((score, row))

    # Judge first, then dedupe (NewsFindr lesson)
    scored.sort(key=lambda pair: (-pair[0], pair[1][8] or "", pair[1][0]))

    citations: list[dict] = []
    seen_fps: set[str] = set()
    for _score, row in scored:
        pid, author, gid, text, _rev, _pinned, _del, prov, created_at, _upd, *_ = row
        fp = _norm_text_fp(text)
        if fp in seen_fps:
            continue
        seen_fps.add(fp)
        prof = profile_by_owner(store, author)
        handle = prof[1] if prof else ("demo" if author == "demo" else "resident")
        citations.append(
            {
                "post_id": pid,
                "author_owner": author,
                "author_handle": handle,
                "group_id": gid,
                "excerpt": text.strip()[:240],
                "provenance": prov or "user_supplied",
                "as_of": created_at,
            }
        )
        if len(citations) >= max_results:
            break

    if not citations:
        return {
            "answered": False,
            "summary": None,
            "citations": [],
            "honest_notice": "Not enough evidence in resident posts yet. You can post your question to a suggested group below.",
            "provenance": "user_supplied",
        }

    summary_parts = [f"@{c['author_handle']} ({c['post_id']}): {c['excerpt']}" for c in citations]
    return {
        "answered": True,
        "summary": "Residents shared these answers: " + " | ".join(summary_parts),
        "citations": citations,
        "honest_notice": None,
        "provenance": "demo_fixture"
        if all(c["provenance"] == "demo_fixture" for c in citations)
        else "user_supplied",
    }


def suggest_two_groups(
    store,
    owner: str,
    *,
    district: str,
    weekly_need: str,
    question: str,
) -> list[dict]:
    """Return up to 2 public groups matching district + need + question. Never auto-joins."""
    cm.setup(store)
    needles = set(_tokens(f"{district} {weekly_need} {question}"))
    dist_needles = set(_tokens(district))
    rows = store.db.execute(
        "SELECT id,name,handle,description,visibility,owner,provenance,created_at FROM cm_groups WHERE visibility='public'"
    ).fetchall()
    ranked: list[tuple[float, int, tuple]] = []
    for g in rows:
        gid, name, handle, desc, _vis, _own, prov, created_at = g
        hay_tokens = set(_tokens(f"{name} {handle} {desc}"))
        overlap = needles & hay_tokens
        dist_overlap = dist_needles & hay_tokens
        members = store.db.execute(
            "SELECT COUNT(*) FROM cm_group_members WHERE group_id=? AND status='active'",
            (gid,),
        ).fetchone()[0]
        score = len(overlap) * 2.0 + len(dist_overlap) * 2.5 + min(members, 20) * 0.05
        ranked.append((score, members, g))
    ranked.sort(key=lambda item: (-item[0], -item[1], item[2][7] or "", item[2][0]))
    out: list[dict] = []
    for score, members, g in ranked[:2]:
        gid, name, handle, desc, _vis, _own, prov, created_at = g
        hay_tokens = set(_tokens(f"{name} {handle} {desc}"))
        matched = sorted(needles & hay_tokens)
        why = (
            f"Matches {', '.join(matched[:3])} ({district})"
            if matched
            else f"Active public community near {district}"
        )
        out.append(
            {
                "id": gid,
                "name": name,
                "handle": handle,
                "description": desc,
                "member_count": int(members),
                "is_member": is_active_member(store, gid, owner),
                "why_this": why,
                "provenance": prov or "user_supplied",
                "as_of": created_at,
            }
        )
    return out


def _record_citations_safe(store, *, citations: list[dict], question_id: str) -> None:
    try:
        from . import helpers
        for c in citations:
            helpers.record_citation(
                store,
                helper_owner=c["author_owner"],
                source_post_id=c["post_id"],
                question_id=question_id,
                provenance=c.get("provenance") or "user_supplied",
            )
    except Exception:
        pass


# ---------------------------------------------------------------- models
class StarterPlanIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    district: str = Field(min_length=2, max_length=80)
    languages: list[str] = Field(min_length=1, max_length=8)
    weekly_need: str = Field(min_length=2, max_length=300)
    question: str = Field(min_length=4, max_length=1500)


class StarterPostIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    draft_id: str = Field(min_length=1, max_length=100)
    snapshot_hash: str = Field(min_length=8, max_length=128)
    group_id: str | None = Field(default=None, max_length=100)
    approved: bool = False


class AskQuestionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=4, max_length=1500)
    district: str | None = Field(default=None, max_length=80)


def _starter_snapshot(owner: str, district: str, languages: list[str], weekly_need: str, question: str) -> str:
    return fingerprint(
        {
            "owner": owner,
            "district": district,
            "languages": languages,
            "weekly_need": weekly_need,
            "question": question,
        }
    )


# ---------------------------------------------------------------- endpoints
@router.post("/api/community/starter/plan")
def plan_starter(body: StarterPlanIn, request: Request):
    store, owner = scope(request)
    district = impact.validate_district(body.district)
    languages = [str(lang).strip() for lang in body.languages if str(lang).strip()][:8]
    if not languages:
        raise HTTPException(422, "At least one language is required.")
    weekly_need = body.weekly_need.strip()
    question = body.question.strip()
    if not weekly_need or not question:
        raise HTTPException(422, "weekly_need and question are required.")

    with store.lock:
        setup_starter(store)
        stamp = cm.now()
        prof = profile_by_owner(store, owner)
        if prof:
            store.db.execute(
                "UPDATE cm_profiles SET area=?, languages=?, weekly_need=?, updated_at=? WHERE owner=?",
                (district, json.dumps(languages), weekly_need, stamp, owner),
            )
        answer = search_resident_answers(store, owner, question, district=district)
        suggested_groups = suggest_two_groups(
            store, owner, district=district, weekly_need=weekly_need, question=question
        )
        did = uuid4().hex
        snap = _starter_snapshot(owner, district, languages, weekly_need, question)
        store.db.execute(
            "INSERT INTO cm_starter_drafts (id,owner,district,languages,weekly_need,question,answer_json,suggested_groups_json,revision,snapshot_hash,status,post_id,group_id,created_at,updated_at) "
            "VALUES (?,?,?,?,?,?,?,?,1,?,'draft',NULL,NULL,?,?)",
            (
                did,
                owner,
                district,
                json.dumps(languages),
                weekly_need,
                question,
                json.dumps(answer),
                json.dumps(suggested_groups),
                snap,
                stamp,
                stamp,
            ),
        )
        store.db.commit()
        return {
            "draft_id": did,
            "revision": 1,
            "snapshot_hash": snap,
            "district": district,
            "languages": languages,
            "weekly_need": weekly_need,
            "question": question,
            "answer": answer,
            "suggested_groups": suggested_groups,
            "posted": False,
            "auto_joined": False,
            "provenance": "user_supplied",
            "as_of": stamp,
        }


@router.post("/api/community/starter/post")
def post_starter(body: StarterPostIn, request: Request):
    store, owner = scope(request)
    if not body.approved:
        raise HTTPException(400, "Explicit approval tap is required before posting your question.")
    with store.lock:
        setup_starter(store)
        row = store.db.execute(
            "SELECT id,owner,district,languages,weekly_need,question,answer_json,suggested_groups_json,revision,snapshot_hash,status,post_id,group_id,created_at,updated_at "
            "FROM cm_starter_drafts WHERE id=?",
            (body.draft_id,),
        ).fetchone()
        if not row or row[1] != owner:
            raise HTTPException(404, "Starter draft not found")
        if row[9] != body.snapshot_hash:
            raise HTTPException(409, "Starter draft changed; review the current question before posting.")
        if row[10] == "posted" and row[11]:
            return {
                "post": present_post(store, post_row(store, row[11]), owner),
                "held": False,
                "moderation_event": None,
                "answer": json.loads(row[6] or "{}"),
                "suggested_groups": json.loads(row[7] or "[]"),
                "idempotent": True,
            }
        target_group_id = body.group_id
        if target_group_id:
            grp = require_group(store, target_group_id)
            if grp[4] == "private" and not is_active_member(store, target_group_id, owner):
                raise HTTPException(403, "Join the private group before posting")
            if not is_active_member(store, target_group_id, owner):
                raise HTTPException(403, "Join the group before posting")

        question = row[5]
        pid, hold_event, screen = create_checked_post(
            store,
            owner,
            question,
            target_group_id,
            flair="Question",
        )
        answer = json.loads(row[6] or "{}")
        suggested_groups = json.loads(row[7] or "[]")
        next_status = "held" if hold_event else "posted"
        stamp = cm.now()
        store.db.execute(
            "UPDATE cm_starter_drafts SET status=?, post_id=?, group_id=?, updated_at=? WHERE id=?",
            (next_status, pid, target_group_id, stamp, body.draft_id),
        )
        if not hold_event:
            notify_mentions(store, owner, question, pid, group_id=target_group_id)
            if answer.get("answered") and answer.get("citations"):
                impact.record_impact_event(
                    store,
                    metric_key="answered_with_sources",
                    entity_type="post",
                    entity_id=pid,
                    actor=owner,
                    summary=f"Newcomer question answered from {len(answer['citations'])} resident post(s)",
                    provenance="user_supplied",
                )
                _record_citations_safe(store, citations=answer["citations"], question_id=pid)
            else:
                impact.record_impact_event(
                    store,
                    metric_key="no_answer",
                    entity_type="post",
                    entity_id=pid,
                    actor=owner,
                    summary="No resident evidence yet; question posted openly",
                    provenance="user_supplied",
                )
            if target_group_id:
                impact.record_impact_event(
                    store,
                    metric_key="question_routed",
                    entity_type="post",
                    entity_id=pid,
                    actor=owner,
                    summary=f"Question routed to group {target_group_id}",
                    provenance="user_supplied",
                )
        store.db.commit()
        return {
            "post": present_post(store, post_row(store, pid), owner),
            "held": bool(hold_event),
            "moderation_event": hold_event,
            "rule_name": screen["rule_name"] if hold_event else None,
            "reason": screen["reason"] if hold_event else None,
            "answer": answer,
            "suggested_groups": suggested_groups,
            "idempotent": False,
        }


@router.post("/api/community/questions/ask")
def ask_question(body: AskQuestionIn, request: Request):
    store, owner = scope(request)
    district = impact.validate_district(body.district) if body.district else ""
    with store.lock:
        setup_starter(store)
        answer = search_resident_answers(store, owner, body.question.strip(), district=district)
        suggested_groups = suggest_two_groups(
            store,
            owner,
            district=district or "Dubai Marina",
            weekly_need=body.question.strip(),
            question=body.question.strip(),
        )
        return {
            "question": body.question.strip(),
            "district": district or None,
            "answer": answer,
            "suggested_groups": suggested_groups,
            "as_of": cm.now(),
        }
