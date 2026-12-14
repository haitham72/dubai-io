import React from "react";
import { fireEvent, render, waitFor } from "@testing-library/react-native";
import { TaskThreadScreen } from "../src/features/tasks/TaskThreadScreen";
import type { Fetcher } from "../src/features/tasks/tasksApi";

const BASE = "http://192.168.1.20:8000";
const TOKEN = "session-token-synth";

function jsonResponse(body: unknown, status = 200): Response {
  return {
    ok: status >= 200 && status < 300,
    status,
    json: async () => body,
  } as Response;
}

const LINKED_AWAITING = {
  id: "action-1",
  capability_id: "order.request",
  recipient: "Sunshine Laundry (sandbox merchant)",
  revision: 3,
  snapshot_hash: "ab".repeat(32),
  fields: {},
  missing: [],
  status: "AWAITING_APPROVAL",
  execution_available: true,
  blocked_reason: null,
  evidence: null,
};

const THREAD = {
  task: {
    id: "task-1",
    outcome: "Follow up with Sunshine Laundry (sandbox merchant)",
    next_step: "Wait for the merchant reply.",
    revision: 1,
    status: "WAITING_USER",
    provenance: "user_supplied",
    as_of: "2026-11-23T08:02:00+00:00",
  },
  linked_item: LINKED_AWAITING,
  events: [{ seq: 1, kind: "created", at: "2026-11-23T08:02:00+00:00", actor: "user" }],
  before_seq: null,
};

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

describe("TaskThreadScreen", () => {
  it("renders demo fixtures with Demo data pills and changes nothing (demo path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () => {
      throw new Error("must not fetch in demo");
    });
    const view = await render(<TaskThreadScreen taskId="task-synth-1" demo fetchImpl={fetchImpl} />);
    expect(await view.findByText("Follow up with Sunshine Laundry (sandbox merchant)")).toBeTruthy();
    // Demo pills: the thread itself plus the staged reply event.
    expect(view.getAllByText("Demo data").length).toBeGreaterThanOrEqual(2);
    expect(view.getByText(/staged reply, not a real merchant response/)).toBeTruthy();

    await fireEvent.press(view.getByTestId("task-pause"));
    expect(view.getByText(/Demo data — nothing was changed/)).toBeTruthy();
    expect(fetchImpl).not.toHaveBeenCalled();
  });

  it("loads the thread, opens the approval, and pauses (happy path)", async () => {
    const pausedTask = { ...THREAD.task, revision: 2, status: "PAUSED" };
    let gets = 0;
    const fetchImpl = routerFetch({
      "GET /api/tasks/task-1": () => {
        gets += 1;
        return jsonResponse(gets === 1 ? THREAD : { ...THREAD, task: pausedTask });
      },
      "POST /api/tasks/task-1/commands": (init) => {
        expect(init?.headers).toMatchObject({ "X-App-Session": TOKEN });
        const body = JSON.parse(String(init?.body)) as Record<string, unknown>;
        expect(body).toMatchObject({ kind: "pause", expected_revision: 1 });
        expect(typeof body.command_key).toBe("string");
        expect(String(body.command_key).length).toBeGreaterThanOrEqual(8);
        return jsonResponse({ task: pausedTask, replayed: false });
      },
    });
    const onOpenApproval = jest.fn();
    const view = await render(
      <TaskThreadScreen
        taskId="task-1"
        apiBaseUrl={BASE}
        sessionToken={TOKEN}
        demo={false}
        fetchImpl={fetchImpl}
        keyFactory={() => "cmd-key-1"}
        onOpenApproval={onOpenApproval}
      />,
    );
    expect(await view.findByText("Follow up with Sunshine Laundry (sandbox merchant)")).toBeTruthy();
    expect(view.queryByText("Demo data")).toBeNull();
    expect(view.getByText("Linked: Sunshine Laundry (sandbox merchant)")).toBeTruthy();

    await fireEvent.press(view.getByTestId("task-open-approval"));
    expect(onOpenApproval).toHaveBeenCalledWith("action-1");

    await fireEvent.press(view.getByTestId("task-pause"));
    await waitFor(() => {
      expect(view.getByText(/status: PAUSED/)).toBeTruthy();
    });
    expect(view.getByText("Paused.")).toBeTruthy();
  });

  it("reloads and asks for review when the task changed (failure path)", async () => {
    let gets = 0;
    let commands = 0;
    const fetchImpl = routerFetch({
      "GET /api/tasks/task-1": () => {
        gets += 1;
        return jsonResponse(
          gets === 1 ? THREAD : { ...THREAD, task: { ...THREAD.task, revision: 2, next_step: "Merchant replied." } },
        );
      },
      "POST /api/tasks/task-1/commands": () => {
        commands += 1;
        return jsonResponse({ detail: "This task changed. Reload it before applying your edit." }, 409);
      },
    });
    const view = await render(
      <TaskThreadScreen
        taskId="task-1"
        apiBaseUrl={BASE}
        sessionToken={TOKEN}
        demo={false}
        fetchImpl={fetchImpl}
        keyFactory={() => "cmd-key-1"}
      />,
    );
    expect(await view.findByText("Follow up with Sunshine Laundry (sandbox merchant)")).toBeTruthy();
    await fireEvent.press(view.getByTestId("task-pause"));
    await waitFor(() => {
      expect(view.getByText(/changed since it was shown/)).toBeTruthy();
    });
    expect(view.getByText("Next: Merchant replied.")).toBeTruthy();
    expect(commands).toBe(1);
    expect(gets).toBe(2);
  });

  it("warns against resending for an ambiguous linked item (failure path)", async () => {
    const ambiguous = {
      ...THREAD,
      linked_item: {
        ...LINKED_AWAITING,
        status: "UNKNOWN_STATUS",
        blocked_reason: "The provider outcome is unknown. Reconcile it before any retry.",
      },
    };
    const fetchImpl = routerFetch({
      "GET /api/tasks/task-1": () => jsonResponse(ambiguous),
    });
    const view = await render(
      <TaskThreadScreen
        taskId="task-1"
        apiBaseUrl={BASE}
        sessionToken={TOKEN}
        demo={false}
        fetchImpl={fetchImpl}
      />,
    );
    expect(await view.findByTestId("task-ambiguous-note")).toBeTruthy();
    expect(view.getByText(/never resends on its own/)).toBeTruthy();
    expect(view.queryByTestId("task-open-approval")).toBeNull();
  });

  it("asks for sign-in without fetching when unauthenticated (failure path)", async () => {
    const fetchImpl: Fetcher = jest.fn(async () => {
      throw new Error("must not fetch without a session");
    });
    const view = await render(
      <TaskThreadScreen taskId="task-1" apiBaseUrl={BASE} sessionToken={null} demo={false} fetchImpl={fetchImpl} />,
    );
    expect(await view.findByTestId("task-signin")).toBeTruthy();
    expect(view.getByText(/Sign in on Connect/)).toBeTruthy();
    expect(fetchImpl).not.toHaveBeenCalled();
  });
});
