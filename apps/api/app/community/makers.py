"""Stretch 4(c): Thin Maker Shop & Order Inbox (Job 5).

Rules:
  - One template (``home_maker_v1``) with maker's own photos only (no AI images, D7).
  - Fixed prices only (no bidding, quotes, or negotiation).
  - Shop stays ``licence_pending`` until the maker explicitly taps confirm
    (badge: ``Maker tapped confirm``). Never invents licence names or claims
    government verification.
  - No payment states: nothing ever shows ``Paid``, ``Delivered``, or ``Refunded``.
  - ``confirmed_by_maker`` is set only by the maker's confirm tap and writes one
    ``maker_order_confirmed`` event to ``cm_impact_events``.
"""
from __future__ import annotations

import json
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, ConfigDict, Field, field_validator

from . import impact, store as cm
from .routes import profile_by_owner, scope

router = APIRouter(tags=["community-makers"])

MAKER_TEMPLATES: dict[str, dict] = {
    "home_maker_v1": {
        "id": "home_maker_v1",
        "name": "Neighbourhood Maker Showcase",
        "slots": ["hero_photo", "headline", "fixed_price_list", "pickup_district"],
    }
}
LICENCE_BADGE_CONFIRMED = "Maker tapped confirm"
FORBIDDEN_ORDER_STATES = frozenset({"paid", "delivered", "refunded", "payment_confirmed"})

DDL = (
    """CREATE TABLE IF NOT EXISTS cm_maker_shops (
        id TEXT PRIMARY KEY,
        owner TEXT NOT NULL,
        name TEXT NOT NULL,
        district TEXT NOT NULL,
        description TEXT NOT NULL DEFAULT '',
        template_id TEXT NOT NULL,
        photo_url TEXT NOT NULL DEFAULT '',
        campaign_posts_json TEXT NOT NULL DEFAULT '[]',
        licence_confirmed INTEGER NOT NULL DEFAULT 0,
        licence_confirmed_at TEXT,
        status TEXT NOT NULL DEFAULT 'licence_pending',
        provenance TEXT NOT NULL DEFAULT 'user_supplied',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )""",
    """CREATE TABLE IF NOT EXISTS cm_maker_items (
        id TEXT PRIMARY KEY,
        shop_id TEXT NOT NULL,
        title TEXT NOT NULL,
        price_aed REAL NOT NULL,
        unit_label TEXT NOT NULL DEFAULT 'item',
        available INTEGER NOT NULL DEFAULT 1,
        provenance TEXT NOT NULL DEFAULT 'user_supplied',
        created_at TEXT NOT NULL
    )""",
    "CREATE INDEX IF NOT EXISTS cm_maker_items_shop ON cm_maker_items(shop_id)",
    """CREATE TABLE IF NOT EXISTS cm_maker_orders (
        id TEXT PRIMARY KEY,
        shop_id TEXT NOT NULL,
        buyer_owner TEXT NOT NULL,
        maker_owner TEXT NOT NULL,
        items_json TEXT NOT NULL,
        total_aed REAL NOT NULL,
        note TEXT NOT NULL DEFAULT '',
        status TEXT NOT NULL DEFAULT 'order_requested',
        decline_reason TEXT NOT NULL DEFAULT '',
        confirmed_by TEXT,
        decided_at TEXT,
        provenance TEXT NOT NULL DEFAULT 'user_supplied',
        created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL
    )""",
    "CREATE INDEX IF NOT EXISTS cm_maker_orders_maker ON cm_maker_orders(maker_owner, created_at)",
    "CREATE INDEX IF NOT EXISTS cm_maker_orders_buyer ON cm_maker_orders(buyer_owner, created_at)",
)


def setup_makers(store) -> None:
    if getattr(store, "_makers_ready", False):
        return
    cm.setup(store)
    impact.setup_impact(store)
    for stmt in DDL:
        store.db.execute(stmt)
    store.db.commit()
    store._makers_ready = True


