/** Task + approval API client (R3.1b). One client behind one approval screen and one task thread.
 *
 * Bound to the real endpoints with the verified principal (X-App-Session, R3.1a):
 * - GET /api/actions/{id} — load the exact snapshot to approve
 * - POST /api/actions/{id}/approve — Idempotency-Key + snapshot_hash + revision; 409 means reload
 * - POST /api/tasks/from-action — idempotent: duplicate taps return the same task
 * - GET /api/tasks/{id} — task thread (task + linked item + events)
 * - POST /api/tasks/{id}/commands — expected_revision + command_key; 409 means reload
 *
 * Rule 1: status only ever comes from the server response. This client never
 * invents Confirmed/Booked/Paid/Filed/Verified/Delivered, and never retries an
 * ambiguous (UNKNOWN_STATUS) dispatch on its own.
 */

export type Fetcher = (url: string, init?: RequestInit) => Promise<Response>;

const defaultFetcher: Fetcher = (url, init) => fetch(url, init);

export type ActionStatus =
  | "DRAFT"
  | "BLOCKED"
  | "AWAITING_APPROVAL"
  | "DISPATCHING"
  | "SUBMITTED"
  | "UNKNOWN_STATUS"
  | "FAILED"
  | "ACCEPTED"
  | "READY"
  | "COMPLETED"
  | "DECLINED"
  | "CANCELLED";

export interface ActionField {
  value: string;
  provenance?: string;
}

export interface ActionEvidence {
  reference: string;
  provenance: string;
}

export interface ActionDetail {
  id: string;
  capability_id?: string;
  recipient?: string;
  effect?: string;
  fixed_total_aed?: string | number | null;
  fields: Record<string, ActionField>;
  revision: number;
  snapshot_hash?: string;
  missing: string[];
  status: ActionStatus;
  execution_available: boolean;
  blocked_reason?: string | null;
  evidence?: ActionEvidence | null;
  demo?: boolean;
  provenance?: string;
  as_of?: string;
}

export type TaskStatus = "WAITING_USER" | "PAUSED" | "CANCELLED" | "COMPLETED";

export interface TaskDetail {
  id: string;
  outcome: string;
  details?: string;
  next_step?: string;
  due_at?: string | null;
  revision: number;
  status: TaskStatus;
  result?: { text: string; provenance: string; as_of: string } | null;
  check_back_at?: string | null;
  provenance?: string;
  as_of?: string;
  updated_at?: string;
  due_state?: string | null;
  demo?: boolean;
}

export interface TaskEvent {
  seq: number;
  kind: string;
  at: string;
  actor?: string;
  text?: string;
  sender?: string;
  provenance?: string;
  fields?: string[];
  choice?: string;
}

export interface TaskDecision {
  action_id: string;
  revision: number;
  source_status: ActionStatus;
  kind: "approve" | "check" | "deadline";
  title: string;
  detail: string;
  snapshot_hash?: string;
  amount_aed?: string | number | null;
}

export interface TaskThread {
  task: TaskDetail;
  linked_item: ActionDetail | null;
  events: TaskEvent[];
  before_seq: number | null;
  decision?: TaskDecision | null;
}

export interface ApiFailure {
  ok: false;
  status: number | null;
  message: string;
  /** True when the server rejected a stale snapshot/revision: reload and review. */
  changed: boolean;
}

export type ActionResult = { ok: true; action: ActionDetail } | ApiFailure;
export type TaskResult = { ok: true; task: TaskDetail; replayed: boolean } | ApiFailure;
export type ThreadResult = { ok: true; thread: TaskThread } | ApiFailure;

export interface CallOptions {
  sessionToken?: string | null;
  fetcher?: Fetcher;
}

/** Idempotency keys must be 8-100 chars (server Header validation). */
export function newIdempotencyKey(): string {
  try {
    const cryptoApi = globalThis.crypto as { randomUUID?: () => string } | undefined;
    if (cryptoApi && typeof cryptoApi.randomUUID === "function") {
      return cryptoApi.randomUUID();
    }
  } catch {
    // Fall through to the timestamp fallback below.
  }
  return `key-${Date.now().toString(36)}-${Math.floor(Math.random() * 0xffffffff).toString(36)}`;
}

