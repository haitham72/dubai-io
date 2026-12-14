import React from "react";
import { Dimensions, StyleSheet } from "react-native";
import { render, waitFor } from "@testing-library/react-native";
import { cardViewportWidth } from "@dubai-io/design-tokens";
import { TodayView } from "../src/components/TodayView";
import { __resetDemoSessionCacheForTests } from "../src/lib/demoSession";
import {
  DEMO_BASE,
  DEMO_TOKEN,
  REAL_TOKEN,
  demoFeedBody,
  demoSessionBody,
  jsonResponse,
  makeDemoStorage,
  makeFetchStub,
} from "./demoFixtures";

const STATIC_TEXTS = ["Dubai · Monday, 23 Nov", "Watch Recap", "Your Weekly Recap"];

function demoBackend() {
  return makeFetchStub(({ url, headers }) => {
    if (url.endsWith("/api/demo/session")) return jsonResponse(demoSessionBody());
    if (url.endsWith("/api/today")) {
      if (headers["X-App-Session"] !== DEMO_TOKEN) return jsonResponse({ detail: "invalid" }, 401);
      return jsonResponse(demoFeedBody(true));
    }
    return jsonResponse({}, 404);
  });
}

beforeEach(() => {
  __resetDemoSessionCacheForTests();
});

