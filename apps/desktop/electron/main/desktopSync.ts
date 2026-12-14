import type { DesktopCredentials, TokenStore } from "./ownerHook";
import type { SyncRecord } from "./localReader";
import type { SyncSource } from "./continuousSync";

export type UploadKind = "browser" | "agent_sessions";

export interface DesktopSyncResult {
  signedIn: boolean;
  uploaded: number;
  errors: { source: string; message: string }[];
}

export interface DesktopSyncDeps {
  tokens: TokenStore;
  apiBaseUrl: string;
  enabledSources: SyncSource[];
  collect: (source: SyncSource) => Promise<SyncRecord[]>;
  fetchImpl?: typeof fetch;
  seen?: Set<string>;
}

const BATCH = 500;

export function uploadKindFor(source: SyncSource): UploadKind {
  return source === "chrome" || source === "edge" ? "browser" : "agent_sessions";
}

export function uploadErrorMessage(status: number): string {
  if (status === 401) return "Session expired. Sign in again.";
  if (status === 403 || status === 409) return "Turn on consent for this source in Connect first.";
  if (status >= 500) return "Server error. Nothing was imported.";
  return `Upload refused (${status}).`;
}

export interface SendSessionsReceipt {
  sent: number;
  records_added: number;
}

export interface SendSessionsDeps {
  tokens: TokenStore;
  apiBaseUrl: string;
  ids: string[];
  records: SyncRecord[];
  fetchImpl?: typeof fetch;
}

/** Receipt numbers arrive wrapped as {value, provenance, as_of}; unwrap for display. */
export function receiptNumber(v: unknown): number | null {
  const n = typeof v === "number" ? v : (v as { value?: unknown } | null)?.value;
  return typeof n === "number" && Number.isInteger(n) && n >= 0 ? n : null;
}

/**
 * Posts only the user-selected session records and returns the server's ingest
 * receipt. Throws — never a receipt — when sign-in, the local match, the upload,
 * or the receipt itself is unverified, so the renderer shows "Sent" only after
 * a real receipt (rule 1).
 */
export async function sendSelectedSessions(deps: SendSessionsDeps): Promise<SendSessionsReceipt> {
  if (!deps.tokens.authStatus().signedIn) throw new Error("Sign in required");
  const wanted = new Set(deps.ids);
  const batch = deps.records.filter((r) => wanted.has(r.id));
  if (batch.length === 0) throw new Error("Selected sessions were not found locally. Nothing was sent.");
  let creds: DesktopCredentials | null = null;
  deps.tokens.withCredentials((c) => {
    creds = { ...c };
  });
  const c = creds as DesktopCredentials | null;
  if (!c) throw new Error("Sign in required");
  const fetchImpl = deps.fetchImpl ?? fetch;
  const res = await fetchImpl(`${deps.apiBaseUrl.replace(/\/$/, "")}/api/ingest/desktop/agent_sessions`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json",
      "X-App-Session": c.sessionToken,
      "X-Memory-Device-Token": c.deviceToken,
    },
    body: JSON.stringify({ records: batch }),
  });
  if (!res.ok) throw new Error(uploadErrorMessage(res.status));
  let receipt: Record<string, unknown>;
  try {
    receipt = (await res.json()) as Record<string, unknown>;
  } catch {
    throw new Error("The server did not return an ingest receipt. Nothing was confirmed sent.");
  }
  const added = receiptNumber(receipt?.records_added);
  const seen = receiptNumber(receipt?.records_already_seen);
  if (added === null || seen === null) {
    throw new Error("The server did not return an ingest receipt. Nothing was confirmed sent.");
  }
  return { sent: added + seen, records_added: added };
}

/**
 * Posts redacted local records through apps/api (the single gateway) as the signed-in owner.
 * Uses the owner-scoped, revocable memory-device-token; ids are stable so repeats add nothing.
 */
export async function runDesktopSync(deps: DesktopSyncDeps): Promise<DesktopSyncResult> {
  const result: DesktopSyncResult = { signedIn: false, uploaded: 0, errors: [] };
  if (!deps.tokens.authStatus().signedIn) {
    result.errors.push({ source: "all", message: "Sign in required" });
    return result;
  }
  result.signedIn = true;
  const fetchImpl = deps.fetchImpl ?? fetch;
  const base = deps.apiBaseUrl.replace(/\/$/, "");
  const seen = deps.seen ?? new Set<string>();
  let creds: DesktopCredentials | null = null;
  deps.tokens.withCredentials((c) => {
    creds = { ...c };
  });
  const c = creds as DesktopCredentials | null;
  if (!c) return result;

  for (const source of deps.enabledSources) {
    try {
      const records = (await deps.collect(source)).filter((r) => !seen.has(r.id));
      for (let i = 0; i < records.length; i += BATCH) {
        const batch = records.slice(i, i + BATCH);
        const res = await fetchImpl(`${base}/api/ingest/desktop/${uploadKindFor(source)}`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            Accept: "application/json",
            "X-App-Session": c.sessionToken,
            "X-Memory-Device-Token": c.deviceToken,
          },
          body: JSON.stringify({ records: batch }),
        });
        if (!res.ok) {
          result.errors.push({ source, message: uploadErrorMessage(res.status) });
          break;
        }
        for (const r of batch) seen.add(r.id);
        result.uploaded += batch.length;
      }
    } catch (err) {
      result.errors.push({ source, message: err instanceof Error ? err.message : "Sync failed" });
    }
  }
  return result;
}
