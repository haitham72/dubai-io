"use client";

import { useCallback, useEffect, useState } from "react";
import DemoPill from "@/components/DemoPill";
import * as realApi from "@/lib/api";
import type { HelperRecord } from "@/lib/api";

export interface HelperRecordApi {
  getHelperRecord: (handle: string) => Promise<HelperRecord>;
  thankHelper: (
    handle: string,
    postId?: string,
    note?: string,
  ) => Promise<{ thanked: boolean; thanks_received: number; record?: HelperRecord }>;
}

export default function HelperRecordCard({
  handle,
  canThank = false,
  api = realApi,
}: {
  handle: string;
  canThank?: boolean;
  api?: HelperRecordApi;
}) {
  const [record, setRecord] = useState<HelperRecord | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [thanked, setThanked] = useState(false);
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    if (!handle) return;
    try {
      setRecord(await api.getHelperRecord(handle));
      setError(null);
    } catch (e) {
      setError((e as Error).message || "Helper record unavailable");
    }
  }, [api, handle]);

  useEffect(() => {
    void load();
  }, [load]);

  async function onThank() {
    if (busy || thanked) return;
    setBusy(true);
    setError(null);
    try {
      const res = await api.thankHelper(handle);
      setThanked(true);
      setRecord((prev) =>
        res.record
          ? res.record
          : prev
            ? { ...prev, thanks_received: res.thanks_received }
            : prev,
      );
    } catch (e) {
      setError((e as Error).message || "Could not send thanks");
    } finally {
      setBusy(false);
    }
  }

  return (
    <article className="card" data-testid="helper-record-card">
      <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
        <h2 style={{ margin: 0 }}>Helper Record</h2>
        {record?.has_demo_data && <DemoPill />}
      </div>
      <p className="meta" style={{ marginTop: 4 }}>
        Counts from real community events — no scores or leaderboards.
      </p>
      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}
      {record && (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(3, 1fr)",
            gap: 8,
            marginTop: 8,
          }}
        >
          <div className="user-box" data-testid="helper-answers-cited">
            <strong>{record.answers_cited}</strong>
            <div className="meta">Answers cited</div>
          </div>
          <div className="user-box" data-testid="helper-questions-resolved">
            <strong>{record.questions_resolved}</strong>
            <div className="meta">Questions resolved</div>
          </div>
          <div className="user-box" data-testid="helper-thanks-received">
            <strong>{record.thanks_received}</strong>
            <div className="meta">Thanks received</div>
          </div>
        </div>
      )}
      {canThank && (
        <button
          type="button"
          className="action-box"
          style={{ marginTop: 10, maxWidth: 160 }}
          disabled={busy || thanked}
          onClick={() => void onThank()}
        >
          {thanked ? "Thanked" : busy ? "Sending…" : "Say thanks"}
        </button>
      )}
    </article>
  );
}
