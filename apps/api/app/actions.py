"""Durable local action engine; production providers are deliberately unconnected.

Preparation is local. Only a registered adapter can execute, after an approval
of the exact server snapshot. SQLite is a lab store, not the planned Postgres gate.
"""
from dataclasses import dataclass
from contextlib import contextmanager
from decimal import Decimal
from datetime import datetime, timezone
from hashlib import sha256
import json
from pathlib import Path
import secrets
from threading import RLock
from typing import Callable, Literal
from uuid import uuid4

import asyncio

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from . import catalog
from .config import settings
from .db import connect
from .identity.deps import require_app_principal
from .identity.models import VerifiedPrincipal


class InputValue(BaseModel):
    model_config = ConfigDict(extra="forbid")
    value: str = Field(max_length=600)
    provenance: Literal["user_supplied"] = "user_supplied"


class OrderItem(BaseModel):
    model_config = ConfigDict(extra="ignore")  # widget prices are dropped, never trusted
    id: str | None = Field(default=None, max_length=40)
    name: str | None = Field(default=None, max_length=80)
    qty: int = Field(ge=1, le=20)


class OrderIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    provider_id: str = Field(max_length=40)
    items: list[OrderItem] = Field(min_length=1, max_length=20)
    slot: str | None = Field(default=None, max_length=60)


class PrepareIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    capability_id: str = Field(max_length=80)
    fields: dict[str, InputValue] = Field(max_length=20)
    order: OrderIn | None = None
    draft_id: str | None = Field(default=None, max_length=64)
    preparation_key: str = Field(default_factory=lambda: uuid4().hex, min_length=8, max_length=100)


class ApprovalIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    snapshot_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    revision: int = Field(ge=1)


@dataclass(frozen=True)
class Capability:
    id: str
    label: str
    fields: tuple[str, ...]
    required: tuple[str, ...]
    recipient: str
    blocked_reason: str
    adapter: Callable | None = None
    effect: str = "Send these details only; no payment or booking"
    fixed_total_aed: str | None = None
    order: bool = False  # recipient and total come from the host catalog per order

    def __post_init__(self):
        if self.fixed_total_aed is not None and (not Decimal(self.fixed_total_aed).is_finite() or Decimal(self.fixed_total_aed) < 0):
            raise ValueError("Published total must be a finite nonnegative amount")


SERVICES = {"laundry": "Laundry", "cleaning": "Home cleaning", "ac": "AC service",
            "grooming": "Pet grooming", "carwash": "Car wash", "pharmacy": "Pharmacy", "maid": "Maid hire"}
CAPABILITIES = {key + ".request": Capability(key + ".request", label,
    ("request", "area", "provider"), ("request", "area"), "Provider not connected",
    "No live provider adapter is connected. Your draft is saved; nothing has been sent.")
    for key, label in SERVICES.items()}
CAPABILITIES["recovery.rta"] = Capability("recovery.rta", "Taxi lost item report",
    ("description", "when", "from", "to", "plate", "roof", "fare", "payment", "booking"),
    ("description", "when", "from", "to"), "RTA lost & found",
    "RTA reporting integration is unavailable. Your report is saved; nothing has been filed.")


def inbox_adapter(action, key):
    """Sandbox merchant inbox: the order becomes visible to that provider's merchant role.

    The reference is issued by the inbox, not by an LLM; acceptance still needs a merchant tap."""
    return {"provenance": "provider_confirmed", "reference": "DIO-" + action["id"][:6].upper()}


CAPABILITIES["order.request"] = Capability("order.request", "Fixed-price order", ("area", "deadline", "note"), ("area",),
    "Sandbox merchant", "The merchant inbox is unavailable. Your order is saved; nothing has been sent.",
    adapter=inbox_adapter, effect="Send this fixed-price order to the merchant; no payment", order=True)

# Canonical fixed-order lifecycle (ARCHITECTURE.md §4). No quote states exist.
MERCHANT_MOVES = {"accept": ({"SUBMITTED"}, "ACCEPTED"), "ready": ({"ACCEPTED"}, "READY"),
                  "complete": ({"READY"}, "COMPLETED"), "decline": ({"SUBMITTED", "ACCEPTED", "READY"}, "DECLINED")}
