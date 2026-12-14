"""Stretch 4(d): Thin Volunteer On-Call Board (Job 2).

Scope: match, request card, needed-by date, and expiry. Handover is March.
Rules:
  - Requester approves exact volunteers to contact before any notification fires.
  - No 'accepted' / 'matched' state without the volunteer's own accept reply.
  - Request closes ('resolved') only after a volunteer accepts and the requester taps resolve.
  - District-level location only (DUBAI_AREAS).
"""
from __future__ import annotations

from datetime import datetime, timezone
import json
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field

from . import impact, store as cm
from .routes import profile_by_owner, scope

router = APIRouter(tags=["community-volunteers"])

DDL = (
    """CREATE TABLE IF NOT EXISTS cm_volunteers (
        owner TEXT PRIMARY KEY,
        district TEXT NOT NULL,
        skills TEXT NOT NULL DEFAULT '[]',
        available INTEGER NOT NULL DEFAULT 1,
        provenance TEXT NOT NULL DEFAULT 'user_supplied',
        updated_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS cm_help_requests (
        id TEXT PRIMARY KEY,
        requester_owner TEXT NOT NULL,
        district TEXT NOT NULL,
        need_text TEXT NOT NULL,
        skills TEXT NOT NULL DEFAULT '[]',
        needed_by TEXT NOT NULL,
        expires_at TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'proposed',
        proposed_volunteers TEXT NOT NULL DEFAULT '[]',
        approved_volunteers TEXT NOT NULL DEFAULT '[]',
        accepted_by TEXT,
        resolved_at TEXT,
        provenance TEXT NOT NULL DEFAULT 'user_supplied',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )""",
)


def setup_volunteers(store) -> None:
    if getattr(store, "_volunteers_ready", False):
        return
    cm.setup(store)
    impact.setup_impact(store)
    for stmt in DDL:
        store.db.execute(stmt)
    store.db.commit()
    store._volunteers_ready = True


