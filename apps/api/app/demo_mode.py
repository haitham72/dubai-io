"""Isolated synthetic demo owner (R3.1c).

Demo mode runs the REAL pipelines (Today feed, chat) scoped to a single reserved
synthetic owner. No static branches, no real data:

- ``DEMO_OWNER_ID`` is a fixed UUID that real provisioning can never emit for a
  real user (real ids are the JWT subject UUID, which falls back to ``usr_<uuid>``
  when taken, or ``usr_<uuid>`` for non-UUID subjects). The demo identity link is
  keyed by the reserved ``(DEMO_ISSUER, DEMO_SUBJECT)`` pair, so a JWT login that
  reuses the demo UUID transparently gets a separate ``usr_`` user (tested).
- ``POST /api/demo/session`` mints a normal quest app session bound ONLY to that
  owner and idempotently seeds its bridge memory with synthetic confirmed facts.
  Every downstream owner derivation stays server-side from the session, so the
  demo token can never address another owner.
- Responses flag ``demo: True`` exactly when the verified owner is the demo
  owner (``is_demo_owner``), which is what clients render the ``Demo data`` pill
  from. Nothing else may set that flag.
"""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request

from app.identity.deps import get_identity_service
from app.identity.models import IdentityError
from app.identity.service import IdentityService
from app.memory_bridge.models import ConsentDeniedError, MemoryBridgeError, MemoryBridgeUnavailable

router = APIRouter(tags=["demo-mode"])

DEMO_ISSUER = "dubaiio-demo"
# Fixed UUID subject: IdentityStore provisions user_id == subject for UUID subjects,
# so the demo user_id is stable across processes while remaining unlinkable to any
# real issuer (identity links are keyed by (issuer, subject)).
DEMO_SUBJECT = "0d0e0000-de00-4d00-8000-000000000000"
DEMO_OWNER_ID = DEMO_SUBJECT
DEMO_DISPLAY_NAME = "Amir"
DEMO_DEVICE_LABEL = "Demo mode (synthetic owner)"
DEMO_SESSION_TTL_SECONDS = 21600  # 6h, inside the identity TTL bounds.
DEMO_BRIDGE_LABEL = "Demo (synthetic)"

# Synthetic confirmed seed facts for the demo owner. Clearly invented, Dubai-safe,
# non-sensitive (must pass the bridge pre_write filter), and stable across calls:
# fixed record/fact ids make seeding idempotent.
DEMO_SEED_FACTS: tuple[dict[str, str], ...] = (
    {
        "record_id": "demo:seed:coffee",
        "source": "quest:profile",
        "at": "2026-12-01T08:00:00Z",
        "text": "I love specialty coffee and pour-over brewing.",
        "fact_id": "demo_fact_coffee",
        "fact_text": "Enjoys specialty coffee and pour-over brewing.",
        "subject_path": "food/specialty-coffee",
    },
    {
        "record_id": "demo:seed:games",
        "source": "quest:profile",
        "at": "2026-12-01T08:05:00Z",
        "text": "I track open-world game releases and hardware.",
        "fact_id": "demo_fact_games",
        "fact_text": "Tracks open-world game releases and hardware.",
        "subject_path": "interests/open-world-games",
    },
    {
        "record_id": "demo:seed:tools",
        "source": "quest:profile",
        "at": "2026-12-01T08:10:00Z",
        "text": "I build small AI coding tools in the evening.",
        "fact_id": "demo_fact_coding_tools",
        "fact_text": "Builds small AI coding tools in the evening.",
        "subject_path": "interests/ai-coding-tools",
    },
)


def is_demo_owner(user_id: str | None) -> bool:
    """Return True only for the reserved synthetic demo owner id."""
    return user_id == DEMO_OWNER_ID


def _existing_fact_ids(client: Any, owner: str) -> set[str]:
    """Best-effort set of fact ids already stored for owner (idempotency check)."""
    search_fn = getattr(client, "search_facts", None)
    found: set[str] = set()
    if callable(search_fn):
        try:
            rows = search_fn(owner, "", limit=500) or []
        except MemoryBridgeError:
            return found
        for row in rows:
            if isinstance(row, dict) and row.get("id"):
                found.add(str(row["id"]))
    return found