function authHeaders(sessionToken?: string | null): Record<string, string> | null {
  if (!sessionToken) return null;
  return { "X-App-Session": sessionToken };
}

function authFailure(): ApiFailure {
  return { ok: false, status: 401, message: "Sign in on Connect to continue.", changed: false };
}

async function failureMessage(res: Response, fallback: string): Promise<string> {
  try {
    const body = (await res.json()) as { detail?: unknown; message?: unknown };
    if (typeof body.detail === "string" && body.detail) return body.detail;
    if (typeof body.message === "string" && body.message) return body.message;
  } catch {
    // Non-JSON error body; use the fallback below.
  }
  return fallback;
}

function cleanBase(baseUrl: string): string {
  return baseUrl.trim().replace(/\/$/, "");
}

function parseFields(raw: unknown): Record<string, ActionField> {
  if (!raw || typeof raw !== "object") return {};
  const out: Record<string, ActionField> = {};
  for (const [key, item] of Object.entries(raw as Record<string, unknown>)) {
    if (!item || typeof item !== "object") continue;
    const rec = item as Record<string, unknown>;
    if (typeof rec.value !== "string") continue;
    out[key] = {
      value: rec.value,
      provenance: typeof rec.provenance === "string" ? rec.provenance : undefined,
    };
  }
  return out;
}

export function parseAction(raw: unknown): ActionDetail {
  const rec = (raw ?? {}) as Record<string, unknown>;
  const evidenceRaw = rec.evidence as Record<string, unknown> | null | undefined;
  return {
    id: typeof rec.id === "string" ? rec.id : "",
    capability_id: typeof rec.capability_id === "string" ? rec.capability_id : undefined,
    recipient: typeof rec.recipient === "string" ? rec.recipient : undefined,
    effect: typeof rec.effect === "string" ? rec.effect : undefined,
    fixed_total_aed:
      typeof rec.fixed_total_aed === "string" || typeof rec.fixed_total_aed === "number"
        ? rec.fixed_total_aed
        : null,
    fields: parseFields(rec.fields),
    revision: typeof rec.revision === "number" ? rec.revision : 0,
    snapshot_hash: typeof rec.snapshot_hash === "string" ? rec.snapshot_hash : undefined,
    missing: Array.isArray(rec.missing) ? rec.missing.filter((m): m is string => typeof m === "string") : [],
    status: (typeof rec.status === "string" ? rec.status : "DRAFT") as ActionStatus,
    execution_available: rec.execution_available === true,
    blocked_reason: typeof rec.blocked_reason === "string" ? rec.blocked_reason : null,
    evidence:
      evidenceRaw && typeof evidenceRaw.reference === "string"
        ? {
            reference: evidenceRaw.reference,
            provenance: typeof evidenceRaw.provenance === "string" ? evidenceRaw.provenance : "unknown",
          }
        : null,
    demo: rec.demo === true,
    provenance: typeof rec.provenance === "string" ? rec.provenance : undefined,
    as_of: typeof rec.as_of === "string" ? rec.as_of : undefined,
  };
}

export function parseTask(raw: unknown): TaskDetail {
  const rec = (raw ?? {}) as Record<string, unknown>;
  const resultRaw = rec.result as Record<string, unknown> | null | undefined;
  return {
    id: typeof rec.id === "string" ? rec.id : "",
    outcome: typeof rec.outcome === "string" ? rec.outcome : "",
    details: typeof rec.details === "string" ? rec.details : undefined,
    next_step: typeof rec.next_step === "string" ? rec.next_step : undefined,
    due_at: typeof rec.due_at === "string" ? rec.due_at : null,
    revision: typeof rec.revision === "number" ? rec.revision : 0,
    status: (typeof rec.status === "string" ? rec.status : "WAITING_USER") as TaskStatus,
    result:
      resultRaw && typeof resultRaw.text === "string"
        ? {
            text: resultRaw.text,
            provenance: typeof resultRaw.provenance === "string" ? resultRaw.provenance : "unknown",
            as_of: typeof resultRaw.as_of === "string" ? resultRaw.as_of : "",
          }
        : null,
    check_back_at: typeof rec.check_back_at === "string" ? rec.check_back_at : null,
    provenance: typeof rec.provenance === "string" ? rec.provenance : undefined,
    as_of: typeof rec.as_of === "string" ? rec.as_of : undefined,
    updated_at: typeof rec.updated_at === "string" ? rec.updated_at : undefined,
    due_state: typeof rec.due_state === "string" ? rec.due_state : null,
    demo: rec.demo === true,
  };
}