def _parse_iso(raw: str) -> datetime:
    clean = (raw or "").strip()
    if clean.endswith("Z"):
        clean = clean[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(clean)
    except ValueError as exc:
        raise HTTPException(422, f"Invalid ISO timestamp: {raw!r}") from exc
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _is_expired(expires_at: str) -> bool:
    try:
        dt = _parse_iso(expires_at)
    except HTTPException:
        return True
    return dt <= datetime.now(timezone.utc)


def _expire_if_needed(store, row) -> str:
    status = row[7]
    if status in ("proposed", "contacted") and _is_expired(row[6]):
        stamp = cm.now()
        store.db.execute(
            "UPDATE cm_help_requests SET status='expired', updated_at=? WHERE id=?",
            (stamp, row[0]),
        )
        return "expired"
    return status


def _match_volunteers(store, *, requester: str, district: str, skills: list[str]) -> list[dict]:
    req_skills = {s.strip().lower() for s in skills if s.strip()}
    rows = store.db.execute(
        "SELECT owner, district, skills, available, provenance, updated_at FROM cm_volunteers WHERE available=1"
    ).fetchall()
    scored: list[tuple[int, dict]] = []
    for v_owner, v_dist, v_skills_raw, _avail, prov, updated_at in rows:
        if v_owner == requester:
            continue
        try:
            v_skills = [str(s).strip().lower() for s in json.loads(v_skills_raw or "[]") if str(s).strip()]
        except Exception:
            v_skills = []
        overlap = sorted(req_skills & set(v_skills))
        dist_match = v_dist == district
        if not dist_match and not overlap:
            continue
        score = (3 if dist_match else 0) + len(overlap) * 2
        prof = profile_by_owner(store, v_owner)
        scored.append(
            (
                score,
                {
                    "owner": v_owner,
                    "handle": prof[1] if prof else v_owner,
                    "district": v_dist,
                    "skills": v_skills,
                    "matched_skills": overlap,
                    "provenance": prov or "user_supplied",
                    "as_of": updated_at,
                },
            )
        )
    scored.sort(key=lambda pair: (-pair[0], pair[1]["handle"]))
    return [item for _, item in scored[:5]]


def _present_request(store, row) -> dict:
    (
        rid,
        requester,
        district,
        need_text,
        skills_json,
        needed_by,
        expires_at,
        status,
        proposed_json,
        approved_json,
        accepted_by,
        resolved_at,
        prov,
        created_at,
        updated_at,
    ) = row
    req_prof = profile_by_owner(store, requester)
    acc_prof = profile_by_owner(store, accepted_by) if accepted_by else None
    return {
        "id": rid,
        "requester_owner": requester,
        "requester_handle": req_prof[1] if req_prof else requester,
        "district": district,
        "need_text": need_text,
        "skills": json.loads(skills_json or "[]"),
        "needed_by": needed_by,
        "expires_at": expires_at,
        "status": status,
        "proposed_volunteers": json.loads(proposed_json or "[]"),
        "approved_volunteers": json.loads(approved_json or "[]"),
        "accepted_by": accepted_by,
        "accepted_by_handle": acc_prof[1] if acc_prof else accepted_by,
        "resolved_at": resolved_at,
        "provenance": prov,
        "as_of": updated_at,
        "created_at": created_at,
    }


# ---------------------------------------------------------------- models
class VolunteerOptIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    district: str = Field(min_length=2, max_length=80)
    skills: list[str] = Field(min_length=1, max_length=12)
    available: bool = True


class HelpRequestIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    district: str = Field(min_length=2, max_length=80)
    need_text: str = Field(min_length=3, max_length=500)
    skills: list[str] = Field(default_factory=list, max_length=12)
    needed_by: str = Field(min_length=10, max_length=60)
    expires_at: str = Field(min_length=10, max_length=60)


class ApproveContactIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    volunteer_owners: list[str] = Field(min_length=1, max_length=5)


class VolunteerRespondIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: str = Field(pattern="^(accept|decline)$")


# ---------------------------------------------------------------- endpoints
@router.put("/api/community/volunteers/me")
def upsert_volunteer(body: VolunteerOptIn, request: Request):
    store, owner = scope(request)
    district = impact.validate_district(body.district)
    skills = [str(s).strip().lower() for s in body.skills if str(s).strip()][:12]
    if not skills:
        raise HTTPException(422, "At least one volunteer skill is required.")
    with store.lock:
        setup_volunteers(store)
        stamp = cm.now()
        store.db.execute(
            "INSERT INTO cm_volunteers (owner,district,skills,available,provenance,updated_at) VALUES (?,?,?,?,'user_supplied',?) "
            "ON CONFLICT(owner) DO UPDATE SET district=excluded.district, skills=excluded.skills, available=excluded.available, updated_at=excluded.updated_at",
            (owner, district, json.dumps(skills), 1 if body.available else 0, stamp),
        )
        store.db.commit()
        return {
            "volunteer": {
                "owner": owner,
                "district": district,
                "skills": skills,
                "available": body.available,
                "provenance": "user_supplied",
                "as_of": stamp,
            }
        }


@router.post("/api/community/help-requests")
def create_help_request(body: HelpRequestIn, request: Request):
    store, owner = scope(request)
    district = impact.validate_district(body.district)
    _parse_iso(body.needed_by)
    exp_dt = _parse_iso(body.expires_at)
    if exp_dt <= datetime.now(timezone.utc):
        raise HTTPException(422, "expires_at must be in the future.")
    skills = [str(s).strip().lower() for s in body.skills if str(s).strip()][:12]
    with store.lock:
        setup_volunteers(store)
        proposed = _match_volunteers(store, requester=owner, district=district, skills=skills)
        rid = uuid4().hex
        stamp = cm.now()
        # Zero notifications are sent on creation — requester must approve exact contacts.
        store.db.execute(
            "INSERT INTO cm_help_requests (id,requester_owner,district,need_text,skills,needed_by,expires_at,status,proposed_volunteers,approved_volunteers,accepted_by,resolved_at,provenance,created_at,updated_at) "
            "VALUES (?,?,?,?,?,?,?,'proposed',?,'[]',NULL,NULL,'user_supplied',?,?)",
            (
                rid,
                owner,
                district,
                body.need_text.strip(),
                json.dumps(skills),
                body.needed_by.strip(),
                body.expires_at.strip(),
                json.dumps(proposed),
                stamp,
                stamp,
            ),
        )
        store.db.commit()
        row = store.db.execute("SELECT * FROM cm_help_requests WHERE id=?", (rid,)).fetchone()
        return {"help_request": _present_request(store, row)}


@router.post("/api/community/help-requests/{req_id}/approve-contact")
def approve_volunteer_contact(req_id: str, body: ApproveContactIn, request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_volunteers(store)
        row = store.db.execute("SELECT * FROM cm_help_requests WHERE id=?", (req_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Help request not found")
        if row[1] != owner:
            raise HTTPException(403, "Only the requester can approve who is contacted")
        status = _expire_if_needed(store, row)
        if status == "expired":
            store.db.commit()
            raise HTTPException(409, "Help request has expired")
        if status not in ("proposed", "contacted"):
            raise HTTPException(409, f"Help request cannot be contacted in state {status}")

        proposed = json.loads(row[8] or "[]")
        proposed_ids = {v["owner"] for v in proposed}
        selected = list(dict.fromkeys(v.strip() for v in body.volunteer_owners if v.strip()))
        if not selected or any(v not in proposed_ids for v in selected):
            raise HTTPException(422, "Only matched proposed volunteers may be approved for contact.")

        stamp = cm.now()
        store.db.execute(
            "UPDATE cm_help_requests SET status='contacted', approved_volunteers=?, updated_at=? WHERE id=?",
            (json.dumps(selected), stamp, req_id),
        )
        for vol_owner in selected:
            cm.notify(
                store,
                vol_owner,
                owner,
                "help_request",
                f"help-req-contact:{req_id}:{vol_owner}",
                text=f"Help request in {row[2]} (needed by {row[5][:10]}): {row[3][:120]}",
            )
        store.db.commit()
        updated = store.db.execute("SELECT * FROM cm_help_requests WHERE id=?", (req_id,)).fetchone()
        return {"help_request": _present_request(store, updated)}


@router.post("/api/community/help-requests/{req_id}/respond")
def respond_help_request(req_id: str, body: VolunteerRespondIn, request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_volunteers(store)
        row = store.db.execute("SELECT * FROM cm_help_requests WHERE id=?", (req_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Help request not found")
        status = _expire_if_needed(store, row)
        if status == "expired":
            store.db.commit()
            raise HTTPException(409, "Help request has expired")
        approved = json.loads(row[9] or "[]")
        if owner not in approved:
            raise HTTPException(403, "Only an approved contacted volunteer can respond")
        if status != "contacted":
            raise HTTPException(409, f"Cannot respond in state {status}")

        stamp = cm.now()
        if body.decision == "accept":
            store.db.execute(
                "UPDATE cm_help_requests SET status='accepted', accepted_by=?, updated_at=? WHERE id=?",
                (owner, stamp, req_id),
            )
            cm.notify(
                store,
                row[1],
                owner,
                "help_request",
                f"help-req-accept:{req_id}:{owner}",
                text=f"A volunteer accepted your help request in {row[2]}.",
            )
        else:
            remaining = [v for v in approved if v != owner]
            store.db.execute(
                "UPDATE cm_help_requests SET approved_volunteers=?, updated_at=? WHERE id=?",
                (json.dumps(remaining), stamp, req_id),
            )
        store.db.commit()
        updated = store.db.execute("SELECT * FROM cm_help_requests WHERE id=?", (req_id,)).fetchone()
        return {"help_request": _present_request(store, updated)}


@router.post("/api/community/help-requests/{req_id}/resolve")
def resolve_help_request(req_id: str, request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_volunteers(store)
        row = store.db.execute("SELECT * FROM cm_help_requests WHERE id=?", (req_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Help request not found")
        if row[1] != owner:
            raise HTTPException(403, "Only the requester can mark this help request resolved")
        status = _expire_if_needed(store, row)
        if status != "accepted":
            store.db.commit()
            raise HTTPException(409, "Cannot resolve before a contacted volunteer accepts.")
        stamp = cm.now()
        store.db.execute(
            "UPDATE cm_help_requests SET status='resolved', resolved_at=?, updated_at=? WHERE id=?",
            (stamp, stamp, req_id),
        )
        store.db.commit()
        updated = store.db.execute("SELECT * FROM cm_help_requests WHERE id=?", (req_id,)).fetchone()
        return {"help_request": _present_request(store, updated)}


@router.get("/api/community/help-requests")
def list_help_requests(request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_volunteers(store)
        rows = store.db.execute(
            "SELECT * FROM cm_help_requests ORDER BY created_at DESC"
        ).fetchall()
        dirty = False
        visible = []
        for r in rows:
            new_st = _expire_if_needed(store, r)
            if new_st != r[7]:
                dirty = True
            proposed_ids = {v["owner"] for v in json.loads(r[8] or "[]")}
            approved_ids = set(json.loads(r[9] or "[]"))
            if r[1] == owner or owner in approved_ids or owner in proposed_ids or r[12] == "demo_fixture":
                visible.append(r[0])
        if dirty:
            store.db.commit()
        out = []
        for rid in visible:
            row = store.db.execute("SELECT * FROM cm_help_requests WHERE id=?", (rid,)).fetchone()
            if row:
                out.append(_present_request(store, row))
        return {"help_requests": out}
