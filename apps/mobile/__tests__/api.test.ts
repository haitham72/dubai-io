import {
  getTodayFeed,
  isIngestConfirmed,
  localhostWarning,
  postChatTurn,
  postMemoryChatTurn,
  requestDemoSession,
} from "../src/lib/api";
import { DEMO_BASE, DEMO_TOKEN, demoFeedBody, demoSessionBody } from "./demoFixtures";

function jsonResponse(body: unknown, ok = true): Response {
  return {
    ok,
    status: ok ? 200 : 500,
    json: async () => body,
  } as Response;
}

describe("API client", () => {
  it("warns on localhost and accepts a LAN address", () => {
    expect(localhostWarning("http://localhost:8000")).toMatch(/localhost/i);
    expect(localhostWarning("http://127.0.0.1:8000")).toMatch(/localhost/i);
    expect(localhostWarning("http://192.168.1.20:8000")).toBeNull();
  });

  it("falls back to demo data when the backend is unreachable and does not confirm ingest", async () => {
    const fetchImpl = jest.fn(async () => {
      throw new Error("ECONNREFUSED");
    });
    const turn = await postMemoryChatTurn(
      "http://192.168.1.20:8000",
      { ownerId: "karim", text: "hello", demo: true },
      { fetchImpl: fetchImpl as unknown as typeof fetch },
    );
    expect(turn.demo).toBe(true);
    expect(turn.ok).toBe(false);
    expect(turn.applied).toBe(false);
    expect(isIngestConfirmed(turn, { demo: turn.demo, httpOk: false })).toBe(false);
    expect(turn.reply).toMatch(/demo data/i);
  });

  it("confirms ingest only from an applied or ok response", async () => {
    const fetchImpl = jest.fn(async () =>
      jsonResponse({
        ok: true,
        applied: true,
        applied_fact_ids: ["fact-1"],
        reply: "Stored.",
        trust: "T1",
        topic: "gaming/preferences",
      }),
    );
    const turn = await postMemoryChatTurn(
      "http://192.168.1.20:8000",
      { ownerId: "karim", text: "remember gaming" },
      { fetchImpl: fetchImpl as unknown as typeof fetch },
    );
    expect(turn.demo).toBe(false);
    expect(turn.applied).toBe(true);
    expect(isIngestConfirmed(turn, { demo: false, httpOk: true })).toBe(true);

    const rejected = await postMemoryChatTurn(
      "http://192.168.1.20:8000",
      { ownerId: "karim", text: "nope" },
      { fetchImpl: (async () => jsonResponse({ ok: false }, false)) as unknown as typeof fetch },
    );
    expect(rejected.demo).toBe(false);
    expect(rejected.ok).toBe(false);
    expect(isIngestConfirmed(rejected, { demo: false, httpOk: false })).toBe(false);
  });
});

describe("R3.1(c) server-driven demo flags", () => {
  it("marks the Today feed demo only when the server says so", async () => {
    const demoFetch = (async () => jsonResponse(demoFeedBody(true))) as unknown as typeof fetch;
    const flagged = await getTodayFeed(DEMO_BASE, { sessionToken: DEMO_TOKEN }, { fetchImpl: demoFetch });
    expect(flagged.status).toBe("ok");
    expect(flagged.demo).toBe(true);
    expect(flagged.cards.length).toBeGreaterThan(0);
    expect(flagged.cards.every((c) => c.demo)).toBe(true);

    const plainFetch = (async () =>
      jsonResponse({ ...demoFeedBody(false), demo: undefined })) as unknown as typeof fetch;
    const plain = await getTodayFeed(DEMO_BASE, { sessionToken: "tok-A" }, { fetchImpl: plainFetch });
    expect(plain.demo).toBe(false);
    expect(plain.cards.every((c) => !c.demo)).toBe(true);
  });

  it("surfaces the chat turn demo flag instead of forcing it false", async () => {
    const demoFetch = (async () =>
      jsonResponse({ ok: true, applied: true, reply: "Demo reply.", citations: [], demo: true })) as unknown as typeof fetch;
    const turn = await postChatTurn(DEMO_BASE, { text: "hi", sessionToken: DEMO_TOKEN }, { fetchImpl: demoFetch });
    expect(turn.ok).toBe(true);
    expect(turn.demo).toBe(true);

    const realFetch = (async () =>
      jsonResponse({ ok: true, applied: true, reply: "Real reply.", citations: [] })) as unknown as typeof fetch;
    const real = await postChatTurn(DEMO_BASE, { text: "hi", sessionToken: "tok-A" }, { fetchImpl: realFetch });
    expect(real.demo).toBe(false);
  });

  it("requests a demo session and throws honestly on failure", async () => {
    const okFetch = (async () => jsonResponse(demoSessionBody())) as unknown as typeof fetch;
    const session = await requestDemoSession(DEMO_BASE, { fetchImpl: okFetch });
    expect(session.sessionToken).toBe(DEMO_TOKEN);
    expect(session.displayName).toBe("Amir");

    const badFetch = (async () => jsonResponse({ detail: { message: "bridge down" } }, false)) as unknown as typeof fetch;
    await expect(requestDemoSession(DEMO_BASE, { fetchImpl: badFetch })).rejects.toThrow(/bridge down/);

    const incompleteFetch = (async () => jsonResponse({ demo: true })) as unknown as typeof fetch;
    await expect(requestDemoSession(DEMO_BASE, { fetchImpl: incompleteFetch })).rejects.toThrow(/incomplete/);

    await expect(requestDemoSession("  ")).rejects.toThrow(/API Server URL/);
  });
});