function parseEvents(raw: unknown): TaskEvent[] {
  if (!Array.isArray(raw)) return [];
  const out: TaskEvent[] = [];
  for (const item of raw) {
    if (!item || typeof item !== "object") continue;
    const rec = item as Record<string, unknown>;
    if (typeof rec.seq !== "number" || typeof rec.kind !== "string") continue;
    out.push({
      seq: rec.seq,
      kind: rec.kind,
      at: typeof rec.at === "string" ? rec.at : "",
      actor: typeof rec.actor === "string" ? rec.actor : undefined,
      text: typeof rec.text === "string" ? rec.text : undefined,
      sender: typeof rec.sender === "string" ? rec.sender : undefined,
      provenance: typeof rec.provenance === "string" ? rec.provenance : undefined,
      fields: Array.isArray(rec.fields)
        ? rec.fields.filter((f): f is string => typeof f === "string")
        : undefined,
      choice: typeof rec.choice === "string" ? rec.choice : undefined,
    });
  }
  return out;
}

/** Load the exact action snapshot. Never approves, dispatches, or retries. */
export async function loadAction(
  baseUrl: string,
  actionId: string,
  options: CallOptions = {},
): Promise<ActionResult> {
  const headers = authHeaders(options.sessionToken);
  if (!headers) return authFailure();
  const base = cleanBase(baseUrl);
  if (!base) return { ok: false, status: null, message: "Set your API server URL in Connect.", changed: false };
  const fetcher = options.fetcher ?? defaultFetcher;
  try {
    const res = await fetcher(`${base}/api/actions/${encodeURIComponent(actionId)}`, {
      method: "GET",
      headers: { Accept: "application/json", ...headers },
    });
    if (!res.ok) {
      return {
        ok: false,
        status: res.status,
        message: await failureMessage(res, `Request unavailable (HTTP ${res.status}).`),
        changed: false,
      };
    }
    return { ok: true, action: parseAction(await res.json()) };
  } catch {
    return { ok: false, status: null, message: "Could not reach the API server.", changed: false };
  }
}

export interface ApproveInput extends CallOptions {
  snapshot_hash: string;
  revision: number;
  idempotencyKey: string;
}

/**
 * Approve exactly the shown revision. The caller keeps one idempotency key per
 * (action, revision) so duplicate taps replay the same server result instead of
 * dispatching twice. A 409 means the draft changed: reload and review.
 */
export async function approveAction(
  baseUrl: string,
  actionId: string,
  input: ApproveInput,
): Promise<ActionResult> {
  const headers = authHeaders(input.sessionToken);
  if (!headers) return authFailure();
  const base = cleanBase(baseUrl);
  if (!base) return { ok: false, status: null, message: "Set your API server URL in Connect.", changed: false };
  const fetcher = input.fetcher ?? defaultFetcher;
  try {
    const res = await fetcher(`${base}/api/actions/${encodeURIComponent(actionId)}/approve`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Accept: "application/json",
        "Idempotency-Key": input.idempotencyKey,
        ...headers,
      },
      body: JSON.stringify({ snapshot_hash: input.snapshot_hash, revision: input.revision }),
    });
    if (res.status === 409) {
      return {
        ok: false,
        status: 409,
        message: await failureMessage(res, "This request changed. Reload and review the latest revision."),
        changed: true,
      };
    }
    if (!res.ok) {
      return {
        ok: false,
        status: res.status,
        message: await failureMessage(res, `Approval failed (HTTP ${res.status}). Nothing was sent.`),
        changed: false,
      };
    }
    return { ok: true, action: parseAction(await res.json()) };
  } catch {
    return { ok: false, status: null, message: "Could not reach the API server. Nothing was sent.", changed: false };
  }
}

/**
 * Track an action as a task thread. The server dedupes on the action id, so
 * duplicate taps return the same task (replayed: true) instead of a second one.
 */
