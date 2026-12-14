import React from "react";
import { fireEvent, render, waitFor } from "@testing-library/react-native";
import { ApprovalScreen } from "../src/features/tasks/ApprovalScreen";
import type { Fetcher } from "../src/features/tasks/tasksApi";

const BASE = "http://192.168.1.20:8000";
const TOKEN = "session-token-synth";
const SNAPSHOT = "ab".repeat(32);

function jsonResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response;
}

const AWAITING = {
  id: "action-1",
  capability_id: "order.request",
  recipient: "Sunshine Laundry (sandbox merchant)",
  effect: "Send this fixed-price order to the merchant; no payment",
  fixed_total_aed: "45.00",
  fields: {
    area: { value: "JLT Cluster S", provenance: "user_supplied" },
    deadline: { value: "Tomorrow 09:00", provenance: "user_supplied" },
  },
  revision: 3,
  snapshot_hash: SNAPSHOT,
  missing: [],
  status: "AWAITING_APPROVAL",
  execution_available: true,
  blocked_reason: null,
  evidence: null,
};

const SUBMITTED = {
  ...AWAITING,
  status: "SUBMITTED",
  evidence: { reference: "DIO-9F2K4A", provenance: "provider_confirmed" },
};

/** Route fetch calls by method + path suffix. */
function routerFetch(routes: Record<string, (init?: RequestInit) => Response | Promise<Response>>): Fetcher {
  const calls: Array<{ url: string; init?: RequestInit }> = [];
  const impl = (async (url: string, init?: RequestInit) => {
    calls.push({ url, init });
    const key = `${init?.method ?? "GET"} ${url.split(BASE)[1] ?? url}`;
    const handler = routes[key];
    if (!handler) throw new Error(`unexpected fetch: ${key}`);
    return handler(init);
  }) as Fetcher & { calls: typeof calls };
  impl.calls = calls;
  return impl;
}

