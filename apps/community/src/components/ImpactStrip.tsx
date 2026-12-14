"use client";

import { useCallback, useEffect, useState } from "react";
import DemoPill from "@/components/DemoPill";
import * as realApi from "@/lib/api";
import type { ImpactEventItem, ImpactMetric, ImpactSummary } from "@/lib/api";

export interface ImpactApi {
  getImpactSummary: () => Promise<ImpactSummary>;
  getImpactEvents: (metric: string, limit?: number) => Promise<ImpactEventItem[]>;
}

export default function ImpactStrip({
  api = realApi,
  refreshKey = 0,
}: {
  api?: ImpactApi;
  refreshKey?: number;
}) {
  const [summary, setSummary] = useState<ImpactSummary | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [selectedMetric, setSelectedMetric] = useState<string | null>(null);
  const [events, setEvents] = useState<ImpactEventItem[]>([]);
  const [eventsLoading, setEventsLoading] = useState(false);

  const load = useCallback(async () => {
    try {
      const data = await api.getImpactSummary();
      setSummary(data);
      setError(null);
    } catch (e) {
      setError((e as Error).message || "Impact metrics unavailable");
    }
  }, [api]);

  useEffect(() => {
    void load();
  }, [load, refreshKey]);

  async function openMetric(metric: ImpactMetric) {
    if (selectedMetric === metric.key) {
      setSelectedMetric(null);
      setEvents([]);
      return;
    }
    setSelectedMetric(metric.key);
    setEventsLoading(true);
    try {
      const rows = await api.getImpactEvents(metric.key, 50);
      setEvents(rows);
    } catch (e) {
      setError((e as Error).message || "Could not load event list");
      setEvents([]);
    } finally {
      setEventsLoading(false);
    }
  }

  const metrics = summary?.metrics ?? [];
  const wins = metrics.filter((m) => m.category === "win");
  const honesty = metrics.filter((m) => m.category === "honesty");

  return (
    <section
      className="card"
      data-testid="impact-strip"
      aria-label="Community impact metrics"
      style={{ marginBottom: 14 }}
    >
      <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
        <strong style={{ fontSize: 14 }}>Community Impact</strong>
        <span className="meta" style={{ fontSize: 12 }}>
          From real events only{summary?.as_of ? ` · as of ${summary.as_of.slice(0, 10)}` : ""}
        </span>
      </div>

      {error && (
        <div className="error" role="alert" style={{ marginTop: 8 }}>
          {error}
        </div>
      )}

      {metrics.length > 0 && (
        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(130px, 1fr))",
            gap: 8,
            marginTop: 10,
          }}
        >
          {wins.map((m) => (
            <button
              key={m.key}
              type="button"
              className="action-box"
              data-testid={`impact-metric-${m.key}`}
              aria-pressed={selectedMetric === m.key}
              onClick={() => void openMetric(m)}
              style={{ textAlign: "left", padding: "8px 10px" }}
            >
              <div style={{ fontSize: 18, fontWeight: 700 }}>{m.count}</div>
              <div style={{ fontSize: 12 }}>{m.label}</div>
              {m.has_demo_data && (
                <div style={{ marginTop: 4 }}>
                  <DemoPill />
                </div>
              )}
            </button>
          ))}
          {honesty.map((m) => (
            <button
              key={m.key}
              type="button"
              className="action-box"
              data-testid={`impact-metric-${m.key}`}
              aria-pressed={selectedMetric === m.key}
              onClick={() => void openMetric(m)}
              style={{
                textAlign: "left",
                padding: "8px 10px",
                background: "var(--gold-surface)",
                borderColor: "var(--gold-border)",
              }}
            >
              <div style={{ fontSize: 18, fontWeight: 700 }}>{m.count}</div>
              <div style={{ fontSize: 12 }}>
                {m.label} <span className="meta">(honesty)</span>
              </div>
              {m.has_demo_data && (
                <div style={{ marginTop: 4 }}>
                  <DemoPill />
                </div>
              )}
            </button>
          ))}
        </div>
      )}

      {selectedMetric && (
        <div
          data-testid="impact-event-drawer"
          style={{
            marginTop: 10,
            paddingTop: 10,
            borderTop: "1px solid var(--border)",
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
            <strong style={{ fontSize: 13 }}>Events for {selectedMetric}</strong>
            <button
              type="button"
              className="lane-btn"
              style={{ marginLeft: "auto", padding: "3px 8px", fontSize: 12 }}
              onClick={() => {
                setSelectedMetric(null);
                setEvents([]);
              }}
            >
              Close
            </button>
          </div>
          {eventsLoading ? (
            <p className="meta">Loading events…</p>
          ) : events.length === 0 ? (
            <p className="meta">No recorded events for this counter yet.</p>
          ) : (
            <ul style={{ margin: "8px 0 0", paddingLeft: 18, fontSize: 13 }}>
              {events.map((ev) => (
                <li key={ev.id} style={{ marginBottom: 4 }}>
                  <span>{ev.summary || `${ev.entity_type}:${ev.entity_id}`}</span>{" "}
                  <span className="meta">({ev.as_of.slice(0, 10)})</span>{" "}
                  {ev.provenance === "demo_fixture" && <DemoPill />}
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </section>
  );
}