def ensure_demo_owner_seeded(client: Any, owner: str = DEMO_OWNER_ID) -> dict[str, int]:
    """Idempotently seed synthetic confirmed facts for the demo owner.

    Uses only the TemporalMemoryClient interface (ensure_owner kind="demo" +
    upsert_record_and_enqueue), so it works against both the fake and http
    bridge backends. Raises MemoryBridgeError subclasses on bridge failure.
    """
    client.ensure_owner(owner, label=DEMO_BRIDGE_LABEL, kind="demo", display_name=DEMO_DISPLAY_NAME)
    existing = _existing_fact_ids(client, owner)
    seeded = 0
    skipped = 0
    for seed in DEMO_SEED_FACTS:
        if seed["fact_id"] in existing:
            skipped += 1
            continue
        client.upsert_record_and_enqueue(
            owner,
            record_id=seed["record_id"],
            source=seed["source"],
            at=seed["at"],
            author=owner,
            text=seed["text"],
            enqueue="none",
            direct_fact={
                "id": seed["fact_id"],
                "text": seed["fact_text"],
                "subject_path": seed["subject_path"],
                "valid_from": seed["at"],
                "provenance": "demo_fixture",
                "status": "active",
                "evidence": [seed["record_id"]],
            },
        )
        seeded += 1
    return {"seeded": seeded, "skipped": skipped}


def _http_from_bridge_error(exc: MemoryBridgeError) -> HTTPException:
    return HTTPException(status_code=exc.status_code, detail={"code": exc.code, "message": str(exc)})


@router.post("/api/demo/session")
def create_demo_session(
    request: Request,
    service: IdentityService = Depends(get_identity_service),
) -> dict[str, Any]:
    """Mint a quest session bound ONLY to the synthetic demo owner (fixed id).

    Takes no owner input: the response user_id is always DEMO_OWNER_ID. Seeds the
    demo owner's bridge memory first so the first feed/chat call already runs the
    real pipeline; on bridge failure no session is minted (honest 503, retryable).
    """
    # Local import: chat_memory imports is_demo_owner from this module, so a
    # module-level import of get_bridge_client would be circular.
    from app.chat_memory import get_bridge_client

    client = get_bridge_client(request)
    user, _created = service.store.get_or_create_user_for_identity(
        issuer=DEMO_ISSUER,
        subject=DEMO_SUBJECT,
        display_name=DEMO_DISPLAY_NAME,
    )
    if user["status"] != "active":
        raise HTTPException(
            status_code=403,
            detail={"code": "user_inactive", "message": "Demo owner is not active"},
        )
    if user["user_id"] != DEMO_OWNER_ID:
        # Fail closed: the demo identity link must always resolve the fixed id.
        # Never mint a "demo" session for any other user.
        raise HTTPException(
            status_code=500,
            detail={"code": "demo_owner_mismatch", "message": "Demo owner invariant broken"},
        )
    try:
        seed_counts = ensure_demo_owner_seeded(client, user["user_id"])
    except MemoryBridgeUnavailable as exc:
        raise HTTPException(status_code=503, detail={"code": exc.code, "message": str(exc)}) from exc
    except ConsentDeniedError as exc:
        raise _http_from_bridge_error(exc) from exc
    except MemoryBridgeError as exc:
        raise _http_from_bridge_error(exc) from exc
    try:
        session_out = service.issue_user_session(
            user["user_id"],
            app_id="quest",
            ttl_seconds=DEMO_SESSION_TTL_SECONDS,
            device_label=DEMO_DEVICE_LABEL,
        )
    except IdentityError as exc:
        raise HTTPException(
            status_code=exc.status_code,
            detail={"code": exc.code, "message": exc.message},
        ) from exc
    return {
        "demo": True,
        "user_id": session_out.user_id,
        "session_id": session_out.session_id,
        "session_token": session_out.session_token,
        "app_id": session_out.app_id,
        "capabilities": list(session_out.capabilities),
        "display_name": session_out.display_name,
        "expires_at": session_out.expires_at,
        "seeded": seed_counts["seeded"],
        "skipped": seed_counts["skipped"],
    }