describe("ApprovalScreen", () => {
  it("renders demo fixtures with a Demo data pill and sends nothing (demo path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () => {
      throw new Error("must not fetch in demo");
    });
    const view = await render(
      <ApprovalScreen actionId="action-synth-laundry-1" demo fetchImpl={fetchImpl} />,
    );
    expect(view.getByText("Approval")).toBeTruthy();
    expect(view.getByText("Demo data")).toBeTruthy();
    expect(view.getByText("With Sunshine Laundry (sandbox merchant)")).toBeTruthy();
    expect(view.getByText("JLT Cluster S")).toBeTruthy();
    expect(view.getByText("Exactly these fields get shared")).toBeTruthy();

    await fireEvent.press(view.getByTestId("approval-approve"));
    expect(view.getByTestId("approval-notice")).toBeTruthy();
    expect(view.getByText(/Demo data — nothing was sent/)).toBeTruthy();
    expect(fetchImpl).not.toHaveBeenCalled();
  });

  it("approves the shown revision once and shows the provider reference (happy path)", async () => {
    const fetchImpl = routerFetch({
      "GET /api/actions/action-1": () => jsonResponse(AWAITING),
      "POST /api/actions/action-1/approve": (init) => {
        expect(init?.headers).toMatchObject({ "Idempotency-Key": "fixed-key-1", "X-App-Session": TOKEN });
        expect(init?.body).toBe(JSON.stringify({ snapshot_hash: SNAPSHOT, revision: 3 }));
        return jsonResponse(SUBMITTED);
      },
      "POST /api/tasks/from-action": () => jsonResponse({ task: { id: "task-1", outcome: "Follow up", revision: 1, status: "WAITING_USER" }, replayed: false }),
    });
    const onOpenTask = jest.fn();
    const view = await render(
      <ApprovalScreen
        actionId="action-1"
        apiBaseUrl={BASE}
        sessionToken={TOKEN}
        demo={false}
        fetchImpl={fetchImpl}
        keyFactory={() => "fixed-key-1"}
        onOpenTask={onOpenTask}
      />,
    );
    expect(await view.findByText("With Sunshine Laundry (sandbox merchant)")).toBeTruthy();
    expect(view.queryByText("Demo data")).toBeNull();

    // Duplicate taps while the approval is in flight collapse to one request.
    const approve = view.getByTestId("approval-approve");
    await fireEvent.press(approve);
    await fireEvent.press(approve);
    await waitFor(() => {
      expect(view.getByTestId("approval-evidence")).toBeTruthy();
    });
    expect(view.getByTestId("approval-notice")).toBeTruthy();
    const approveCalls = (fetchImpl as unknown as { calls: Array<{ url: string }> }).calls.filter((c) =>
      c.url.endsWith("/approve"),
    );
    expect(approveCalls).toHaveLength(1);

    // Track twice: the server returns the same task both times.
    await fireEvent.press(view.getByTestId("approval-track"));
    await waitFor(() => {
      expect(view.getByText(/Duplicate taps return this same task/)).toBeTruthy();
    });
    await fireEvent.press(view.getByTestId("approval-open-task"));
    expect(onOpenTask).toHaveBeenCalledWith("task-1");
  });

  it("reloads and asks for review when the draft changed (failure path)", async () => {
    let gets = 0;
    const fetchImpl = routerFetch({
      "GET /api/actions/action-1": () => {
        gets += 1;
        return jsonResponse(gets === 1 ? AWAITING : { ...AWAITING, revision: 4, fields: { ...AWAITING.fields, note: { value: "Three shirts", provenance: "user_supplied" } } });
      },
      "POST /api/actions/action-1/approve": () =>
        jsonResponse({ detail: "Draft changed. Review and approve the current details." }, 409),
    });
    const view = await render(
      <ApprovalScreen
        actionId="action-1"
        apiBaseUrl={BASE}
        sessionToken={TOKEN}
        demo={false}
        fetchImpl={fetchImpl}
        keyFactory={() => "fixed-key-1"}
      />,
    );
    expect(await view.findByText("With Sunshine Laundry (sandbox merchant)")).toBeTruthy();
    await fireEvent.press(view.getByTestId("approval-approve"));
    await waitFor(() => {
      expect(view.getByText(/changed since it was shown/)).toBeTruthy();
    });
    // Latest revision reloaded and shown; no approval was recorded.
    expect(view.getByText(/revision 4/)).toBeTruthy();
    expect(view.getByText("Three shirts")).toBeTruthy();
    expect(view.queryByText(/Reference DIO/)).toBeNull();
  });

  it("keeps Draft/Blocked unapprovable with the blocker shown (failure path)", async () => {
    const blocked = {
      ...AWAITING,
      id: "action-rta",
      capability_id: "recovery.rta",
      recipient: "RTA lost & found",
      fixed_total_aed: null,
      status: "BLOCKED",
      execution_available: false,
      blocked_reason: "RTA reporting integration is unavailable. Your report is saved; nothing has been filed.",
    };
    const fetchImpl = routerFetch({
      "GET /api/actions/action-rta": () => jsonResponse(blocked),
    });
    const view = await render(
      <ApprovalScreen
        actionId="action-rta"
        apiBaseUrl={BASE}
        sessionToken={TOKEN}
        demo={false}
        fetchImpl={fetchImpl}
      />,
    );
    expect(await view.findByText("With RTA lost & found")).toBeTruthy();
    expect(view.getByText(/nothing has been filed/)).toBeTruthy();
    const approve = view.getByTestId("approval-approve");
    expect(approve.props.accessibilityState).toMatchObject({ disabled: true });
    await fireEvent.press(approve);
    expect(view.queryByTestId("approval-evidence")).toBeNull();
  });

  it("shows UNKNOWN_STATUS with no automatic resend (failure path)", async () => {
    let approveCalls = 0;
    const fetchImpl = routerFetch({
      "GET /api/actions/action-1": () => jsonResponse(AWAITING),
      "POST /api/actions/action-1/approve": () => {
        approveCalls += 1;
        return jsonResponse({
          ...AWAITING,
          status: "UNKNOWN_STATUS",
          blocked_reason: "The provider outcome is unknown. Reconcile it before any retry.",
        });
      },
    });
    const view = await render(
      <ApprovalScreen
        actionId="action-1"
        apiBaseUrl={BASE}
        sessionToken={TOKEN}
        demo={false}
        fetchImpl={fetchImpl}
        keyFactory={() => "fixed-key-1"}
      />,
    );
    expect(await view.findByText("With Sunshine Laundry (sandbox merchant)")).toBeTruthy();
    await fireEvent.press(view.getByTestId("approval-approve"));
    await waitFor(() => {
      expect(view.getByTestId("approval-unknown-banner")).toBeTruthy();
    });
    expect(view.getByTestId("approval-notice")).toBeTruthy();
    expect(approveCalls).toBe(1);
    // The approve button is gone/disabled for an ambiguous outcome: no second dispatch path.
    expect(view.getByTestId("approval-approve").props.accessibilityState).toMatchObject({ disabled: true });
  });
});