def _present_shop(store, row) -> dict:
    (
        sid,
        owner,
        name,
        district,
        desc,
        template_id,
        photo_url,
        campaign_json,
        lic_ok,
        lic_at,
        status,
        prov,
        created_at,
        updated_at,
    ) = row
    items = store.db.execute(
        "SELECT id, title, price_aed, unit_label, available, provenance, created_at "
        "FROM cm_maker_items WHERE shop_id=? ORDER BY rowid ASC",
        (sid,),
    ).fetchall()
    prof = profile_by_owner(store, owner)
    return {
        "id": sid,
        "owner": owner,
        "maker_handle": prof[1] if prof else owner,
        "name": name,
        "district": district,
        "description": desc,
        "template_id": template_id,
        "photo_url": photo_url,
        "campaign_posts": json.loads(campaign_json or "[]"),
        "licence_confirmed": bool(lic_ok),
        "licence_confirmed_at": lic_at,
        "licence_badge": LICENCE_BADGE_CONFIRMED if lic_ok else "Licence confirmation pending",
        "status": status,
        "provenance": prov,
        "as_of": updated_at,
        "created_at": created_at,
        "items": [
            {
                "id": it[0],
                "title": it[1],
                "price_aed": round(float(it[2]), 2),
                "unit_label": it[3],
                "available": bool(it[4]),
                "provenance": it[5],
            }
            for it in items
        ],
    }


def _present_order(store, row) -> dict:
    (
        oid,
        shop_id,
        buyer,
        maker,
        items_json,
        total_aed,
        note,
        status,
        decline_reason,
        confirmed_by,
        decided_at,
        prov,
        created_at,
        updated_at,
    ) = row
    shop = store.db.execute("SELECT name, district FROM cm_maker_shops WHERE id=?", (shop_id,)).fetchone()
    bprof = profile_by_owner(store, buyer)
    mprof = profile_by_owner(store, maker)
    return {
        "id": oid,
        "shop_id": shop_id,
        "shop_name": shop[0] if shop else shop_id,
        "district": shop[1] if shop else "",
        "buyer_owner": buyer,
        "buyer_handle": bprof[1] if bprof else buyer,
        "maker_owner": maker,
        "maker_handle": mprof[1] if mprof else maker,
        "items": json.loads(items_json or "[]"),
        "total_aed": round(float(total_aed), 2),
        "note": note,
        "status": status,
        "decline_reason": decline_reason,
        "confirmed_by": confirmed_by,
        "decided_at": decided_at,
        "payment_status": None,
        "status_note": (
            "Confirmed by maker — payment and handover happen outside Majlis."
            if status == "confirmed_by_maker"
            else ("Not accepted" if status == "declined" else "Order requested — waiting for maker confirm")
        ),
        "provenance": prov,
        "as_of": updated_at,
        "created_at": created_at,
    }


# ---------------------------------------------------------------- models
class MakerItemIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=120)
    price_aed: float = Field(gt=0, le=50000)
    unit_label: str = Field(default="item", min_length=1, max_length=40)


class MakerShopIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=2, max_length=120)
    district: str = Field(min_length=2, max_length=80)
    description: str = Field(default="", max_length=500)
    template_id: str = Field(default="home_maker_v1", max_length=60)
    photo_url: str = Field(default="/demo/scenes/bakehouse.jpg", min_length=1, max_length=400)
    items: list[MakerItemIn] = Field(min_length=1, max_length=12)


class ConfirmLicenceIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    confirmed: bool


class OrderLineIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    item_id: str = Field(min_length=1, max_length=100)
    quantity: int = Field(ge=1, le=50)


class CreateOrderIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    items: list[OrderLineIn] = Field(min_length=1, max_length=20)
    note: str = Field(default="", max_length=300)
    approved: bool = False
    approved_total_aed: float = Field(gt=0)


class OrderDecisionIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    decision: str = Field(min_length=1, max_length=40)
    reason: str = Field(default="", max_length=300)

    @field_validator("decision")
    @classmethod
    def _decision(cls, v: str) -> str:
        clean = v.strip().lower()
        if clean in FORBIDDEN_ORDER_STATES:
            raise ValueError("Payment or delivery states are not permitted.")
        if clean not in ("confirm", "decline"):
            raise ValueError("decision must be 'confirm' or 'decline'")
        return clean


