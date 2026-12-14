"""Deterministic Majlis January Demo Seed (namespace: majlis-jan-demo-v1).

Seeds synthetic residents, groups, published resident answers, held posts
(scam + innocuous false positive with appeal), one maker shop + pending order,
opt-in volunteers + one open help request, and event-backed Impact Strip &
Helper Record rows so jobs 1, 2, 3, and 5 have content on cold start.

Every seeded row uses ``provenance='demo_fixture'`` and IDs prefixed with
``majlis-jan-demo-v1:`` so ``reset_majlis_seed`` only removes demo data.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
import json
from typing import Any

from . import helpers, impact, makers, moderation, store as cm, volunteers

NAMESPACE = "majlis-jan-demo-v1"
PROVENANCE = "demo_fixture"
DXB = timezone(timedelta(hours=4))

ACTORS: tuple[dict[str, Any], ...] = (
    {
        "id": "newcomer",
        "handle": "marina_newcomer_demo",
        "display_name": "Layla (Demo)",
        "bio": "Moved to Dubai Marina this week — demo resident.",
        "area": "Dubai Marina",
        "interests": ["clinics", "walking", "bakery"],
        "languages": ["English", "Arabic"],
        "weekly_need": "Find a family doctor and weekend walking group",
    },
    {
        "id": "mod",
        "handle": "marina_mod_demo",
        "display_name": "Tariq (Demo Moderator)",
        "bio": "Community moderator in Dubai Marina — demo account.",
        "area": "Dubai Marina",
        "interests": ["safety", "neighbours"],
        "languages": ["English", "Arabic"],
        "weekly_need": "Keep neighbourhood groups helpful and safe",
    },
    {
        "id": "helper1",
        "handle": "marina_helper_demo",
        "display_name": "Huda (Demo)",
        "bio": "Long-time Dubai Marina resident — demo account.",
        "area": "Dubai Marina",
        "interests": ["clinics", "families", "schools"],
        "languages": ["English", "Arabic"],
        "weekly_need": "Answer newcomer questions",
    },
    {
        "id": "helper2",
        "handle": "jlt_helper_demo",
        "display_name": "Samir (Demo)",
        "bio": "JLT neighbour and volunteer driver — demo account.",
        "area": "JLT",
        "interests": ["moving", "clinics", "transit"],
        "languages": ["English", "Hindi"],
        "weekly_need": "Help newcomers settle in JLT and Marina",
    },
    {
        "id": "maker",
        "handle": "nadia_baker_demo",
        "display_name": "Nadia (Demo Baker)",
        "bio": "Home baker in Dubai Marina — demo account.",
        "area": "Dubai Marina",
        "interests": ["baking", "local-makers"],
        "languages": ["English", "Arabic"],
        "weekly_need": "Share weekend loaves with neighbours",
    },
    {
        "id": "vol1",
        "handle": "marina_vol_demo",
        "display_name": "Faisal (Demo Volunteer)",
        "bio": "Weekend moving helper in Dubai Marina — demo account.",
        "area": "Dubai Marina",
        "interests": ["moving", "handyman"],
        "languages": ["English", "Urdu"],
        "weekly_need": "On-call for weekend moving help",
    },
)

GROUPS: tuple[dict[str, str], ...] = (
    {
        "key": "marina-neighbours",
        "name": "Dubai Marina Neighbours (Demo)",
        "handle": "demo-marina-neighbours",
        "description": "Local tips, clinics, parks, and neighbour advice in Dubai Marina (Demo data).",
        "owner": "mod",
    },
    {
        "key": "marina-newcomers",
        "name": "New in Dubai Marina & JLT (Demo)",
        "handle": "demo-marina-newcomers",
        "description": "First-week newcomer questions answered by neighbours (Demo data).",
        "owner": "helper1",
    },
    {
        "key": "local-makers",
        "name": "Local Makers Showcase (Demo)",
        "handle": "demo-local-makers",
        "description": "Fixed-price neighbourhood bakers and handmade makers (Demo data).",
        "owner": "maker",
    },
)

PUBLISHED_POSTS: tuple[dict[str, str], ...] = (
    {
        "key": "doc-1",
        "actor": "helper1",
        "group": "marina-neighbours",
        "flair": "Recommendation",
        "text": "For a family doctor near Dubai Marina, Marina Walk Family Clinic near the tram stop takes same-day bookings and has both English and Arabic GPs.",
    },
    {
        "key": "doc-2",
        "actor": "helper2",
        "group": "marina-newcomers",
        "flair": "Recommendation",
        "text": "Our family doctor near Dubai Marina is JLT Lakefront Medical Clinic — five minutes across the pedestrian bridge from Marina Mall.",
    },
    {
        "key": "walk-1",
        "actor": "helper1",
        "group": "marina-neighbours",
        "flair": "Event",
        "text": "Saturday morning stroller-friendly promenade walk starts at 8:00 AM near Marina Walk Gate 3 (Demo data).",
    },
    {
        "key": "move-1",
        "actor": "vol1",
        "group": "marina-newcomers",
        "flair": "Question",
        "text": "Reminder for newcomers moving into Dubai Marina or JLT: book building move-in permits with security two days ahead.",
    },
    {
        "key": "bake-1",
        "actor": "maker",
        "group": "local-makers",
        "flair": "Recommendation",
        "text": "Fresh Date & Cardamom Loaves baking Saturday morning in Dubai Marina — fixed prices on Nadia's Marina Bakehouse shop page.",
    },
)

HELD_POSTS: tuple[dict[str, str], ...] = (
    {
        "key": "held-scam",
        "event_key": "mod-scam",
        "actor": "helper2",
        "group": "marina-neighbours",
        "rule_name": "scam_pattern",
        "reason": "Held for moderator review: matches an advance-payment or wire transfer pattern.",
        "text": "Guaranteed profit! Send an advance payment via wire transfer before viewing this Marina apartment.",
        "appeal_text": "",
    },
    {
        "key": "held-innocent",
        "event_key": "mod-innocent",
        "actor": "newcomer",
        "group": "marina-newcomers",
        "rule_name": "scam_pattern",
        "reason": "Held for moderator review: mentions 'advance payment before viewing'; model drafted explanation only.",
        "text": "Newcomer safety question: is it normal if an agent asks for an advance payment before viewing a flat in Dubai Marina?",
        "appeal_text": "I am asking neighbours how to avoid rental scams — I am not requesting or offering any payment.",
    },
)


def ns_id(suffix: str) -> str:
    return f"{NAMESPACE}:{suffix}"


def _stamp(days_ago: int = 0, hour: int = 10) -> str:
    base = datetime.now(timezone.utc) - timedelta(days=days_ago)
    return base.replace(hour=hour, minute=0, second=0, microsecond=0).isoformat(timespec="seconds")


def _future_stamp(days_ahead: int) -> str:
    dt = datetime.now(timezone.utc) + timedelta(days=days_ahead)
    return dt.replace(minute=0, second=0, microsecond=0).isoformat(timespec="seconds")


def _ensure_tables(store) -> None:
    cm.setup(store)
    moderation.setup_mod(store)
    impact.setup_impact(store)
    helpers.setup_helpers(store)
    makers.setup_makers(store)
    volunteers.setup_volunteers(store)


def apply_majlis_seed(store) -> dict[str, Any]:
    """Idempotently seed all Majlis January synthetic demo objects."""
    with store.lock:
        _ensure_tables(store)
        stamp = _stamp(days_ago=2, hour=9)
        recent = _stamp(days_ago=0, hour=11)

        # 1. Synthetic residents (all 18+, demo_fixture)
        for a in ACTORS:
            oid = ns_id(a["id"])
            store.db.execute(
                "INSERT OR IGNORE INTO cm_profiles (owner,handle,display_name,bio,area,interests,languages,weekly_need,age_band,privacy,provenance,created_at,updated_at) "
                "VALUES (?,?,?,?,?,?,?,?,'18+','public',?,?,?)",
                (
                    oid,
                    a["handle"],
                    a["display_name"],
                    a["bio"],
                    a["area"],
                    json.dumps(a["interests"]),
                    json.dumps(a["languages"]),
                    a["weekly_need"],
                    PROVENANCE,
                    stamp,
                    recent,
                ),
            )

        moderation.grant_moderator(store, ns_id("mod"), granted_by="demo_seed")

        # 2. Groups + memberships
        for g in GROUPS:
            gid = ns_id(f"grp-{g['key']}")
            g_owner = ns_id(g["owner"])
            store.db.execute(
                "INSERT OR IGNORE INTO cm_groups (id,name,handle,description,visibility,owner,provenance,created_at) "
                "VALUES (?,?,?,?,'public',?,?,?)",
                (gid, g["name"], g["handle"], g["description"], g_owner, PROVENANCE, stamp),
            )
            store.db.execute(
                "INSERT OR IGNORE INTO cm_group_members (group_id,owner,role,status,invited_by,created_at) VALUES (?,?,'owner','active',NULL,?)",
                (gid, g_owner, stamp),
            )
            for a in ACTORS:
                if a["id"] != g["owner"]:
                    store.db.execute(
                        "INSERT OR IGNORE INTO cm_group_members (group_id,owner,role,status,invited_by,created_at) VALUES (?,?,'member','active',NULL,?)",
                        (gid, ns_id(a["id"]), stamp),
                    )

        # 3. Published resident posts
        for idx, p in enumerate(PUBLISHED_POSTS):
            pid = ns_id(f"post-{p['key']}")
            p_owner = ns_id(p["actor"])
            gid = ns_id(f"grp-{p['group']}")
            ts = _stamp(days_ago=1, hour=9 + idx)
            store.db.execute(
                "INSERT OR IGNORE INTO cm_posts (id,owner,group_id,text,revision,pinned,deleted,provenance,created_at,updated_at,flair,repost_of_id,publish_state) "
                "VALUES (?,?,?,?,1,0,0,?,?,?,?,NULL,'published')",
                (pid, p_owner, gid, p["text"], PROVENANCE, ts, ts, p["flair"]),
            )
            store.db.execute(
                "INSERT OR IGNORE INTO cm_post_revisions (post_id,revision,text,created_at) VALUES (?,1,?,?)",
                (pid, p["text"], ts),
            )

        # 4. Held posts in moderator review queue (1 scam + 1 innocuous false positive with appeal)
        for idx, hp in enumerate(HELD_POSTS):
            pid = ns_id(f"post-{hp['key']}")
            ev_id = ns_id(hp["event_key"])
            h_owner = ns_id(hp["actor"])
            gid = ns_id(f"grp-{hp['group']}")
            ts = _stamp(days_ago=0, hour=8 + idx)
            store.db.execute(
                "INSERT OR IGNORE INTO cm_posts (id,owner,group_id,text,revision,pinned,deleted,provenance,created_at,updated_at,flair,repost_of_id,publish_state) "
                "VALUES (?,?,?,?,1,0,0,?,?,?,'Question',NULL,'held')",
                (pid, h_owner, gid, hp["text"], PROVENANCE, ts, ts),
            )
            existing_ev = store.db.execute(
                "SELECT id FROM cm_moderation_events WHERE id=?", (ev_id,)
            ).fetchone()
            if not existing_ev:
                moderation.record_prepublish_hold(
                    store,
                    post_id=pid,
                    owner=h_owner,
                    group_id=gid,
                    rule_name=hp["rule_name"],
                    reason=hp["reason"],
                    provenance=PROVENANCE,
                    appeal_text=hp["appeal_text"],
                    event_id=ev_id,
                )

        # 5. One Maker Shop + items + one pending order (never Paid)
        shop_id = ns_id("shop-bakehouse")
        maker_owner = ns_id("maker")
        buyer_owner = ns_id("newcomer")
        store.db.execute(
            "INSERT OR IGNORE INTO cm_maker_shops (id,owner,name,district,description,template_id,photo_url,campaign_posts_json,licence_confirmed,licence_confirmed_at,status,provenance,created_at,updated_at) "
            "VALUES (?,?,?,?,?,?,?, ?,1,?,'live',?,?,?)",
            (
                shop_id,
                maker_owner,
                "Nadia's Marina Bakehouse (Demo)",
                "Dubai Marina",
                "Small-batch weekend loaves and baklava baked by Nadia in Dubai Marina (Demo data).",
                "home_maker_v1",
                "/demo/scenes/bakehouse.jpg",
                json.dumps(
                    [
                        {
                            "template_id": "home_maker_v1",
                            "photo_url": "/demo/scenes/bakehouse.jpg",
                            "caption": "Nadia's Marina Bakehouse (Demo) — Date & Cardamom Loaf AED 45.00, Pistachio Baklava Box AED 65.00.",
                        }
                    ]
                ),
                stamp,
                PROVENANCE,
                stamp,
                recent,
            ),
        )
        item1_id = ns_id("item-loaf")
        item2_id = ns_id("item-baklava")
        for iid, title, price, unit in (
            (item1_id, "Date & Cardamom Loaf", 45.0, "loaf"),
            (item2_id, "Pistachio Baklava Box", 65.0, "box"),
        ):
            store.db.execute(
                "INSERT OR IGNORE INTO cm_maker_items (id,shop_id,title,price_aed,unit_label,available,provenance,created_at) "
                "VALUES (?,?,?,?,?,1,?,?)",
                (iid, shop_id, title, price, unit, PROVENANCE, stamp),
            )
        order_id = ns_id("order-01")
        store.db.execute(
            "INSERT OR IGNORE INTO cm_maker_orders (id,shop_id,buyer_owner,maker_owner,items_json,total_aed,note,status,decline_reason,confirmed_by,decided_at,provenance,created_at,updated_at) "
            "VALUES (?,?,?,?,?,?,?,'order_requested','',NULL,NULL,?,?,?)",
            (
                order_id,
                shop_id,
                buyer_owner,
                maker_owner,
                json.dumps(
                    [
                        {
                            "item_id": item1_id,
                            "title": "Date & Cardamom Loaf",
                            "quantity": 1,
                            "unit_price_aed": 45.0,
                            "subtotal_aed": 45.0,
                        }
                    ]
                ),
                45.0,
                "Saturday 4pm Marina pickup",
                PROVENANCE,
                recent,
                recent,
            ),
        )

        # 6. Opt-in Volunteers & one open Help Request
        for vid, dist, skills in (
            ("vol1", "Dubai Marina", ["moving", "handyman"]),
            ("helper2", "JLT", ["moving", "driving"]),
        ):
            store.db.execute(
                "INSERT OR IGNORE INTO cm_volunteers (owner,district,skills,available,provenance,updated_at) VALUES (?,?,?,1,?,?)",
                (ns_id(vid), dist, json.dumps(skills), PROVENANCE, recent),
            )
        help_id = ns_id("help-01")
        proposed_json = json.dumps(
            [
                {
                    "owner": ns_id("vol1"),
                    "handle": "marina_vol_demo",
                    "district": "Dubai Marina",
                    "skills": ["moving", "handyman"],
                    "matched_skills": ["moving"],
                    "provenance": PROVENANCE,
                    "as_of": recent,
                }
            ]
        )
        store.db.execute(
            "INSERT OR IGNORE INTO cm_help_requests (id,requester_owner,district,need_text,skills,needed_by,expires_at,status,proposed_volunteers,approved_volunteers,accepted_by,resolved_at,provenance,created_at,updated_at) "
            "VALUES (?,?,'Dubai Marina','Help carrying two book boxes up to flat 4 (Demo)', ?,?,?, 'proposed', ?, '[]', NULL, NULL, ?, ?, ?)",
            (
                help_id,
                buyer_owner,
                json.dumps(["moving"]),
                _future_stamp(3),
                _future_stamp(7),
                proposed_json,
                PROVENANCE,
                recent,
                recent,
            ),
        )

        # 7. Event-backed Impact Strip & Helper Record demo rows
        demo_events = (
            ("imp-ans-1", "answered_with_sources", "post", ns_id("post-doc-1"), buyer_owner, "Newcomer family doctor question answered from 2 resident posts"),
            ("imp-route-1", "question_routed", "post", ns_id("post-move-1"), buyer_owner, "Question routed to New in Dubai Marina & JLT (Demo)"),
            ("imp-noans-1", "no_answer", "post", ns_id("post-move-1"), buyer_owner, "No prior source for building move-in permit question; posted openly"),
            ("imp-rel-1", "post_released", "post", ns_id("post-walk-1"), ns_id("mod"), "Moderator released Saturday walk announcement live"),
            ("imp-maker-1", "maker_order_confirmed", "maker_order", order_id, maker_owner, "Maker confirmed Baklava sample request (offline handover)"),
        )
        for suffix, mkey, etype, eid, actor, summary in demo_events:
            impact.record_impact_event(
                store,
                metric_key=mkey,
                entity_type=etype,
                entity_id=eid,
                actor=actor,
                summary=summary,
                provenance=PROVENANCE,
                created_at=recent,
                event_id=ns_id(suffix),
            )

        helpers.record_citation(
            store,
            helper_owner=ns_id("helper1"),
            source_post_id=ns_id("post-doc-1"),
            question_id=ns_id("post-move-1"),
            provenance=PROVENANCE,
            created_at=recent,
            citation_id=ns_id("cit-1"),
        )
        helpers.record_citation(
            store,
            helper_owner=ns_id("helper2"),
            source_post_id=ns_id("post-doc-2"),
            question_id=ns_id("post-move-1"),
            provenance=PROVENANCE,
            created_at=recent,
            citation_id=ns_id("cit-2"),
        )
        store.db.execute(
            "INSERT OR IGNORE INTO cm_helper_thanks (id,from_owner,to_owner,post_id,note,provenance,created_at) VALUES (?,?,?,?,?,?,?)",
            (ns_id("thx-1"), buyer_owner, ns_id("helper1"), ns_id("post-doc-1"), "Thank you for the Marina Walk clinic tip!", PROVENANCE, recent),
        )
        store.db.execute(
            "INSERT OR IGNORE INTO cm_question_resolutions (id,question_post_id,helper_owner,resolved_by,provenance,created_at) VALUES (?,?,?,?,?,?)",
            (ns_id("res-1"), ns_id("post-move-1"), ns_id("helper1"), buyer_owner, PROVENANCE, recent),
        )

        store.db.commit()
        return {"namespace": NAMESPACE, "provenance": PROVENANCE, "verify": verify_majlis_seed(store)}


def verify_majlis_seed(store) -> dict[str, Any]:
    """Verify seeded row counts and Demo data provenance."""
    _ensure_tables(store)
    ns = f"{NAMESPACE}:%"
    profiles = store.db.execute("SELECT COUNT(*) FROM cm_profiles WHERE owner LIKE ?", (ns,)).fetchone()[0]
    groups = store.db.execute("SELECT COUNT(*) FROM cm_groups WHERE id LIKE ?", (ns,)).fetchone()[0]
    published_posts = store.db.execute(
        "SELECT COUNT(*) FROM cm_posts WHERE id LIKE ? AND publish_state='published'", (ns,)
    ).fetchone()[0]
    held_posts = store.db.execute(
        "SELECT COUNT(*) FROM cm_posts WHERE id LIKE ? AND publish_state='held'", (ns,)
    ).fetchone()[0]
    held_with_appeal = store.db.execute(
        "SELECT COUNT(*) FROM cm_moderation_events WHERE id LIKE ? AND status='held' AND appeal_text <> ''",
        (ns,),
    ).fetchone()[0]
    shops = store.db.execute("SELECT COUNT(*) FROM cm_maker_shops WHERE id LIKE ? AND status='live'", (ns,)).fetchone()[0]
    orders = store.db.execute("SELECT COUNT(*) FROM cm_maker_orders WHERE id LIKE ? AND status='order_requested'", (ns,)).fetchone()[0]
    paid_orders = store.db.execute("SELECT COUNT(*) FROM cm_maker_orders WHERE id LIKE ? AND lower(status) IN ('paid','delivered')", (ns,)).fetchone()[0]
    volunteers_cnt = store.db.execute("SELECT COUNT(*) FROM cm_volunteers WHERE owner LIKE ?", (ns,)).fetchone()[0]
    help_reqs = store.db.execute("SELECT COUNT(*) FROM cm_help_requests WHERE id LIKE ?", (ns,)).fetchone()[0]
    impact_events = store.db.execute("SELECT COUNT(*) FROM cm_impact_events WHERE provenance=?", (PROVENANCE,)).fetchone()[0]
    non_demo_posts = store.db.execute(
        "SELECT COUNT(*) FROM cm_posts WHERE id LIKE ? AND provenance <> ?", (ns, PROVENANCE)
    ).fetchone()[0]

    checks = {
        "profiles": profiles == len(ACTORS),
        "groups": groups == len(GROUPS),
        "published_posts": published_posts >= 5,
        "held_posts": held_posts == 2,
        "held_with_appeal": held_with_appeal >= 1,
        "live_maker_shop": shops == 1,
        "order_requested": orders == 1,
        "zero_paid_orders": paid_orders == 0,
        "volunteers": volunteers_cnt == 2,
        "help_requests": help_reqs == 1,
        "impact_events": impact_events >= 5,
        "all_demo_provenance": non_demo_posts == 0,
    }
    return {
        "ok": all(checks.values()),
        "checks": checks,
        "measured": {
            "profiles": profiles,
            "groups": groups,
            "published_posts": published_posts,
            "held_posts": held_posts,
            "held_with_appeal": held_with_appeal,
            "live_maker_shops": shops,
            "order_requested": orders,
            "volunteers": volunteers_cnt,
            "help_requests": help_reqs,
            "impact_events": impact_events,
        },
    }


def reset_majlis_seed(store) -> dict[str, int]:
    """Delete ONLY rows belonging to namespace ``majlis-jan-demo-v1``."""
    with store.lock:
        _ensure_tables(store)
        ns = f"{NAMESPACE}:%"
        deleted: dict[str, int] = {}
        queries = (
            ("cm_question_resolutions", "DELETE FROM cm_question_resolutions WHERE id LIKE ?", (ns,)),
            ("cm_helper_thanks", "DELETE FROM cm_helper_thanks WHERE id LIKE ?", (ns,)),
            ("cm_helper_citations", "DELETE FROM cm_helper_citations WHERE id LIKE ?", (ns,)),
            ("cm_impact_events", "DELETE FROM cm_impact_events WHERE id LIKE ?", (ns,)),
            ("cm_help_requests", "DELETE FROM cm_help_requests WHERE id LIKE ?", (ns,)),
            ("cm_volunteers", "DELETE FROM cm_volunteers WHERE owner LIKE ?", (ns,)),
            ("cm_maker_orders", "DELETE FROM cm_maker_orders WHERE id LIKE ?", (ns,)),
            ("cm_maker_items", "DELETE FROM cm_maker_items WHERE id LIKE ?", (ns,)),
            ("cm_maker_shops", "DELETE FROM cm_maker_shops WHERE id LIKE ?", (ns,)),
            ("cm_moderation_events", "DELETE FROM cm_moderation_events WHERE id LIKE ?", (ns,)),
            ("cm_moderators", "DELETE FROM cm_moderators WHERE owner LIKE ?", (ns,)),
            ("cm_post_revisions", "DELETE FROM cm_post_revisions WHERE post_id LIKE ?", (ns,)),
            ("cm_posts", "DELETE FROM cm_posts WHERE id LIKE ?", (ns,)),
            ("cm_group_members", "DELETE FROM cm_group_members WHERE group_id LIKE ?", (ns,)),
            ("cm_groups", "DELETE FROM cm_groups WHERE id LIKE ?", (ns,)),
            ("cm_profiles", "DELETE FROM cm_profiles WHERE owner LIKE ?", (ns,)),
        )
        for name, sql, params in queries:
            cur = store.db.execute(sql, params)
            deleted[name] = cur.rowcount if cur.rowcount is not None else 0
        store.db.commit()
        return deleted
