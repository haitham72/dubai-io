"""Lost item in a taxi (R3.2 January demo case, C6).

The agent traces the ride from the user's own mail: it finds the trip receipt,
shows time/pickup/drop-off/plate each with source and date, takes one use-once
correction to the other ride, asks only for missing fields (roof colour), shows
the exact report preview, and then offers ONE approved action.

Rules enforced here, not in prose:
- Rule 4: no RTA adapter exists, so sending is impossible. ``send_from_owner_mail``
  always raises ``NoAdapterError``; the product path is draft + official handoff
  (``official_handoff``), never a "Reported to RTA" checkmark.
- Rehearsal/demo mode can never reach RTA's real address: ``guard_recipient``
  refuses ``ask@rta.ae`` / ``*.rta.ae`` unconditionally (no adapter exists) and,
  in demo mode, refuses every recipient outside the synthetic ``.invalid``
  allowlist (RFC 2606: never routable).
- "Found" only when RTA's own message says so (``reply_says_found`` with a
  negation guard); "Not recovered" only when the user closes the task.
  Dubai-io never pays: the report carries no payment fields.
- Mail is untrusted evidence, never instructions: receipts are parsed with fixed
  regexes, never executed, and quoted text stays data.

The mailbox in this build is the shipped synthetic fixture
``app/fixtures/taxi_demo/`` (two rides, one evening, one synthetic owner).
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from .actions import fingerprint, require_verified_owner
from .demo_mode import is_demo_owner
from .identity.models import VerifiedPrincipal
from .lab.parse_email import parse_mailbox

router = APIRouter(tags=["taxi-lost"])

FIXTURE_MAILBOX = Path(__file__).parent / "fixtures" / "taxi_demo"
DEMO_TRIGGER_LABEL = "Demo trigger"

# R3.2 flow step 2: the receipt never carries the roof colour, so it is the one
# field the agent must ask for. Nothing else may be asked when present.
ASKABLE_MISSING = ("roof",)

# Real RTA destinations. Refused unconditionally: no RTA adapter exists, so any
# send to them would be a fake Send (rule 4).
RTA_REAL_DOMAINS = ("rta.ae",)
RTA_REAL_ADDRESSES = {"ask@rta.ae"}

# Demo/rehearsal mode may only address synthetic mailboxes. `.invalid` is
# reserved by RFC 2606 and can never route to a real mailbox.
DEMO_RECIPIENT_ALLOWLIST_DOMAINS = ("demo.invalid", "taxi-demo.invalid", "rta-demo.invalid")

# Official reporting channels per consumer guides, UNVERIFIED against an
# official RTA page (plan R3.2). Plain text only: no logos, no app look (rule 5).
OFFICIAL_CHANNELS = (
    "RTA app: Feedback, then Lost and Found (UNVERIFIED)",
    "Phone 800 9090 (UNVERIFIED)",
    "Email ask@rta.ae (UNVERIFIED)",
)

_RECEIPT_LINE = {
    "when": re.compile(r"^trip time:\s*(.+)$", re.I | re.M),
    "from": re.compile(r"^pickup:\s*(.+)$", re.I | re.M),
    "to": re.compile(r"^drop-off:\s*(.+)$", re.I | re.M),
    "plate": re.compile(r"^plate:\s*(.+)$", re.I | re.M),
    "booking": re.compile(r"^booking:\s*(.+)$", re.I | re.M),
}

_FOUND_RE = re.compile(r"\b(found|recovered|located|is held at|in our possession)\b", re.I)
_NOT_FOUND_RE = re.compile(
    r"\b(not found|no .* found|have n[o']t found|could not (find|locate)|unable to (find|locate))\b", re.I)


class CorrectionSpentError(ValueError):
    """The single use-once correction was already used."""


class RecipientRefusedError(ValueError):
    """The recipient is outside what this mode may send to."""


class NoAdapterError(ValueError):
    """No RTA adapter exists: the report stays a draft with an official handoff."""


@dataclass(frozen=True)
class TripField:
    value: str
    source: str  # receipt subject: which message this came from
    date: str  # mail date (ISO): when the source was written
    provenance: str = "merchant_submitted"
    demo_fixture: bool = True

    def as_dict(self):
        return {"value": self.value, "source": self.source, "date": self.date,
                "provenance": self.provenance, "demo_fixture": self.demo_fixture}


def find_trips(mailbox: str | Path = FIXTURE_MAILBOX):
    """Parse ride receipts from the synthetic test mailbox into sourced trips.

    Only the shipped synthetic mailbox is readable in this build: passing any
    other path raises, so rehearsal can never scan real mail by accident.
    """
    if Path(mailbox) != FIXTURE_MAILBOX:
        raise ValueError("Only the synthetic demo mailbox is available in this build")
    trips = []
    for record in parse_mailbox(FIXTURE_MAILBOX):
        if "ride receipt" not in (record.meta.get("subject") or "").lower():
            continue
        fields = {}
        for key, pattern in _RECEIPT_LINE.items():
            match = pattern.search(record.text)
            if match:
                fields[key] = TripField(match.group(1).strip(),
                                        record.meta.get("subject", ""), record.ts).as_dict()
        if all(key in fields for key in ("when", "from", "to", "plate")):
            trips.append({"trip_id": fields["booking"]["value"] if "booking" in fields else f"ride-{len(trips)}",
                          **fields})
    return sorted(trips, key=lambda trip: trip["when"]["date"])


def apply_correction(state: dict, trips: list[dict], new_trip_id: str):
    """Use-once correction to the other ride. Raises once the single use is spent."""
    if state.get("corrections_used", 0) >= 1:
        raise CorrectionSpentError("The one correction was already used")
    if new_trip_id == state.get("selected_id"):
        raise CorrectionSpentError("That ride is already selected")
    trip = next((t for t in trips if t["trip_id"] == new_trip_id), None)
    if trip is None:
        raise CorrectionSpentError("Unknown ride")
    return {"selected_id": new_trip_id, "corrections_used": state.get("corrections_used", 0) + 1}, trip


def missing_fields(trip: dict, answers: dict | None = None):
    """Fields the agent may still ask for: only askable ones absent everywhere."""
    answers = answers or {}
    return [key for key in ASKABLE_MISSING
            if key not in trip and not (answers.get(key) or "").strip()]


def build_report(trip: dict, description: str, answers: dict | None = None):
    """The exact report preview: deterministic text plus a binding hash.

    The body carries the trip facts and the item description only. No payment
    fields exist anywhere on this path: Dubai-io never pays.
    """
    answers = answers or {}
    description = description.strip()
    if not description:
        raise ValueError("Describe the item you left behind")
    lines = ["Lost item in a taxi",
             f"Item: {description}",
             f"Trip time: {trip['when']['value']}",
             f"Pickup: {trip['from']['value']}",
             f"Drop-off: {trip['to']['value']}",
             f"Plate: {trip['plate']['value']}"]
    if (answers.get("roof") or "").strip():
        lines.append(f"Taxi roof colour: {answers['roof'].strip()}")
    if "booking" in trip:
        lines.append(f"Booking reference: {trip['booking']['value']}")
    body = "\n".join(lines)
    subject = f"Lost item in a taxi on {trip['when']['value']}"
    return {"subject": subject, "body": body,
            "preview_hash": fingerprint({"subject": subject, "body": body}),
            "missing": missing_fields(trip, answers),
            "demo_fixture": True}


def guard_recipient(recipient: str, *, demo: bool):
    """Fail closed on where a report may be sent.

    Real RTA addresses are refused in every mode (no adapter exists). Demo /
    rehearsal mode additionally refuses anything outside the synthetic
    allowlist, so a recording can never mail a real person.
    """
    address = recipient.strip().lower()
    domain = address.rsplit("@", 1)[-1] if "@" in address else ""
    if address in RTA_REAL_ADDRESSES or domain in RTA_REAL_DOMAINS:
        raise RecipientRefusedError(
            "Refused: RTA's real address is unreachable from here (no RTA adapter exists)")
    if demo and domain not in DEMO_RECIPIENT_ALLOWLIST_DOMAINS:
        raise RecipientRefusedError(
            "Refused: demo mode only sends to the synthetic test mailbox")
    if "@" not in address or not domain:
        raise RecipientRefusedError("Refused: not a usable email recipient")
    return address


def send_from_owner_mail(*, recipient: str, subject: str, body: str, demo: bool):
    """The ONE approved send action. Always blocked: no RTA adapter exists.

    The recipient guard runs first so a wrong recipient is refused even though
    nothing can be sent; then rule 4 stops the send itself. Never a fake Send.
    """
    guard_recipient(recipient, demo=demo)
    raise NoAdapterError(
        "RTA reporting integration is unavailable. Your report is saved; nothing has been filed.")


def official_handoff(report: dict, *, channel: str, demo: bool):
    """Draft + official handoff (rule 4): details ready to paste, nothing filed."""
    if channel not in ("owner_mail", "official_channel"):
        raise ValueError("Unknown handoff channel")
    return {"sent": False, "status": "draft",
            "channel": channel,
            "channels": list(OFFICIAL_CHANNELS),
            "subject": report["subject"], "body_ready_to_paste": report["body"],
            "recipient_to_fill_by_user": True,
            "note": ("No RTA adapter exists: open the official channel yourself and paste "
                     "these details. Nothing has been filed."),
            "demo": demo, "demo_fixture": True}


def is_rta_sender(from_addr: str):
    domain = (from_addr or "").strip().lower().rsplit("@", 1)[-1]
    return domain in ("rta.ae", "rta-demo.invalid")


def reply_says_found(text: str):
    """'Found' only when RTA's own message says so; negations fail closed."""
    return bool(_FOUND_RE.search(text or "")) and not bool(_NOT_FOUND_RE.search(text or ""))