# ---------------------------------------------------------------- endpoints
@router.post("/api/community/makers/shops")
def create_maker_shop(body: MakerShopIn, request: Request):
    store, owner = scope(request)
    district = impact.validate_district(body.district)
    if body.template_id not in MAKER_TEMPLATES:
        raise HTTPException(422, "Only template 'home_maker_v1' is supported.")
    photo_url = body.photo_url.strip()
    if photo_url.startswith("data:") or "higgsfield" in photo_url.lower():
        raise HTTPException(422, "Use the maker's own local photo path.")

    with store.lock:
        setup_makers(store)
        sid = uuid4().hex
        stamp = cm.now()
        menu_line = ", ".join(
            f"{it.title.strip()} (AED {it.price_aed:.2f})" for it in body.items[:3]
        )
        campaign_posts = [
            {
                "template_id": body.template_id,
                "photo_url": photo_url,
                "caption": f"{body.name.strip()} in {district} — fixed prices: {menu_line}.",
            }
        ]
        store.db.execute(
            "INSERT INTO cm_maker_shops (id,owner,name,district,description,template_id,photo_url,campaign_posts_json,licence_confirmed,licence_confirmed_at,status,provenance,created_at,updated_at) "
            "VALUES (?,?,?,?,?,?,?,?,0,NULL,'licence_pending','user_supplied',?,?)",
            (
                sid,
                owner,
                body.name.strip(),
                district,
                body.description.strip(),
                body.template_id,
                photo_url,
                json.dumps(campaign_posts),
                stamp,
                stamp,
            ),
        )
        for it in body.items:
            iid = uuid4().hex
            store.db.execute(
                "INSERT INTO cm_maker_items (id,shop_id,title,price_aed,unit_label,available,provenance,created_at) "
                "VALUES (?,?,?,?,?,1,'user_supplied',?)",
                (iid, sid, it.title.strip(), round(float(it.price_aed), 2), it.unit_label.strip(), stamp),
            )
        store.db.commit()
        row = store.db.execute("SELECT * FROM cm_maker_shops WHERE id=?", (sid,)).fetchone()
        return {"shop": _present_shop(store, row)}


