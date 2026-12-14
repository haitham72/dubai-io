import fs from "fs";
import os from "os";
import path from "path";
import { describe, expect, it, vi } from "vitest";
import { sendSelectedSessions, type SendSessionsDeps } from "../../electron/main/desktopSync";
import { TokenStore, type TokenVault } from "../../electron/main/ownerHook";

const vault: TokenVault = {
  isEncryptionAvailable: () => true,
  encryptString: (v: string) => Buffer.from(`enc:${v}`, "utf8"),
  decryptString: (b: Buffer) => b.toString("utf8").replace(/^enc:/, ""),
};
const log = { info: () => undefined };
const json = (body: unknown, status = 200) =>
  ({ ok: status < 300, status, json: async () => body }) as Response;

/** Synthetic local session records (redacted day aggregates, never real history). */
const RECORDS = [
  { id: "sess-typography", at: "2026-11-17", text: "Interface typography notes (redacted)" },
  { id: "sess-shorebirds", at: "2026-11-17", text: "Coastal birds reading list (redacted)" },
];

/** Server ingest receipt fixture: POST /api/ingest/desktop/agent_sessions commit shape. */
const measured = (value: number) => ({ value, provenance: "provider_confirmed", as_of: "2026-11-24T00:00:00+04:00" });
const RECEIPT = {
  source: "agent_sessions",
  records_added: measured(1),
  records_already_seen: measured(1),
  jobs_enqueued: measured(1),
  held_back: measured(0),
};

function signedIn() {
  const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "dubai-send-")), "creds.bin");
  const store = new TokenStore(vault, log, file);
  store.saveCredentials({
    sessionToken: "sess-S", sessionId: "sid-S", deviceToken: "dev-S",
    tmTokenId: "t-S", userId: "uid-S", displayName: null, email: null,
  });
  return store;
}

function deps(overrides: Partial<SendSessionsDeps> = {}): SendSessionsDeps {
  return {
    tokens: signedIn(), apiBaseUrl: "http://127.0.0.1:8000",
    ids: ["sess-typography", "sess-shorebirds"], records: RECORDS, ...overrides,
  };
}

describe("selected sessions send", () => {
  it("posts only the selected records and returns the server receipt", async () => {
    const requests: { url: string; headers: Record<string, string>; body: string }[] = [];
    const fetchImpl = (async (url: string, init?: RequestInit) => {
      requests.push({ url, headers: init?.headers as Record<string, string>, body: String(init?.body) });
      return json(RECEIPT);
    }) as unknown as typeof fetch;
    const receipt = await sendSelectedSessions({ ...deps(), ids: ["sess-shorebirds"], fetchImpl });
    expect(receipt).toEqual({ sent: 2, records_added: 1 });
    expect(requests.map((r) => r.url)).toEqual(["http://127.0.0.1:8000/api/ingest/desktop/agent_sessions"]);
    expect(requests[0].headers["X-App-Session"]).toBe("sess-S");
    expect(requests[0].headers["X-Memory-Device-Token"]).toBe("dev-S");
    expect(JSON.parse(requests[0].body)).toEqual({ records: [RECORDS[1]] });
  });

  it("sends nothing when signed out or when no selected id matches locally", async () => {
    const fetchImpl = vi.fn() as unknown as typeof fetch;
    const file = path.join(fs.mkdtempSync(path.join(os.tmpdir(), "dubai-send-")), "creds.bin");
    await expect(sendSelectedSessions(deps({ tokens: new TokenStore(vault, log, file), fetchImpl }))).rejects.toThrow(
      /Sign in required/,
    );
    await expect(sendSelectedSessions(deps({ ids: ["sess-missing"], fetchImpl }))).rejects.toThrow(
      /not found locally/,
    );
    expect(fetchImpl).not.toHaveBeenCalled();
  });

  it("returns no receipt when the server refuses or omits the receipt", async () => {
    const refused = (async () => json({}, 403)) as unknown as typeof fetch;
    await expect(sendSelectedSessions(deps({ fetchImpl: refused }))).rejects.toThrow(/consent/i);
    const noReceipt = (async () => json({ source: "agent_sessions" })) as unknown as typeof fetch;
    await expect(sendSelectedSessions(deps({ fetchImpl: noReceipt }))).rejects.toThrow(/did not return an ingest receipt/);
  });
});
