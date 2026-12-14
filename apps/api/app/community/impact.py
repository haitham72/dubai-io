"""Event-driven Impact Strip metrics & district validator for Majlis.

Every count on the Impact Strip comes solely from SQL aggregation over
``cm_impact_events``. No number is hand-typed. Seeded rows carry
``provenance='demo_fixture'`` so the UI displays a ``Demo data`` pill.
Honesty counters (``no_answer``, ``post_released``) sit beside wins.
"""
from __future__ import annotations

from uuid import uuid4

from fastapi import APIRouter, HTTPException, Query, Request

from . import store as cm
from .context_profile import DUBAI_AREAS, normalize_area_coarse
from .routes import scope

router = APIRouter(tags=["community-impact"])

METRIC_SPECS: tuple[tuple[str, str, str], ...] = (
    ("answered_with_sources", "Answered with sources", "win"),
    ("question_routed", "Routed", "win"),
    ("post_held", "Held", "win"),
    ("maker_order_confirmed", "Maker orders confirmed", "win"),
    ("no_answer", "No answer", "honesty"),
    ("post_released", "Released", "honesty"),
    ("post_upheld", "Upheld", "honesty"),
)
METRIC_KEYS = frozenset(k for k, _, _ in METRIC_SPECS)

DDL = (
    """CREATE TABLE IF NOT EXISTS cm_impact_events (
        id TEXT PRIMARY KEY,
        metric_key TEXT NOT NULL,
        entity_type TEXT NOT NULL,
        entity_id TEXT NOT NULL,
        actor TEXT NOT NULL,
        summary TEXT NOT NULL DEFAULT '',
        provenance TEXT NOT NULL DEFAULT 'user_supplied',
        created_at TEXT NOT NULL
    )""",
    "CREATE INDEX IF NOT EXISTS cm_impact_events_metric ON cm_impact_events(metric_key, created_at)",
)


def setup_impact(store) -> None:
    if getattr(store, "_impact_ready", False):
        return
    cm.setup(store)
    for stmt in DDL:
        store.db.execute(stmt)
    store.db.commit()
    store._impact_ready = True


def validate_district(raw: str | None) -> str:
    """Validate and return a canonical district from ``DUBAI_AREAS`` (district-only, never street/GPS)."""
    cleaned = (raw or "").strip()
    if not cleaned:
        raise HTTPException(422, "District is required (district-level location only).")
    if any(ch.isdigit() for ch in cleaned):
        raise HTTPException(422, "District-level location only — do not enter street numbers, buildings, or coordinates.")
    canonical = normalize_area_coarse(cleaned)
    if canonical not in DUBAI_AREAS:
        raise HTTPException(422, f"Unsupported district {cleaned!r}. Choose a canonical Dubai district.")
    return canonical


def record_impact_event(
    store,
    *,
    metric_key: str,
    entity_type: str,
    entity_id: str,
    actor: str,
    summary: str = "",
    provenance: str = "user_supplied",
    created_at: str | None = None,
    event_id: str | None = None,
) -> dict:
    if metric_key not in METRIC_KEYS:
        raise ValueError(f"Unsupported metric_key: {metric_key}")
    setup_impact(store)
    eid = event_id or uuid4().hex
    stamp = created_at or cm.now()
    store.db.execute(
        "INSERT OR IGNORE INTO cm_impact_events (id,metric_key,entity_type,entity_id,actor,summary,provenance,created_at) VALUES (?,?,?,?,?,?,?,?)",
        (eid, metric_key, entity_type, entity_id, actor, summary[:300], provenance, stamp),
    )
    return {
        "id": eid,
        "metric_key": metric_key,
        "entity_type": entity_type,
        "entity_id": entity_id,
        "actor": actor,
        "summary": summary[:300],
        "provenance": provenance,
        "as_of": stamp,
    }


@router.get("/api/community/impact/summary")
def impact_summary(request: Request):
    store, _owner = scope(request)
    with store.lock:
        setup_impact(store)
        rows = store.db.execute(
            """
            SELECT metric_key,
                   COUNT(*) AS total_count,
                   SUM(CASE WHEN provenance='demo_fixture' THEN 1 ELSE 0 END) AS demo_count,
                   MAX(created_at) AS latest_at
            FROM cm_impact_events
            GROUP BY metric_key
            """
        ).fetchall()
        by_key = {
            r[0]: {
                "total": int(r[1] or 0),
                "demo": int(r[2] or 0),
                "as_of": r[3] or "",
            }
            for r in rows
        }
        now_stamp = cm.now()
        metrics = []
        for key, label, category in METRIC_SPECS:
            info = by_key.get(key, {"total": 0, "demo": 0, "as_of": ""})
            total = info["total"]
            demo_cnt = info["demo"]
            live_cnt = total - demo_cnt
            has_demo = demo_cnt > 0
            provenance = (
                "demo_fixture"
                if (total > 0 and live_cnt == 0)
                else ("mixed" if has_demo else "user_supplied")
            )
            metrics.append(
                {
                    "key": key,
                    "label": label,
                    "category": category,
                    "count": total,
                    "live_count": live_cnt,
                    "demo_count": demo_cnt,
                    "has_demo_data": has_demo,
                    "provenance": provenance,
                    "as_of": info["as_of"] or now_stamp,
                }
            )
        return {
            "metrics": metrics,
            "as_of": max((m["as_of"] for m in metrics), default=now_stamp),
            "source": "cm_impact_events",
        }


@router.get("/api/community/impact/events")
def impact_events(
    request: Request,
    metric: str = Query(min_length=1, max_length=60),
    limit: int = Query(default=50, ge=1, le=200),
):
    store, _owner = scope(request)
    if metric not in METRIC_KEYS:
        raise HTTPException(422, f"Unknown impact metric: {metric}")
    with store.lock:
        setup_impact(store)
        rows = store.db.execute(
            "SELECT id, metric_key, entity_type, entity_id, actor, summary, provenance, created_at "
            "FROM cm_impact_events WHERE metric_key=? ORDER BY created_at DESC, rowid DESC LIMIT ?",
            (metric, limit),
        ).fetchall()
        events = [
            {
                "id": r[0],
                "metric_key": r[1],
                "entity_type": r[2],
                "entity_id": r[3],
                "actor": r[4],
                "summary": r[5],
                "provenance": r[6],
                "as_of": r[7],
                "created_at": r[7],
            }
            for r in rows
        ]
        return {"metric": metric, "events": events, "count": len(events)}
