"""Stretch 4(c): Thin Maker Shop & Order Inbox (Job 5)."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient
import pytest

from app import actions
from app.actions import ActionEngine, ActionStore
from app.community.impact import router as impact_router
from app.community.makers import router as makers_router
from app.community.routes import router as community_router
from tests.fixtures.community.bind import install

FIXTURE = Path(__file__).resolve().parent / "fixtures" / "majlis" / "maker_shop.json"


@pytest.fixture
def client(tmp_path, monkeypatch):
    store = ActionStore(tmp_path / "majlis-makers.sqlite3")
    monkeypatch.setattr(actions, "_engine", ActionEngine(store))
    app = FastAPI()
    app.include_router(actions.router)
    app.include_router(community_router)
    app.include_router(impact_router)
    app.include_router(makers_router)
    install(app, store, tmp_path)
    c = TestClient(app)
    c.get("/api/session")
    yield c, store
    store.db.close()


def _user(base: TestClient, handle: str) -> TestClient:
    c = TestClient(base.app)
    c.get("/api/session")
    r = c.put(
        "/api/community/profiles/me",
        json={"handle": handle, "display_name": handle, "age_band": "18+", "area": "Dubai Marina", "privacy": "public"},
    )
    assert r.status_code == 200, r.text
    return c


def test_maker_shop_licence_order_confirm_and_decline(client):
    fx = json.loads(FIXTURE.read_text(encoding="utf-8"))
    base, _store = client
    maker = _user(base, "nadia_maker")
    buyer = _user(base, "layla_buyer")

    # 1. Create shop -> stays licence_pending, invisible to buyer
    created = maker.post("/api/community/makers/shops", json=fx["shop"])
    assert created.status_code == 200, created.text
    shop = created.json()["shop"]
    assert shop["status"] == "licence_pending"
    assert shop["licence_confirmed"] is False
    assert shop["licence_badge"] == "Licence confirmation pending"
    assert buyer.get("/api/community/makers/shops").json()["shops"] == []

    # Buyer cannot order before licence confirmation (409)
    item_id = shop["items"][0]["id"]
    pre_order = buyer.post(
        f"/api/community/makers/shops/{shop['id']}/orders",
        json={"items": [{"item_id": item_id, "quantity": 1}], "approved": True, "approved_total_aed": 45.0},
    )
    assert pre_order.status_code == 409

    # 2. Maker taps confirm-licence -> live, badge literally means "Maker tapped confirm"
    confirmed_lic = maker.post(
        f"/api/community/makers/shops/{shop['id']}/confirm-licence",
        json={"confirmed": True},
    )
    assert confirmed_lic.status_code == 200
    live_shop = confirmed_lic.json()["shop"]
    assert live_shop["status"] == "live"
    assert live_shop["licence_badge"] == "Maker tapped confirm"

    # 3. Buyer sends approved fixed-price order -> order_requested, never Paid
    ord1 = buyer.post(
        f"/api/community/makers/shops/{shop['id']}/orders",
        json={"items": [{"item_id": item_id, "quantity": 2}], "note": "Saturday pickup", "approved": True, "approved_total_aed": 90.0},
    )
    assert ord1.status_code == 200, ord1.text
    o1 = ord1.json()["order"]
    assert o1["status"] == "order_requested"
    assert o1["payment_status"] is None
    assert "Paid" not in json.dumps(o1)

    # 4. Maker confirms order -> confirmed_by_maker + impact event recorded
    dec1 = maker.post(
        f"/api/community/makers/orders/{o1['id']}/decide",
        json={"decision": "confirm"},
    )
    assert dec1.status_code == 200, dec1.text
    assert dec1.json()["order"]["status"] == "confirmed_by_maker"
    assert dec1.json()["order"]["payment_status"] is None
    impact = buyer.get("/api/community/impact/summary").json()["metrics"]
    confirmed_metric = next(m for m in impact if m["key"] == "maker_order_confirmed")
    assert confirmed_metric["count"] == 1

    # 5. Second order declined with reason
    o2 = buyer.post(
        f"/api/community/makers/shops/{shop['id']}/orders",
        json={"items": [{"item_id": item_id, "quantity": 1}], "approved": True, "approved_total_aed": 45.0},
    ).json()["order"]
    dec2 = maker.post(
        f"/api/community/makers/orders/{o2['id']}/decide",
        json={"decision": "decline", "reason": "Sold out for this weekend"},
    )
    assert dec2.status_code == 200
    assert dec2.json()["order"]["status"] == "declined"
    assert dec2.json()["order"]["decline_reason"] == "Sold out for this weekend"


def test_maker_failure_paths(client):
    fx = json.loads(FIXTURE.read_text(encoding="utf-8"))
    base, _store = client
    maker = _user(base, "maker_fail")
    buyer = _user(base, "buyer_fail")

    # Invalid template or non-positive price rejected
    assert maker.post("/api/community/makers/shops", json={**fx["shop"], "template_id": "custom_html"}).status_code == 422
    assert maker.post(
        "/api/community/makers/shops",
        json={**fx["shop"], "items": [{"title": "Bid item", "price_aed": 0, "unit_label": "item"}]},
    ).status_code == 422

    shop = maker.post("/api/community/makers/shops", json=fx["shop"]).json()["shop"]
    assert buyer.post(f"/api/community/makers/shops/{shop['id']}/confirm-licence", json={"confirmed": True}).status_code == 403
    maker.post(f"/api/community/makers/shops/{shop['id']}/confirm-licence", json={"confirmed": True})
    item_id = shop["items"][0]["id"]

    # Order without approval (400) or mismatched total (409) fails
    assert buyer.post(
        f"/api/community/makers/shops/{shop['id']}/orders",
        json={"items": [{"item_id": item_id, "quantity": 1}], "approved": False, "approved_total_aed": 45.0},
    ).status_code == 400
    assert buyer.post(
        f"/api/community/makers/shops/{shop['id']}/orders",
        json={"items": [{"item_id": item_id, "quantity": 1}], "approved": True, "approved_total_aed": 10.0},
    ).status_code == 409

    o1 = buyer.post(
        f"/api/community/makers/shops/{shop['id']}/orders",
        json={"items": [{"item_id": item_id, "quantity": 1}], "approved": True, "approved_total_aed": 45.0},
    ).json()["order"]

    # Buyer cannot confirm own order (403); decline without reason fails (422); paid/delivered fails (422)
    assert buyer.post(f"/api/community/makers/orders/{o1['id']}/decide", json={"decision": "confirm"}).status_code == 403
    assert maker.post(f"/api/community/makers/orders/{o1['id']}/decide", json={"decision": "decline", "reason": ""}).status_code == 422
    assert maker.post(f"/api/community/makers/orders/{o1['id']}/decide", json={"decision": "paid"}).status_code == 422
    assert maker.post(f"/api/community/makers/orders/{o1['id']}/decide", json={"decision": "delivered"}).status_code == 422