@router.post("/api/community/makers/shops/{shop_id}/confirm-licence")
def confirm_shop_licence(shop_id: str, body: ConfirmLicenceIn, request: Request):
    store, owner = scope(request)
    if not body.confirmed:
        raise HTTPException(400, "Maker must explicitly tap confirm to go live.")
    with store.lock:
        setup_makers(store)
        row = store.db.execute("SELECT * FROM cm_maker_shops WHERE id=?", (shop_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Maker shop not found")
        if row[1] != owner:
            raise HTTPException(403, "Only the shop owner can confirm the licence")
        stamp = cm.now()
        store.db.execute(
            "UPDATE cm_maker_shops SET licence_confirmed=1, licence_confirmed_at=?, status='live', updated_at=? WHERE id=?",
            (stamp, stamp, shop_id),
        )
        store.db.commit()
        updated = store.db.execute("SELECT * FROM cm_maker_shops WHERE id=?", (shop_id,)).fetchone()
        return {"shop": _present_shop(store, updated)}


@router.get("/api/community/makers/shops")
def list_maker_shops(request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_makers(store)
        rows = store.db.execute(
            "SELECT * FROM cm_maker_shops WHERE status='live' OR owner=? ORDER BY created_at DESC",
            (owner,),
        ).fetchall()
        return {"shops": [_present_shop(store, r) for r in rows]}


@router.get("/api/community/makers/shops/{shop_id}")
def get_maker_shop(shop_id: str, request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_makers(store)
        row = store.db.execute("SELECT * FROM cm_maker_shops WHERE id=?", (shop_id,)).fetchone()
        if not row or (row[10] != "live" and row[1] != owner):
            raise HTTPException(404, "Maker shop not found")
        return {"shop": _present_shop(store, row)}


@router.post("/api/community/makers/shops/{shop_id}/orders")
def create_maker_order(shop_id: str, body: CreateOrderIn, request: Request):
    store, owner = scope(request)
    if not body.approved:
        raise HTTPException(400, "Explicit buyer approval tap is required before sending an order request.")
    with store.lock:
        setup_makers(store)
        shop = store.db.execute("SELECT * FROM cm_maker_shops WHERE id=?", (shop_id,)).fetchone()
        if not shop:
            raise HTTPException(404, "Maker shop not found")
        if shop[10] != "live" or not shop[8]:
            raise HTTPException(409, "Maker shop is waiting for licence confirmation before accepting orders.")
        if shop[1] == owner:
            raise HTTPException(400, "You cannot place an order on your own shop")

        item_rows = store.db.execute(
            "SELECT id, title, price_aed, unit_label, available FROM cm_maker_items WHERE shop_id=?",
            (shop_id,),
        ).fetchall()
        items_by_id = {r[0]: r for r in item_rows if r[4]}

        lines: list[dict] = []
        total = 0.0
        for req_line in body.items:
            it = items_by_id.get(req_line.item_id)
            if not it:
                raise HTTPException(404, f"Maker item not found: {req_line.item_id}")
            unit_price = round(float(it[2]), 2)
            subtotal = round(unit_price * req_line.quantity, 2)
            total = round(total + subtotal, 2)
            lines.append(
                {
                    "item_id": it[0],
                    "title": it[1],
                    "quantity": req_line.quantity,
                    "unit_price_aed": unit_price,
                    "subtotal_aed": subtotal,
                }
            )
        if abs(total - round(float(body.approved_total_aed), 2)) > 0.01:
            raise HTTPException(409, "Approved total does not match the shop's fixed prices.")

        oid = uuid4().hex
        stamp = cm.now()
        store.db.execute(
            "INSERT INTO cm_maker_orders (id,shop_id,buyer_owner,maker_owner,items_json,total_aed,note,status,decline_reason,confirmed_by,decided_at,provenance,created_at,updated_at) "
            "VALUES (?,?,?,?,?,?,?,'order_requested','',NULL,NULL,'user_supplied',?,?)",
            (oid, shop_id, owner, shop[1], json.dumps(lines), total, body.note.strip(), stamp, stamp),
        )
        cm.notify(
            store,
            shop[1],
            owner,
            "maker_order",
            f"maker-order-req:{oid}",
            text=f"New order request for {shop[2]} (AED {total:.2f})",
        )
        store.db.commit()
        row = store.db.execute("SELECT * FROM cm_maker_orders WHERE id=?", (oid,)).fetchone()
        return {"order": _present_order(store, row)}


@router.get("/api/community/makers/orders")
def list_maker_orders(request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_makers(store)
        inbox = store.db.execute(
            "SELECT * FROM cm_maker_orders WHERE maker_owner=? ORDER BY created_at DESC",
            (owner,),
        ).fetchall()
        placed = store.db.execute(
            "SELECT * FROM cm_maker_orders WHERE buyer_owner=? ORDER BY created_at DESC",
            (owner,),
        ).fetchall()
        return {
            "inbox_orders": [_present_order(store, r) for r in inbox],
            "placed_orders": [_present_order(store, r) for r in placed],
        }


@router.post("/api/community/makers/orders/{order_id}/decide")
def decide_maker_order(order_id: str, body: OrderDecisionIn, request: Request):
    store, owner = scope(request)
    with store.lock:
        setup_makers(store)
        row = store.db.execute("SELECT * FROM cm_maker_orders WHERE id=?", (order_id,)).fetchone()
        if not row:
            raise HTTPException(404, "Order not found")
        if row[3] != owner:
            raise HTTPException(403, "Only the maker can confirm or decline this order")
        if row[7] != "order_requested":
            raise HTTPException(409, "Order has already been decided")

        stamp = cm.now()
        if body.decision == "decline":
            reason = body.reason.strip()
            if not reason:
                raise HTTPException(422, "A reason is required when declining an order")
            store.db.execute(
                "UPDATE cm_maker_orders SET status='declined', decline_reason=?, decided_at=?, updated_at=? WHERE id=?",
                (reason, stamp, stamp, order_id),
            )
            cm.notify(
                store,
                row[2],
                owner,
                "maker_order",
                f"maker-order-decided:{order_id}",
                text=f"Order declined: {reason}",
            )
        else:
            store.db.execute(
                "UPDATE cm_maker_orders SET status='confirmed_by_maker', confirmed_by=?, decided_at=?, updated_at=? WHERE id=?",
                (owner, stamp, stamp, order_id),
            )
            cm.notify(
                store,
                row[2],
                owner,
                "maker_order",
                f"maker-order-decided:{order_id}",
                text="Order confirmed by maker (payment & handover happen outside Majlis)",
            )
            impact.record_impact_event(
                store,
                metric_key="maker_order_confirmed",
                entity_type="maker_order",
                entity_id=order_id,
                actor=owner,
                summary=f"Maker confirmed order {order_id} (AED {float(row[5]):.2f})",
                provenance=row[11] or "user_supplied",
            )
        store.db.commit()
        updated = store.db.execute("SELECT * FROM cm_maker_orders WHERE id=?", (order_id,)).fetchone()
        return {"order": _present_order(store, updated)}