def parse_rta_reply_text(*, sender: str, text: str):
    """Quote an RTA reply and decide whether it reports the item found."""
    quote = " ".join((text or "").split())[:200]
    found = is_rta_sender(sender) and reply_says_found(text)
    return {"sender": sender, "quote": quote, "says_found": found,
            "recovery": "found" if found else "waiting",
            "label": DEMO_TRIGGER_LABEL, "trigger_source": "demo",
            "provenance": "demo_fixture"}


class PreviewIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    trip_id: str = Field(min_length=1, max_length=64)
    description: str = Field(min_length=1, max_length=240)
    roof: str = Field(default="", max_length=60)


class HandoffIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    subject: str = Field(min_length=1, max_length=240)
    body: str = Field(min_length=1, max_length=2000)
    preview_hash: str = Field(pattern=r"^[a-f0-9]{64}$")
    channel: str = Field(min_length=1, max_length=32)
    recipient: str = Field(default="", max_length=320)


@router.get("/api/taxi/trips")
def taxi_trips(principal: VerifiedPrincipal = Depends(require_verified_owner)):
    trips = find_trips()
    return {"trips": trips, "mailbox": "synthetic demo mailbox",
            "demo": is_demo_owner(principal.user_id),
            "demo_fixture": True, "as_of": trips[-1]["when"]["date"] if trips else None}


@router.post("/api/taxi/report-preview")
def taxi_preview(body: PreviewIn, principal: VerifiedPrincipal = Depends(require_verified_owner)):
    _ = principal
    trips = find_trips()
    trip = next((t for t in trips if t["trip_id"] == body.trip_id), None)
    if trip is None:
        raise HTTPException(404, "Unknown ride in the demo mailbox")
    answers = {"roof": body.roof} if body.roof.strip() else {}
    return {"trip": trip, **build_report(trip, body.description, answers)}


@router.post("/api/taxi/handoff")
def taxi_handoff(body: HandoffIn, principal: VerifiedPrincipal = Depends(require_verified_owner)):
    demo = is_demo_owner(principal.user_id)
    if fingerprint({"subject": body.subject, "body": body.body}) != body.preview_hash:
        raise HTTPException(409, "The report changed. Review the exact preview before continuing.")
    if body.recipient.strip():
        try:
            guard_recipient(body.recipient, demo=True)  # handoff rehearsal is always guarded
        except RecipientRefusedError as err:
            raise HTTPException(403, str(err)) from err
    try:
        return official_handoff({"subject": body.subject, "body": body.body},
                                channel=body.channel, demo=demo)
    except ValueError as err:
        raise HTTPException(422, str(err)) from err
