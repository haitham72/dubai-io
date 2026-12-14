/** Synthetic fixtures for the approval screen + task thread (R3.1b).
 *
 * Synthetic owner Karim Haddad only; no real personal data. Every fixture is
 * demo_fixture and renders with a Demo data pill. Approval/commands against
 * fixtures are never sent anywhere.
 */
import { DEMO_AS_OF } from "../../lib/fixtures";
import type { ActionDetail, TaskEvent, TaskThread } from "./tasksApi";

const SNAPSHOT = "ab".repeat(32);

export const fixtureApprovalAction: ActionDetail = {
  id: "action-synth-laundry-1",
  capability_id: "order.request",
  recipient: "Sunshine Laundry (sandbox merchant)",
  effect: "Send this fixed-price order to the merchant; no payment",
  fixed_total_aed: "45.00",
  fields: {
    area: { value: "JLT Cluster S", provenance: "user_supplied" },
    deadline: { value: "Tomorrow 09:00", provenance: "user_supplied" },
    note: { value: "Two shirts, one jacket", provenance: "user_supplied" },
  },
  revision: 3,
  snapshot_hash: SNAPSHOT,
  missing: [],
  status: "AWAITING_APPROVAL",
  execution_available: true,
  blocked_reason: null,
  evidence: null,
  demo: true,
  provenance: "demo_fixture",
  as_of: DEMO_AS_OF,
};

export const fixtureBlockedAction: ActionDetail = {
  id: "action-synth-rta-1",
  capability_id: "recovery.rta",
  recipient: "RTA lost & found",
  effect: "Send these details only; no payment or booking",
  fixed_total_aed: null,
  fields: {
    description: { value: "Small black backpack", provenance: "user_supplied" },
    when: { value: "Yesterday 21:40", provenance: "user_supplied" },
    from: { value: "Mall taxi rank", provenance: "user_supplied" },
    to: { value: "JLT Cluster S", provenance: "user_supplied" },
  },
  revision: 1,
  snapshot_hash: SNAPSHOT,
  missing: [],
  status: "BLOCKED",
  execution_available: false,
  blocked_reason: "RTA reporting integration is unavailable. Your report is saved; nothing has been filed.",
  evidence: null,
  demo: true,
  provenance: "demo_fixture",
  as_of: DEMO_AS_OF,
};

export const fixtureUnknownAction: ActionDetail = {
  ...fixtureApprovalAction,
  id: "action-synth-unknown-1",
  status: "UNKNOWN_STATUS",
  blocked_reason: "The provider outcome is unknown. Reconcile it before any retry.",
};

export const fixtureSubmittedAction: ActionDetail = {
  ...fixtureApprovalAction,
  id: "action-synth-submitted-1",
  status: "SUBMITTED",
  evidence: { reference: "DIO-9F2K4A", provenance: "provider_confirmed" },
  blocked_reason: null,
};

const fixtureThreadEvents: TaskEvent[] = [
  { seq: 1, kind: "created", at: "2026-11-23T08:02:00+00:00", actor: "user" },
  {
    seq: 2,
    kind: "staged_reply",
    at: "2026-11-23T08:20:00+00:00",
    actor: "staged",
    sender: "Sandbox merchant",
    text: "Your order details were received for checking. This is a staged reply, not a real merchant response.",
    provenance: "demo_fixture",
  },
];

export const fixtureTaskThread: TaskThread = {
  task: {
    id: "task-synth-1",
    outcome: "Follow up with Sunshine Laundry (sandbox merchant)",
    details: "",
    next_step: "Wait for the merchant reply.",
    revision: 2,
    status: "WAITING_USER",
    result: null,
    provenance: "user_supplied",
    as_of: DEMO_AS_OF,
    updated_at: "2026-11-23T08:20:00+00:00",
    demo: true,
  },
  linked_item: { ...fixtureApprovalAction, status: "SUBMITTED", evidence: { reference: "DIO-9F2K4A", provenance: "provider_confirmed" } },
  events: fixtureThreadEvents,
  before_seq: null,
};
