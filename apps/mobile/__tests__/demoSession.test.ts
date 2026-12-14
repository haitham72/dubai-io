import {
  DEMO_SESSION_STORE_KEY,
  __resetDemoSessionCacheForTests,
  clearDemoSession,
  getDemoSession,
} from "../src/lib/demoSession";
import { DEMO_BASE, DEMO_TOKEN, demoSessionBody, jsonResponse, makeDemoStorage, makeFetchStub } from "./demoFixtures";

beforeEach(() => {
  __resetDemoSessionCacheForTests();
});

describe("demo session cache", () => {
  it("mints once and reuses the cached session within the process", async () => {
    const { calls, fetchImpl } = makeFetchStub(({ url }) => {
      if (url.endsWith("/api/demo/session")) return jsonResponse(demoSessionBody());
      return jsonResponse({}, 404);
    });
    const storage = makeDemoStorage();

    const first = await getDemoSession(DEMO_BASE, { fetchImpl, storage });
    const second = await getDemoSession(DEMO_BASE, { fetchImpl, storage });
    expect(first?.sessionToken).toBe(DEMO_TOKEN);
    expect(first?.displayName).toBe("Amir");
    expect(second).toEqual(first);
    expect(calls.filter((c) => c.url.endsWith("/api/demo/session"))).toHaveLength(1);
    expect(storage.dump()[DEMO_SESSION_STORE_KEY]).toContain(DEMO_TOKEN);
  });

  it("survives reopen from the persistent store without re-minting", async () => {
    const { calls, fetchImpl } = makeFetchStub(({ url }) => {
      if (url.endsWith("/api/demo/session")) return jsonResponse(demoSessionBody());
      return jsonResponse({}, 404);
    });
    const storage = makeDemoStorage();
    await getDemoSession(DEMO_BASE, { fetchImpl, storage });

    __resetDemoSessionCacheForTests();
    const reopened = await getDemoSession(DEMO_BASE, { fetchImpl, storage });
    expect(reopened?.sessionToken).toBe(DEMO_TOKEN);
    expect(calls.filter((c) => c.url.endsWith("/api/demo/session"))).toHaveLength(1);
  });

  it("re-mints when the cached session is expired", async () => {
    const { calls, fetchImpl } = makeFetchStub(({ url }) => {
      if (url.endsWith("/api/demo/session")) return jsonResponse(demoSessionBody());
      return jsonResponse({}, 404);
    });
    const storage = makeDemoStorage();
    await storage.set(
      DEMO_SESSION_STORE_KEY,
      JSON.stringify({ ...demoSessionBody(), session_token: "cs_stale", expires_at: "2020-01-01T00:00:00Z" }),
    );

    const fresh = await getDemoSession(DEMO_BASE, { fetchImpl, storage });
    expect(fresh?.sessionToken).toBe(DEMO_TOKEN);
    expect(calls.filter((c) => c.url.endsWith("/api/demo/session"))).toHaveLength(1);
  });

  it("re-mints when the cached session is corrupt", async () => {
    const { calls, fetchImpl } = makeFetchStub(({ url }) => {
      if (url.endsWith("/api/demo/session")) return jsonResponse(demoSessionBody());
      return jsonResponse({}, 404);
    });
    const storage = makeDemoStorage();
    await storage.set(DEMO_SESSION_STORE_KEY, "{not-json");

    const fresh = await getDemoSession(DEMO_BASE, { fetchImpl, storage });
    expect(fresh?.sessionToken).toBe(DEMO_TOKEN);
    expect(calls.filter((c) => c.url.endsWith("/api/demo/session"))).toHaveLength(1);
  });

  it("returns null without caching when the server refuses or is unreachable", async () => {
    const refused = makeFetchStub(() => jsonResponse({ detail: { message: "no" } }, 503));
    const storage = makeDemoStorage();
    expect(await getDemoSession(DEMO_BASE, { fetchImpl: refused.fetchImpl, storage })).toBeNull();
    expect(storage.dump()[DEMO_SESSION_STORE_KEY]).toBeUndefined();

    const unreachable = makeFetchStub(() => {
      throw new Error("ECONNREFUSED");
    });
    expect(await getDemoSession(DEMO_BASE, { fetchImpl: unreachable.fetchImpl, storage })).toBeNull();
  });

  it("returns null without fetching when no API base URL is set", async () => {
    const { calls, fetchImpl } = makeFetchStub(() => jsonResponse(demoSessionBody()));
    expect(await getDemoSession("  ", { fetchImpl, storage: makeDemoStorage() })).toBeNull();
    expect(calls).toHaveLength(0);
  });

  it("clearDemoSession drops both the memory and persistent caches", async () => {
    const { calls, fetchImpl } = makeFetchStub(({ url }) => {
      if (url.endsWith("/api/demo/session")) return jsonResponse(demoSessionBody());
      return jsonResponse({}, 404);
    });
    const storage = makeDemoStorage();
    await getDemoSession(DEMO_BASE, { fetchImpl, storage });
    await clearDemoSession(DEMO_BASE, storage);

    expect(storage.dump()[DEMO_SESSION_STORE_KEY]).toBeUndefined();
    await getDemoSession(DEMO_BASE, { fetchImpl, storage });
    expect(calls.filter((c) => c.url.endsWith("/api/demo/session"))).toHaveLength(2);
  });
});