DAYS = {"today": 0, "tomorrow": 1}


def when_key(text):
    """'Tomorrow 09:00' -> (1, '09:00'); None unless it is in that format."""
    parts = str(text or "").strip().split()
    if len(parts) != 2 or parts[0].lower() not in DAYS or len(parts[1]) != 5 or parts[1][2] != ":":
        return None
    hh, mm = parts[1].split(":")
    if not (hh.isdigit() and mm.isdigit() and int(hh) < 24 and int(mm) < 60):
        return None
    return DAYS[parts[0].lower()], parts[1]


def annotate(action):
    """Deterministic deadline check: the user's stated deadline against the merchant's ready time."""
    deadline = (action.get("fields", {}).get("deadline") or {}).get("value")
    ready, due = when_key(action.get("ready_at")), when_key(deadline)
    action["deadline_check"] = {"deadline": deadline, "ready_at": action["ready_at"], "meets": ready <= due} if ready and due else None
    return action


def now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def fingerprint(value):
    return sha256(json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


class ActionStore:
    def __init__(self, target):
        """target: a postgresql:// URL (DATABASE_URL) or a SQLite file path (tests, local fallback)."""
        self.db = connect(target)
        self.db.execute("CREATE TABLE IF NOT EXISTS actions (id TEXT PRIMARY KEY, owner TEXT, data TEXT, provider TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, owner TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS preparations (owner TEXT, key TEXT, payload_hash TEXT, result TEXT, PRIMARY KEY(owner,key))")
        self.db.execute("CREATE TABLE IF NOT EXISTS approvals (action_id TEXT, key TEXT, result TEXT, PRIMARY KEY(action_id,key))")
        self.db.execute("CREATE TABLE IF NOT EXISTS merchant_sessions (token_hash TEXT PRIMARY KEY, provider_id TEXT)")
        self.db.execute("CREATE TABLE IF NOT EXISTS merchant_commands (action_id TEXT, key TEXT, result TEXT, PRIMARY KEY(action_id,key))")
        if self.db.dialect == "sqlite" and "provider" not in [row[1] for row in self.db.execute("PRAGMA table_info(actions)")]:
            self.db.execute("ALTER TABLE actions ADD COLUMN provider TEXT")  # older local databases
        self.db.commit()
        self.lock = RLock()
        self._write_depth = 0
        self._write_owner = None

    @contextmanager
    def transaction(self, owner):
        """Serialize one owner's canonical writes, including task dispatch guards.

        No transaction spans an adapter call. Nested operations share the
        existing transaction; only the outer boundary commits or rolls back.
        """
        with self.lock:
            outer = self._write_depth == 0
            if not outer and self._write_owner != owner:
                raise RuntimeError("A transaction cannot change owners")
            try:
                if outer:
                    if self.db.dialect == "sqlite":
                        self.db.execute("BEGIN IMMEDIATE")
                    else:
                        self.db.execute("SELECT pg_advisory_xact_lock(hashtext(?))", ("owner:" + owner,))
                    self._write_owner = owner
                self._write_depth += 1
                try:
                    yield
                finally:
                    self._write_depth -= 1
                if outer:
                    self.db.commit()
            except Exception:
                if outer:
                    self.db.conn.rollback()
                raise
            finally:
                if outer:
                    self._write_owner = None

    def commit(self):
        if not self._write_depth:
            self.db.commit()

    def session(self, token):
        with self.lock:
            row = self.db.execute("SELECT owner FROM sessions WHERE token_hash=?", (fingerprint(token),)).fetchone() if token else None
            if row:
                return row[0], None
            token, owner = secrets.token_urlsafe(32), uuid4().hex
            self.db.execute("INSERT INTO sessions VALUES (?,?)", (fingerprint(token), owner))
            self.db.commit()
            return owner, token

    def owner(self, token):
        with self.lock:
            row = self.db.execute("SELECT owner FROM sessions WHERE token_hash=?", (fingerprint(token),)).fetchone() if token else None
            if not row:
                raise HTTPException(401, "Open an app session first")
            return row[0]

    def get(self, owner, action_id):
        row = self.db.execute("SELECT data FROM actions WHERE id=? AND owner=?", (action_id, owner)).fetchone()
        if not row:
            raise HTTPException(404, "Request not found")
        return json.loads(row[0])

    def put(self, owner, action):
        provider = (action.get("order") or {}).get("provider_id")
        self.db.execute("INSERT INTO actions (id, owner, data, provider) VALUES (?,?,?,?) ON CONFLICT(id) DO UPDATE SET data=excluded.data, provider=excluded.provider",
                        (action["id"], owner, json.dumps(action), provider))
        self.commit()


class ActionEngine:
    def __init__(self, store, registry=None):
        self.store, self.registry = store, CAPABILITIES if registry is None else registry
        self.in_flight = set()

    def catalog(self):
        return [{"id": c.id, "label": c.label, "fields": c.fields, "required": c.required,
                 "recipient": c.recipient, "effect": c.effect, "fixed_total_aed": c.fixed_total_aed, "execution_available": c.adapter is not None,
                 "blocked_reason": None if c.adapter else c.blocked_reason} for c in self.registry.values()]

    def prepare(self, owner, body: PrepareIn):
        capability = self.registry.get(body.capability_id)
        if capability is None:
            raise HTTPException(400, "Unregistered capability")
        if set(body.fields) - set(capability.fields):
            raise HTTPException(422, "Unsupported fields")
        if capability.order != (body.order is not None):
            raise HTTPException(422, "This capability needs an order" if capability.order else "This capability does not take an order")
        order = self.price(body.order.model_dump()) if body.order else None
        with self.store.transaction(owner):
            payload_hash = fingerprint({"capability_id": body.capability_id, "fields": {key: value.model_dump() for key, value in body.fields.items()}, "draft_id": body.draft_id, "order": order})
            replay = self.store.db.execute("SELECT payload_hash,result FROM preparations WHERE owner=? AND key=?", (owner, body.preparation_key)).fetchone()
            if replay:
                if replay[0] != payload_hash:
                    raise HTTPException(409, "Preparation key already used for different details")
                return annotate(json.loads(replay[1]))
            previous = self.store.get(owner, body.draft_id) if body.draft_id else None
            if previous and previous["status"] not in {"DRAFT", "BLOCKED", "AWAITING_APPROVAL"}:
                raise HTTPException(409, "This action cannot be edited after dispatch")
            if previous and previous["capability_id"] != capability.id:
                raise HTTPException(409, "A draft cannot change capabilities")
            fields = {key: {"value": field.value.strip(), "provenance": "user_supplied"} for key, field in body.fields.items() if field.value.strip()}
            missing = [key for key in capability.required if key not in fields]
            recipient, total = self.terms(capability, order)
            snapshot = {"capability_id": capability.id, "recipient": recipient, "effect": capability.effect, "fixed_total_aed": total, "fields": fields, "order": order}
            action = {"id": previous["id"] if previous else uuid4().hex,
                      **snapshot, "revision": previous["revision"] + 1 if previous else 1,
                      "snapshot_hash": fingerprint(snapshot), "missing": missing,
                      "status": "DRAFT" if missing else "AWAITING_APPROVAL" if capability.adapter else "BLOCKED",
                      "execution_available": capability.adapter is not None,
                      "blocked_reason": None if capability.adapter else capability.blocked_reason,
                      "evidence": None, "events": (previous or {}).get("events", []) + [{"kind": "prepared", "at": now(), "revision": previous["revision"] + 1 if previous else 1}]}
            self.store.db.execute("INSERT INTO preparations VALUES (?,?,?,?)", (owner, body.preparation_key, payload_hash, json.dumps(action)))
            self.store.put(owner, action)
            return annotate(action)

    @staticmethod
    def price(order):
        try:
            return catalog.price_order(order["provider_id"], order.get("items") or order.get("lines") or [], order.get("slot"))
        except catalog.CatalogError as err:
            raise HTTPException(422, str(err)) from err

    @staticmethod
    def terms(capability, order):
        """Current recipient and published total; orders are re-priced from the host catalog."""
        if not capability.order:
            return capability.recipient, capability.fixed_total_aed
        return order["provider"] + " (sandbox merchant)", order["total_aed"]

    def get(self, owner, action_id):
        with self.store.lock:
            action = self.store.get(owner, action_id)
            if action["status"] == "DISPATCHING" and action_id not in self.in_flight:
                with self.store.transaction(owner):
                    action = self.store.get(owner, action_id)
                    if action["status"] == "DISPATCHING" and action_id not in self.in_flight:
                        action["status"] = "UNKNOWN_STATUS"
                        action["blocked_reason"] = "Dispatch was interrupted. Check the provider before retrying."
                        self.store.put(owner, action)
            self.store.commit()
            return annotate(action)

    def cancel(self, owner, action_id):
        with self.store.transaction(owner):
            action = self.get(owner, action_id)
            if action["status"] == "CANCELLED":
                return action
            if action["status"] not in {"DRAFT", "BLOCKED", "AWAITING_APPROVAL"}:
                raise HTTPException(409, "A dispatched request needs a provider cancellation capability")
            action["status"] = "CANCELLED"
            action["blocked_reason"] = "You discarded this draft. Nothing was sent."
            action["events"].append({"kind": "cancelled", "at": now()})
            self.store.put(owner, action)
            return action

    def approve(self, owner, action_id, body: ApprovalIn, key, *, guard=None):
        with self.store.transaction(owner):
            if guard:
                guard()  # Owner/task/source binding is checked in the dispatch transaction.
            action = self.get(owner, action_id)
            if action["snapshot_hash"] != body.snapshot_hash or action["revision"] != body.revision:
                raise HTTPException(409, "Draft changed. Review and approve the current details.")
            replay = self.store.db.execute("SELECT result FROM approvals WHERE action_id=? AND key=?", (action_id, key)).fetchone()
            if replay:
                return json.loads(replay[0])
            if action["status"] in {"SUBMITTED", "DISPATCHING", "UNKNOWN_STATUS", "FAILED"}:
                return action  # no second dispatch, including after an ambiguous failure
            capability = self.registry[action["capability_id"]]
            current = self.price(action["order"]) if capability.order else None
            if (action["recipient"], action["effect"], action["fixed_total_aed"], action.get("order")) != (*self.terms(capability, current)[:1], capability.effect, self.terms(capability, current)[1], current):
                raise HTTPException(409, "Provider terms changed. Prepare and review the current request.")
            if action["status"] != "AWAITING_APPROVAL" or capability.adapter is None:
                raise HTTPException(409, action["blocked_reason"] or "Complete the missing fields first")
            action["status"] = "DISPATCHING"
            action["events"].append({"kind": "approved", "at": now(), "revision": action["revision"]})
            self.in_flight.add(action_id)
            self.store.put(owner, action)
        try:
            evidence = capability.adapter(action, key)
            # A trusted adapter must return a provider reference, not LLM status text.
            if not isinstance(evidence, dict) or evidence.get("provenance") != "provider_confirmed" or not isinstance(evidence.get("reference"), str) or not evidence["reference"].strip():
                raise ValueError("Unverified provider response")
            action["status"], action["evidence"] = "SUBMITTED", {"reference": evidence["reference"], "provenance": "provider_confirmed"}
            action["blocked_reason"] = None
        except Exception:
            action["status"] = "UNKNOWN_STATUS"
            action["blocked_reason"] = "The provider outcome is unknown. Reconcile it before any retry."
        finally:
            with self.store.transaction(owner):
                action["events"].append({"kind": "adapter_result", "at": now(), "status": action["status"]})
                self.store.put(owner, action)
                self.store.db.execute("INSERT INTO approvals VALUES (?,?,?)", (action_id, key, json.dumps(action)))
                self.in_flight.discard(action_id)
        return annotate(action)

    def transition(self, owner, action, to, actor, **meta):
        """Record a canonical status change as an event; callers hold the store lock."""
        action["events"].append({"kind": "status", "from": action["status"], "to": to, "actor": actor, "at": now(), **meta})
        action["status"] = to
        self.store.put(owner, action)
        return annotate(action)

    def request_earlier(self, owner, action_id, target, *, guard=None):
        with self.store.transaction(owner):
            if guard:
                guard()
            action = self.get(owner, action_id)
            check = action.get("deadline_check")
            if action["status"] != "ACCEPTED" or not check or check["meets"]:
                raise HTTPException(409, "An earlier time can be asked only when an accepted order misses your deadline")
            if not when_key(target):
                raise HTTPException(422, "Use the format 'Tomorrow 08:30'")
            pending = action.get("earlier_request")
            if pending and pending["target"] == target:
                return action
            action["earlier_request"] = {"target": target, "at": now()}
            action["events"].append({"kind": "earlier_requested", "target": target, "actor": "user", "at": now(), "price_unchanged": action["fixed_total_aed"]})
            self.store.put(owner, action)
            return annotate(action)


_engine = None
_engine_lock = RLock()

def engine():
    global _engine
    with _engine_lock:
        if _engine is None:
            _engine = ActionEngine(ActionStore(settings.database_url or settings.data_dir / "actions.sqlite3"))
        return _engine


router = APIRouter(tags=["actions"])
COOKIE = "dubaiio_lab_session"

# R3.1(a): the personal action path is bound to the verified principal (quest app
# session or Bearer JWT fallback), never to the anonymous lab cookie. Other cookie
# paths (proactive, projects, Luna scratch) still use COOKIE until they migrate.
require_verified_owner = require_app_principal("quest", allow_jwt_fallback=True)

@router.get("/api/session")
def session(request: Request, response: Response):
    owner, token = engine().store.session(request.cookies.get(COOKIE))
    if token:
        response.set_cookie(COOKIE, token, httponly=True, samesite="lax", secure=request.url.scheme == "https", max_age=30*86400)
    return {"user_id": owner, "mode": "anonymous_lab_session"}

@router.get("/api/actions/capabilities")
def capabilities():
    return {"capabilities": engine().catalog()}

@router.post("/api/actions/prepare")
def prepare(body: PrepareIn, principal: VerifiedPrincipal = Depends(require_verified_owner)):
    return engine().prepare(principal.user_id, body)

@router.get("/api/actions")
def list_actions(principal: VerifiedPrincipal = Depends(require_verified_owner)):
    owner = principal.user_id
    with engine().store.lock:
        ids = [row[0] for row in engine().store.db.execute("SELECT id FROM actions WHERE owner=?", (owner,)).fetchall()]
        return {"actions": [engine().get(owner, action_id) for action_id in ids]}

@router.get("/api/actions/{action_id}")
def get_action(action_id: str, principal: VerifiedPrincipal = Depends(require_verified_owner)):
    return engine().get(principal.user_id, action_id)

@router.post("/api/actions/{action_id}/approve")
def approve(action_id: str, body: ApprovalIn, principal: VerifiedPrincipal = Depends(require_verified_owner),
            idempotency_key: str = Header(min_length=8, max_length=100)):
    return engine().approve(principal.user_id, action_id, body, idempotency_key)


class EarlierIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    target: str = Field(max_length=20)


@router.post("/api/actions/{action_id}/request-earlier")
def request_earlier(action_id: str, body: EarlierIn, principal: VerifiedPrincipal = Depends(require_verified_owner)):
    return engine().request_earlier(principal.user_id, action_id, body.target)


async def change_feed(read, seconds=600):
    """Server-sent events: emit the record whenever it changes (local SQLite, polled in-process)."""
    last = None
    for _ in range(int(seconds / 0.4)):
        try:
            current = json.dumps(read())
        except HTTPException:
            yield "event: gone\ndata: {}\n\n"
            return
        if current != last:
            last = current
            yield f"data: {current}\n\n"
        await asyncio.sleep(0.4)


@router.get("/api/actions/{action_id}/stream")
def stream_action(action_id: str, principal: VerifiedPrincipal = Depends(require_verified_owner)):
    owner = principal.user_id
    return StreamingResponse(change_feed(lambda: engine().get(owner, action_id)), media_type="text/event-stream", headers={"Cache-Control": "no-store"})


@router.post("/api/actions/{action_id}/cancel")
def cancel_action(action_id: str, principal: VerifiedPrincipal = Depends(require_verified_owner)):
    return engine().cancel(principal.user_id, action_id)
