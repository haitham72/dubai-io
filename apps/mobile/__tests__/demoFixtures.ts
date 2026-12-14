import type { DemoSessionStorage } from "../src/lib/demoSession";

/** Shared fixtures for R3.1(c) demo-mode client tests. Synthetic only, no real data. */

export const DEMO_BASE = "http://192.168.1.20:8000";
export const DEMO_TOKEN = "cs_quest_DEMO-SYNTHETIC";
export const DEMO_USER_ID = "0d0e0000-de00-4d00-8000-000000000000";
export const REAL_TOKEN = "tok-REAL-OWNER";

export function demoSessionBody() {
  return {
    demo: true,
    user_id: DEMO_USER_ID,
    session_id: "sess-demo-1",
    session_token: DEMO_TOKEN,
    app_id: "quest",
    capabilities: ["quest:chat", "memory:read:owner"],
    display_name: "Amir",
    expires_at: "2027-12-14T12:00:00Z",
    seeded: 3,
    skipped: 0,
  };
}

export interface FeedCardSeed {
  id: string;
  title: string;
  interest?: string;
  category?: string;
  because?: string;
  provenance?: string;
}

export function demoFeedBody(demo: boolean, cards: FeedCardSeed[] = [{ id: "demo-card-1", title: "Pour-Over Dripper Set" }]) {
  return {
    owner_id: DEMO_USER_ID,
    as_of: "2026-12-14T08:00:00Z",
    cached: false,
    interests: [{ id: "s1", label: "Specialty Coffee", kind: "subject", confirmed: true, salience: 0.8 }],
    cards: cards.map((c) => ({
      id: c.id,
      interest: c.interest ?? "Specialty Coffee",
      category: c.category ?? "shopping",
      title: c.title,
      subtitle: "AED 149 · 4.7★",
      image_url: null,
      source: "Amazon.ae",
      url: "https://www.amazon.ae/dp/B00DRIPPER",
      provenance: c.provenance ?? "provider_confirmed",
      as_of: "2026-12-14T08:00:00Z",
      because: c.because ?? "Because: Confirmed interest Specialty Coffee",
    })),
    empty_reason: null,
    provenance: "provider_confirmed",
    demo,
  };
}

export function jsonResponse(body: unknown, status = 200): Response {
  return { ok: status >= 200 && status < 300, status, json: async () => body } as Response;
}

export interface RecordedCall {
  url: string;
  method: string;
  sessionHeader: string | null;
  body: string | null;
}

export function makeDemoStorage(): DemoSessionStorage & { dump: () => Record<string, string> } {
  const store = new Map<string, string>();
  return {
    get: async (key: string) => store.get(key) ?? null,
    set: async (key: string, value: string) => {
      store.set(key, value);
    },
    del: async (key: string) => {
      store.delete(key);
    },
    dump: () => Object.fromEntries(store),
  };
}

/** fetchImpl stub that routes by URL suffix and records every call. */
export function makeFetchStub(handler: (call: { url: string; method: string; headers: Record<string, string>; body: string | null }) => Response | Promise<Response>) {
  const calls: RecordedCall[] = [];
  const fetchImpl = jest.fn(async (url: string, init?: RequestInit) => {
    const headers = (init?.headers ?? {}) as Record<string, string>;
    const bodyText = typeof init?.body === "string" ? init.body : init?.body == null ? null : String(init.body);
    calls.push({
      url,
      method: String(init?.method ?? "GET").toUpperCase(),
      sessionHeader: headers["X-App-Session"] ?? null,
      body: bodyText,
    });
    return handler({ url, method: String(init?.method ?? "GET").toUpperCase(), headers, body: bodyText });
  });
  return { calls, fetchImpl: fetchImpl as unknown as typeof fetch };
}
