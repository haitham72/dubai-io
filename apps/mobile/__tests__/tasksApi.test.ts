import {
  approveAction,
  loadAction,
  loadTaskThread,
  newIdempotencyKey,
  sendTaskCommand,
  trackActionAsTask,
  type Fetcher,
} from "../src/features/tasks/tasksApi";

const BASE = "http://192.168.1.20:8000";
const TOKEN = "session-token-synth";

function jsonResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response;
}

const ACTION_BODY = {
  id: "action-1",
  capability_id: "order.request",
  recipient: "Sunshine Laundry (sandbox merchant)",
  effect: "Send this fixed-price order to the merchant; no payment",
  fixed_total_aed: "45.00",
  fields: { area: { value: "JLT Cluster S", provenance: "user_supplied" } },
  revision: 3,
  snapshot_hash: "ab".repeat(32),
  missing: [],
  status: "AWAITING_APPROVAL",
  execution_available: true,
  blocked_reason: null,
  evidence: null,
};

const TASK_BODY = {
  id: "task-1",
  outcome: "Follow up with Sunshine Laundry (sandbox merchant)",
  revision: 1,
  status: "WAITING_USER",
  provenance: "user_supplied",
  as_of: "2026-11-23T08:02:00+00:00",
};

describe("tasksApi", () => {
  it("mints idempotency keys that satisfy the server length rule and differ per call", () => {
    const a = newIdempotencyKey();
    const b = newIdempotencyKey();
    expect(a.length).toBeGreaterThanOrEqual(8);
    expect(a.length).toBeLessThanOrEqual(100);
    expect(b).not.toBe(a);
  });

  it("loads an action with the verified session header (happy path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () => jsonResponse(ACTION_BODY));
    const res = await loadAction(BASE, "action-1", { sessionToken: TOKEN, fetcher: fetchImpl });
    expect(res.ok).toBe(true);
    if (!res.ok) throw new Error("expected ok");
    expect(res.action.recipient).toBe("Sunshine Laundry (sandbox merchant)");
    expect(res.action.fields.area.value).toBe("JLT Cluster S");
    expect(fetchImpl).toHaveBeenCalledTimes(1);
    expect(fetchImpl).toHaveBeenCalledWith(
      `${BASE}/api/actions/action-1`,
      expect.objectContaining({ headers: expect.objectContaining({ "X-App-Session": TOKEN }) }),
    );
  });

  it("refuses to call without a session and never fetches (failure path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () => jsonResponse({}));
    const res = await loadAction(BASE, "action-1", { sessionToken: null, fetcher: fetchImpl });
    expect(res.ok).toBe(false);
    expect(fetchImpl).not.toHaveBeenCalled();
  });

  it("approves exactly the shown revision with an Idempotency-Key (happy path)", async () => {
    const submitted = { ...ACTION_BODY, status: "SUBMITTED", evidence: { reference: "DIO-9F2K4A", provenance: "provider_confirmed" } };
    const fetchImpl: Fetcher = jest.fn(async () => jsonResponse(submitted));
    const res = await approveAction(BASE, "action-1", {
      sessionToken: TOKEN,
      snapshot_hash: ACTION_BODY.snapshot_hash,
      revision: 3,
      idempotencyKey: "idem-key-1234",
      fetcher: fetchImpl,
    });
    expect(res.ok).toBe(true);
    if (!res.ok) throw new Error("expected ok");
    expect(res.action.status).toBe("SUBMITTED");
    expect(res.action.evidence).toEqual({ reference: "DIO-9F2K4A", provenance: "provider_confirmed" });
    expect(fetchImpl).toHaveBeenCalledWith(
      `${BASE}/api/actions/action-1/approve`,
      expect.objectContaining({
        method: "POST",
        headers: expect.objectContaining({ "Idempotency-Key": "idem-key-1234", "X-App-Session": TOKEN }),
        body: JSON.stringify({ snapshot_hash: ACTION_BODY.snapshot_hash, revision: 3 }),
      }),
    );
  });

  it("flags a changed draft as 409 so the screen reloads (failure path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () =>
      jsonResponse({ detail: "Draft changed. Review and approve the current details." }, 409),
    );
    const res = await approveAction(BASE, "action-1", {
      sessionToken: TOKEN,
      snapshot_hash: ACTION_BODY.snapshot_hash,
      revision: 3,
      idempotencyKey: "idem-key-1234",
      fetcher: fetchImpl,
    });
    expect(res.ok).toBe(false);
    if (res.ok) throw new Error("expected failure");
    expect(res.status).toBe(409);
    expect(res.changed).toBe(true);
    expect(res.message).toMatch(/changed/i);
  });

  it("returns an ambiguous dispatch as-is with a single call (no automatic resend)", async () => {
    const ambiguous = {
      ...ACTION_BODY,
      status: "UNKNOWN_STATUS",
      blocked_reason: "The provider outcome is unknown. Reconcile it before any retry.",
    };
    const fetchImpl: Fetcher = jest.fn(async () => jsonResponse(ambiguous));
    const res = await approveAction(BASE, "action-1", {
      sessionToken: TOKEN,
      snapshot_hash: ACTION_BODY.snapshot_hash,
      revision: 3,
      idempotencyKey: "idem-key-1234",
      fetcher: fetchImpl,
    });
    expect(res.ok).toBe(true);
    if (!res.ok) throw new Error("expected ok");
    expect(res.action.status).toBe("UNKNOWN_STATUS");
    expect(fetchImpl).toHaveBeenCalledTimes(1);
  });

  it("returns the same task on duplicate track taps (idempotent happy path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () => jsonResponse({ task: TASK_BODY, replayed: true }));
    const first = await trackActionAsTask(BASE, "action-1", { sessionToken: TOKEN, fetcher: fetchImpl });
    const second = await trackActionAsTask(BASE, "action-1", { sessionToken: TOKEN, fetcher: fetchImpl });
    expect(first.ok && second.ok).toBe(true);
    if (!first.ok || !second.ok) throw new Error("expected ok");
    expect(first.task.id).toBe("task-1");
    expect(second.task.id).toBe("task-1");
    expect(second.replayed).toBe(true);
  });

  it("loads a task thread with linked item and events (happy path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () =>
      jsonResponse({
        task: TASK_BODY,
        linked_item: ACTION_BODY,
        events: [{ seq: 1, kind: "created", at: "2026-11-23T08:02:00+00:00", actor: "user" }],
        before_seq: null,
      }),
    );
    const res = await loadTaskThread(BASE, "task-1", { sessionToken: TOKEN, fetcher: fetchImpl });
    expect(res.ok).toBe(true);
    if (!res.ok) throw new Error("expected ok");
    expect(res.thread.task.outcome).toMatch(/Sunshine Laundry/);
    expect(res.thread.linked_item?.id).toBe("action-1");
    expect(res.thread.events).toHaveLength(1);
  });

  it("flags a stale task command as 409 so the thread reloads (failure path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () =>
      jsonResponse({ detail: "This task changed. Reload it before applying your edit." }, 409),
    );
    const res = await sendTaskCommand(BASE, "task-1", {
      sessionToken: TOKEN,
      kind: "pause",
      expected_revision: 1,
      commandKey: "cmd-key-1234",
      fetcher: fetchImpl,
    });
    expect(res.ok).toBe(false);
    if (res.ok) throw new Error("expected failure");
    expect(res.status).toBe(409);
    expect(res.changed).toBe(true);
    expect(fetchImpl).toHaveBeenCalledWith(
      `${BASE}/api/tasks/task-1/commands`,
      expect.objectContaining({
        body: JSON.stringify({ kind: "pause", expected_revision: 1, command_key: "cmd-key-1234" }),
      }),
    );
  });

  it("rejects completion without a result before any fetch (failure path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () => jsonResponse({}));
    const res = await sendTaskCommand(BASE, "task-1", {
      sessionToken: TOKEN,
      kind: "complete",
      expected_revision: 1,
      commandKey: "cmd-key-1234",
      result: "   ",
      fetcher: fetchImpl,
    });
    expect(res.ok).toBe(false);
    expect(fetchImpl).not.toHaveBeenCalled();
  });
});
