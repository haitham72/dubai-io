import { requestDemoSession, type DemoSessionResponse, type RequestDeps } from "./api";
import { storageDelete, storageGet, storageSet } from "./auth";

export const DEMO_SESSION_STORE_KEY = "dubaiio.demoSession";

/** Margin before expires_at at which a cached demo session is treated as expired. */
const EXPIRY_SKEW_MS = 60_000;

export interface DemoSessionStorage {
  get: (key: string) => Promise<string | null>;
  set: (key: string, value: string) => Promise<void>;
  del: (key: string) => Promise<void>;
}

const defaultStorage: DemoSessionStorage = {
  get: storageGet,
  set: storageSet,
  del: storageDelete,
};

export interface DemoSession extends DemoSessionResponse {}

function isExpired(expiresAt: string | null, nowMs: number): boolean {
  if (!expiresAt) return false;
  const expMs = Date.parse(expiresAt);
  if (Number.isNaN(expMs)) return true;
  return expMs - EXPIRY_SKEW_MS <= nowMs;
}

function parseCached(raw: string | null): DemoSession | null {
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw) as Partial<DemoSession>;
    if (!parsed.sessionToken || !parsed.sessionId || !parsed.userId) return null;
    return {
      sessionToken: parsed.sessionToken,
      sessionId: parsed.sessionId,
      userId: parsed.userId,
      displayName: parsed.displayName ?? null,
      expiresAt: parsed.expiresAt ?? null,
    };
  } catch {
    return null;
  }
}

// In-memory cache per API base URL so a screen remount does not re-mint;
// the persistent store below is what survives app reopen.
const memoryCache = new Map<string, DemoSession>();

/** For tests only: drop the in-memory cache (persistent store is per-test injected). */
export function __resetDemoSessionCacheForTests(): void {
  memoryCache.clear();
}

export async function clearDemoSession(
  baseUrl: string,
  storage: DemoSessionStorage = defaultStorage,
): Promise<void> {
  memoryCache.delete(baseUrl);
  await storage.del(DEMO_SESSION_STORE_KEY);
}

/**
 * R3.1(c): resolve a demo session for the isolated synthetic owner, reusing the
 * cached one when still valid. Returns null when the API server is unreachable
 * or refuses (caller shows an honest unavailable state; never static cards).
 * The demo token lives under its own store key: the real auth session is never
 * read, written, or sent on this path.
 */
export async function getDemoSession(
  baseUrl: string,
  opts: { fetchImpl?: RequestDeps["fetchImpl"]; timeoutMs?: number; storage?: DemoSessionStorage } = {},
): Promise<DemoSession | null> {
  const trimmed = baseUrl.trim();
  if (!trimmed) return null;
  const storage = opts.storage ?? defaultStorage;
  const nowMs = Date.now();

  const mem = memoryCache.get(trimmed);
  if (mem && !isExpired(mem.expiresAt, nowMs)) return mem;

  const cached = parseCached(await storage.get(DEMO_SESSION_STORE_KEY));
  if (cached) {
    if (!isExpired(cached.expiresAt, nowMs)) {
      memoryCache.set(trimmed, cached);
      return cached;
    }
    await storage.del(DEMO_SESSION_STORE_KEY);
    memoryCache.delete(trimmed);
  }

  let fresh: DemoSessionResponse;
  try {
    fresh = await requestDemoSession(trimmed, { fetchImpl: opts.fetchImpl, timeoutMs: opts.timeoutMs });
  } catch {
    return null;
  }
  const session: DemoSession = { ...fresh };
  memoryCache.set(trimmed, session);
  await storage.set(DEMO_SESSION_STORE_KEY, JSON.stringify(session));
  return session;
}