export async function trackActionAsTask(
  baseUrl: string,
  actionId: string,
  options: CallOptions = {},
): Promise<TaskResult> {
  const headers = authHeaders(options.sessionToken);
  if (!headers) return authFailure();
  const base = cleanBase(baseUrl);
  if (!base) return { ok: false, status: null, message: "Set your API server URL in Connect.", changed: false };
  const fetcher = options.fetcher ?? defaultFetcher;
  try {
    const res = await fetcher(`${base}/api/tasks/from-action`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json", ...headers },
      body: JSON.stringify({ action_id: actionId }),
    });
    if (!res.ok) {
      return {
        ok: false,
        status: res.status,
        message: await failureMessage(res, `Could not save this task (HTTP ${res.status}).`),
        changed: false,
      };
    }
    const body = (await res.json()) as { task?: unknown; replayed?: boolean };
    return { ok: true, task: parseTask(body.task), replayed: body.replayed === true };
  } catch {
    return { ok: false, status: null, message: "Could not reach the API server.", changed: false };
  }
}

/** Load one task thread: the task, its linked action, and the event history. Read-only. */
export async function loadTaskThread(
  baseUrl: string,
  taskId: string,
  options: CallOptions = {},
): Promise<ThreadResult> {
  const headers = authHeaders(options.sessionToken);
  if (!headers) return authFailure();
  const base = cleanBase(baseUrl);
  if (!base) return { ok: false, status: null, message: "Set your API server URL in Connect.", changed: false };
  const fetcher = options.fetcher ?? defaultFetcher;
  try {
    const res = await fetcher(`${base}/api/tasks/${encodeURIComponent(taskId)}`, {
      method: "GET",
      headers: { Accept: "application/json", ...headers },
    });
    if (!res.ok) {
      return {
        ok: false,
        status: res.status,
        message: await failureMessage(res, `Task unavailable (HTTP ${res.status}).`),
        changed: false,
      };
    }
    const body = (await res.json()) as {
      task?: unknown;
      linked_item?: unknown;
      events?: unknown;
      before_seq?: unknown;
    };
    return {
      ok: true,
      thread: {
        task: parseTask(body.task),
        linked_item: body.linked_item ? parseAction(body.linked_item) : null,
        events: parseEvents(body.events),
        before_seq: typeof body.before_seq === "number" ? body.before_seq : null,
      },
    };
  } catch {
    return { ok: false, status: null, message: "Could not reach the API server.", changed: false };
  }
}

export type TaskCommandKind = "pause" | "resume" | "cancel" | "complete";

export interface TaskCommandInput extends CallOptions {
  kind: TaskCommandKind;
  expected_revision: number;
  commandKey: string;
  result?: string;
}

/**
 * Send one task command. Each tap uses a fresh command key; a 409 means the
 * task changed elsewhere, so the thread reloads instead of overwriting.
 */
export async function sendTaskCommand(
  baseUrl: string,
  taskId: string,
  input: TaskCommandInput,
): Promise<TaskResult> {
  const headers = authHeaders(input.sessionToken);
  if (!headers) return authFailure();
  const base = cleanBase(baseUrl);
  if (!base) return { ok: false, status: null, message: "Set your API server URL in Connect.", changed: false };
  if (input.kind === "complete" && !input.result?.trim()) {
    return { ok: false, status: null, message: "Describe the result you are reporting.", changed: false };
  }
  const fetcher = input.fetcher ?? defaultFetcher;
  try {
    const res = await fetcher(`${base}/api/tasks/${encodeURIComponent(taskId)}/commands`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json", ...headers },
      body: JSON.stringify({
        kind: input.kind,
        expected_revision: input.expected_revision,
        command_key: input.commandKey,
        ...(input.kind === "complete" ? { result: input.result!.trim() } : {}),
      }),
    });
    if (res.status === 409) {
      return {
        ok: false,
        status: 409,
        message: await failureMessage(res, "This task changed. Reload it before applying your edit."),
        changed: true,
      };
    }
    if (!res.ok) {
      return {
        ok: false,
        status: res.status,
        message: await failureMessage(res, `Command failed (HTTP ${res.status}).`),
        changed: false,
      };
    }
    const body = (await res.json()) as { task?: unknown; replayed?: boolean };
    return { ok: true, task: parseTask(body.task), replayed: body.replayed === true };
  } catch {
    return { ok: false, status: null, message: "Could not reach the API server.", changed: false };
  }
}