describe("Today in demo mode (R3.1c: live fetch on the synthetic owner)", () => {
  it("fetches the live demo feed and labels every card with server-driven Demo data", async () => {
    const { calls, fetchImpl } = demoBackend();
    const storage = makeDemoStorage();
    const view = await render(
      <TodayView onOpenSettings={() => undefined} demo apiBaseUrl={DEMO_BASE} fetchImpl={fetchImpl} demoStorage={storage} />,
    );

    await waitFor(() => expect(view.getByText("Pour-Over Dripper Set")).toBeTruthy());
    expect(view.getByText("Good morning, Amir")).toBeTruthy();
    expect(view.getByText("Demo")).toBeTruthy();
    // Screen-level pill plus one per card: the label survives the live path.
    expect(view.getAllByText("Demo data").length).toBeGreaterThanOrEqual(2);
    expect(view.getByText(/Because: Confirmed interest Specialty Coffee/)).toBeTruthy();

    const urls = calls.map((c) => `${c.method} ${c.url}`);
    expect(urls).toContain(`POST ${DEMO_BASE}/api/demo/session`);
    expect(urls).toContain(`GET ${DEMO_BASE}/api/today`);
    const todayCalls = calls.filter((c) => c.url.endsWith("/api/today"));
    expect(todayCalls.length).toBeGreaterThan(0);
    expect(todayCalls.every((c) => c.sessionHeader === DEMO_TOKEN)).toBe(true);

    const card = view.getByTestId("today-card-demo-card-1");
    const style = StyleSheet.flatten(card.props.style);
    expect(style.aspectRatio).toBeCloseTo(3 / 4);
    expect(style.width).toBe(Math.round(Dimensions.get("window").width * cardViewportWidth));
    expect(style.shadowOpacity).toBe(0);
    expect(style.elevation).toBe(0);
  });

  it("keeps the Demo data label across reopen without re-minting the demo session", async () => {
    const { calls, fetchImpl } = demoBackend();
    const storage = makeDemoStorage();

    const first = await render(
      <TodayView onOpenSettings={() => undefined} demo apiBaseUrl={DEMO_BASE} fetchImpl={fetchImpl} demoStorage={storage} />,
    );
    await waitFor(() => expect(first.getByText("Pour-Over Dripper Set")).toBeTruthy());
    expect(first.getAllByText("Demo data").length).toBeGreaterThan(0);
    await first.unmount();

    // Simulate app reopen: drop only the in-memory cache, keep persistent storage.
    __resetDemoSessionCacheForTests();
    const second = await render(
      <TodayView onOpenSettings={() => undefined} demo apiBaseUrl={DEMO_BASE} fetchImpl={fetchImpl} demoStorage={storage} />,
    );
    await waitFor(() => expect(second.getByText("Pour-Over Dripper Set")).toBeTruthy());
    expect(second.getAllByText("Demo data").length).toBeGreaterThan(0);

    const sessionPosts = calls.filter((c) => c.url.endsWith("/api/demo/session"));
    expect(sessionPosts).toHaveLength(1);
    expect(calls.filter((c) => c.url.endsWith("/api/today"))).toHaveLength(2);
  });

  it("has no static Today branch: demo mount always attempts the live fetch", async () => {
    const { calls, fetchImpl } = demoBackend();
    const view = await render(
      <TodayView onOpenSettings={() => undefined} demo apiBaseUrl={DEMO_BASE} fetchImpl={fetchImpl} demoStorage={makeDemoStorage()} />,
    );
    await waitFor(() => expect(view.getByText("Pour-Over Dripper Set")).toBeTruthy());

    for (const text of STATIC_TEXTS) {
      expect(view.queryByText(text)).toBeNull();
    }
    expect(view.queryByTestId("weekly-recap")).toBeNull();
    expect(calls.some((c) => c.url.endsWith("/api/today"))).toBe(true);
  });

  it("never sends the real session token while demo mode is on", async () => {
    const { calls, fetchImpl } = demoBackend();
    const view = await render(
      <TodayView
        onOpenSettings={() => undefined}
        demo
        apiBaseUrl={DEMO_BASE}
        sessionToken={REAL_TOKEN}
        displayName="Real"
        fetchImpl={fetchImpl}
        demoStorage={makeDemoStorage()}
      />,
    );
    await waitFor(() => expect(view.getByText("Pour-Over Dripper Set")).toBeTruthy());

    expect(calls.length).toBeGreaterThan(0);
    expect(calls.every((c) => c.sessionHeader !== REAL_TOKEN)).toBe(true);
    expect(view.queryByText("Good morning, Real")).toBeNull();
    expect(view.getByText("Good morning, Amir")).toBeTruthy();
  });

  it("shows an honest unavailable state when the demo session fails, without static cards", async () => {
    const { fetchImpl } = makeFetchStub(({ url }) => {
      if (url.endsWith("/api/demo/session")) return jsonResponse({ detail: { message: "boom" } }, 500);
      return jsonResponse({}, 404);
    });
    const view = await render(
      <TodayView onOpenSettings={() => undefined} demo apiBaseUrl={DEMO_BASE} fetchImpl={fetchImpl} demoStorage={makeDemoStorage()} />,
    );
    await waitFor(() => expect(view.getByText(/demo feed is unavailable/i)).toBeTruthy());

    expect(view.queryByTestId("today-live-feed")).toBeNull();
    for (const text of STATIC_TEXTS) {
      expect(view.queryByText(text)).toBeNull();
    }
    // Mode pill still shows: demo mode is on, the feed honestly failed.
    expect(view.getAllByText("Demo data").length).toBeGreaterThan(0);
  });

  it("re-mints once and retries when the cached demo token expired server-side", async () => {
    let todayHits = 0;
    const { calls, fetchImpl } = makeFetchStub(({ url }) => {
      if (url.endsWith("/api/demo/session")) return jsonResponse(demoSessionBody());
      if (url.endsWith("/api/today")) {
        todayHits += 1;
        if (todayHits === 1) return jsonResponse({ detail: "expired" }, 401);
        return jsonResponse(demoFeedBody(true));
      }
      return jsonResponse({}, 404);
    });
    const view = await render(
      <TodayView onOpenSettings={() => undefined} demo apiBaseUrl={DEMO_BASE} fetchImpl={fetchImpl} demoStorage={makeDemoStorage()} />,
    );
    await waitFor(() => expect(view.getByText("Pour-Over Dripper Set")).toBeTruthy());

    expect(calls.filter((c) => c.url.endsWith("/api/demo/session"))).toHaveLength(2);
    expect(calls.filter((c) => c.url.endsWith("/api/today"))).toHaveLength(2);
  });
});

describe("Today in normal mode", () => {
  it("uses the real session and shows no demo pill when the server says demo is false", async () => {
    const { calls, fetchImpl } = makeFetchStub(({ url }) => {
      if (url.endsWith("/api/today")) {
        return jsonResponse(
          demoFeedBody(false, [{ id: "real-card-1", title: "Real owner card", provenance: "provider_confirmed" }]),
        );
      }
      return jsonResponse({}, 404);
    });
    const view = await render(
      <TodayView
        onOpenSettings={() => undefined}
        apiBaseUrl={DEMO_BASE}
        sessionToken={REAL_TOKEN}
        displayName="Real"
        fetchImpl={fetchImpl}
        demoStorage={makeDemoStorage()}
      />,
    );
    await waitFor(() => expect(view.getByText("Real owner card")).toBeTruthy());

    expect(view.getByText("Good morning, Real")).toBeTruthy();
    expect(view.queryByText("Demo data")).toBeNull();
    expect(calls.some((c) => c.url.endsWith("/api/demo/session"))).toBe(false);
    const todayCalls = calls.filter((c) => c.url.endsWith("/api/today"));
    expect(todayCalls).toHaveLength(1);
    expect(todayCalls[0].sessionHeader).toBe(REAL_TOKEN);
  });
});
