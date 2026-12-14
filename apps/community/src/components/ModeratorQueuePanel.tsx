"use client";

import { useCallback, useEffect, useState } from "react";
import DemoPill from "@/components/DemoPill";
import * as realApi from "@/lib/api";
import type { ModerationEvent } from "@/lib/api";

export interface ModeratorQueueApi {
  getModerationQueue: (groupId?: string) => Promise<ModerationEvent[]>;
  resolveModeration: (
    eventId: string,
    decision: "uphold" | "release" | "ask_author" | "keep" | "remove" | "restore",
    note?: string,
  ) => Promise<{ event?: ModerationEvent; target_state?: string }>;
  submitModerationAppeal?: (
    eventId: string,
    appealText: string,
  ) => Promise<{ event?: ModerationEvent }>;
}

export default function ModeratorQueuePanel({
  groupId,
  api = realApi,
  onResolved,
  viewerOwner,
}: {
  groupId?: string;
  api?: ModeratorQueueApi;
  onResolved?: (eventId: string, decision: string) => void;
  viewerOwner?: string | null;
}) {
  const [events, setEvents] = useState<ModerationEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const [busyId, setBusyId] = useState<string | null>(null);
  const [notes, setNotes] = useState<Record<string, string>>({});
  const [appeals, setAppeals] = useState<Record<string, string>>({});

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const list = await api.getModerationQueue(groupId);
      setEvents(list);
      setLoadError(null);
    } catch (e) {
      setLoadError((e as Error).message || "Moderator queue unavailable");
    } finally {
      setLoading(false);
    }
  }, [api, groupId]);

  useEffect(() => {
    void load();
  }, [load]);

  async function decide(
    eventId: string,
    decision: "uphold" | "release" | "ask_author",
  ) {
    if (busyId) return;
    setBusyId(`${eventId}:${decision}`);
    setActionError(null);
    try {
      const res = await api.resolveModeration(eventId, decision, notes[eventId]);
      setEvents((prev) =>
        prev.map((ev) =>
          ev.id === eventId
            ? {
                ...ev,
                ...(res.event ?? {}),
                status: res.event?.status ?? res.target_state ?? decision,
                target_state: res.target_state ?? res.event?.target_state ?? decision,
              }
            : ev,
        ),
      );
      onResolved?.(eventId, decision);
    } catch (e) {
      setActionError((e as Error).message || "Could not record moderator decision");
    } finally {
      setBusyId(null);
    }
  }

  async function sendAppeal(eventId: string) {
    const text = (appeals[eventId] ?? "").trim();
    if (!text || !api.submitModerationAppeal || busyId) return;
    setBusyId(`${eventId}:appeal`);
    setActionError(null);
    try {
      const res = await api.submitModerationAppeal(eventId, text);
      if (res.event) {
        setEvents((prev) => prev.map((ev) => (ev.id === eventId ? { ...ev, ...res.event } : ev)));
      }
      setAppeals((prev) => ({ ...prev, [eventId]: "" }));
    } catch (e) {
      setActionError((e as Error).message || "Could not submit appeal");
    } finally {
      setBusyId(null);
    }
  }

  return (
    <section className="card" data-testid="moderator-queue-panel">
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        <h2 style={{ margin: 0 }}>Moderator Review Queue</h2>
        <button
          type="button"
          className="lane-btn"
          style={{ marginLeft: "auto", padding: "4px 10px", fontSize: 12 }}
          onClick={() => void load()}
        >
          Refresh
        </button>
      </div>
      <p className="meta" style={{ marginTop: 6 }}>
        Safety checks hold posts for human review. Models draft reason text only and never publish or ban.
      </p>
      {loadError && (
        <div className="error" role="alert">
          {loadError}
        </div>
      )}
      {actionError && (
        <div className="error" role="alert">
          {actionError}
        </div>
      )}
      {loading && <p className="meta">Loading review queue…</p>}
      {!loading && events.length === 0 && !loadError && (
        <p className="meta">No held or flagged posts waiting for review.</p>
      )}
      {events.map((ev) => {
        const rule = ev.rule_name || ev.label || "safety_rule";
        const reason = ev.reason || ev.evidence || "Held for human review.";
        const status = ev.status || ev.target_state || "held";
        const isAuthor = !!viewerOwner && ev.target_owner === viewerOwner;
        const canAppeal =
          isAuthor &&
          !!api.submitModerationAppeal &&
          (status === "held" || status === "needs_author_info" || status === "flagged");
        return (
          <article
            key={ev.id}
            className="card"
            data-testid="moderation-item"
            style={{ marginTop: 10 }}
          >
            <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <span className="why-chip" data-testid="moderation-rule">
                Rule: {rule}
              </span>
              <span className="meta">
                Status: <strong>{status}</strong>
              </span>
              {ev.is_minor && <span className="why-chip">Priority</span>}
              {ev.provenance === "demo_fixture" && <DemoPill />}
            </div>

            {ev.post_text && (
              <p className="post-text" data-testid="moderation-post-text" style={{ marginBottom: 8 }}>
                {ev.post_text}
              </p>
            )}

            <p className="ai-text" data-testid="moderation-reason" style={{ margin: "6px 0" }}>
              <strong>Reason:</strong> {reason}
            </p>

            {ev.appeal_text && (
              <div className="user-box" data-testid="moderation-appeal" style={{ marginTop: 8 }}>
                <strong>Author appeal:</strong> {ev.appeal_text}
              </div>
            )}

            {ev.ask_author_note && (
              <p className="meta" style={{ marginTop: 6 }}>
                <strong>Moderator note to author:</strong> {ev.ask_author_note}
              </p>
            )}

            {ev.decisions && ev.decisions.length > 0 && (
              <div data-testid="moderation-decisions" style={{ marginTop: 8 }}>
                <span className="meta">Decision log:</span>
                <ul style={{ margin: "4px 0 0", paddingLeft: 18, fontSize: 12 }}>
                  {ev.decisions.map((d) => (
                    <li key={d.id}>
                      <strong>{d.decision}</strong> by {d.actor} at {d.decided_at}
                      {d.note ? ` — ${d.note}` : ""}
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {canAppeal && (
              <div style={{ marginTop: 10 }}>
                <input
                  type="text"
                  aria-label="Appeal note"
                  placeholder="Explain why this post is safe to release..."
                  value={appeals[ev.id] ?? ""}
                  onChange={(e) => setAppeals((prev) => ({ ...prev, [ev.id]: e.target.value }))}
                />
                <button
                  type="button"
                  className="action-box"
                  style={{ marginTop: 6, maxWidth: 160 }}
                  disabled={busyId !== null || !(appeals[ev.id] ?? "").trim()}
                  onClick={() => void sendAppeal(ev.id)}
                >
                  Submit appeal
                </button>
              </div>
            )}

            {!isAuthor && (
              <div style={{ marginTop: 10 }}>
                <input
                  type="text"
                  aria-label={`Moderator note for ${ev.id}`}
                  placeholder="Optional note or question for author..."
                  value={notes[ev.id] ?? ""}
                  onChange={(e) => setNotes((prev) => ({ ...prev, [ev.id]: e.target.value }))}
                />
                <div className="actions">
                  <button
                    type="button"
                    className="action-box"
                    disabled={busyId !== null}
                    onClick={() => void decide(ev.id, "uphold")}
                  >
                    Uphold
                  </button>
                  <button
                    type="button"
                    className="action-box"
                    disabled={busyId !== null}
                    onClick={() => void decide(ev.id, "release")}
                  >
                    Release
                  </button>
                  <button
                    type="button"
                    className="action-box"
                    disabled={busyId !== null}
                    onClick={() => void decide(ev.id, "ask_author")}
                  >
                    Ask author
                  </button>
                </div>
              </div>
            )}
          </article>
        );
      })}
    </section>
  );
}
