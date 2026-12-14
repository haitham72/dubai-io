"use client";

import { useCallback, useEffect, useState } from "react";
import DemoPill from "@/components/DemoPill";
import * as realApi from "@/lib/api";
import type { HelpRequestItem } from "@/lib/api";
import { DUBAI_AREAS } from "@/lib/feed";

export interface VolunteerApi {
  listHelpRequests: () => Promise<HelpRequestItem[]>;
  upsertVolunteer: typeof realApi.upsertVolunteer;
  createHelpRequest: typeof realApi.createHelpRequest;
  approveVolunteerContact: (reqId: string, volunteerOwners: string[]) => Promise<HelpRequestItem>;
  respondHelpRequest: (reqId: string, decision: "accept" | "decline") => Promise<HelpRequestItem>;
  resolveHelpRequest: (reqId: string) => Promise<HelpRequestItem>;
}

export default function VolunteerBoard({
  api = realApi,
  viewerOwner,
}: {
  api?: VolunteerApi;
  viewerOwner?: string | null;
}) {
  const [requests, setRequests] = useState<HelpRequestItem[]>([]);
  const [selectedVols, setSelectedVols] = useState<Record<string, string[]>>({});
  const [district, setDistrict] = useState<string>(DUBAI_AREAS[0]);
  const [needText, setNeedText] = useState("");
  const [skillsText, setSkillsText] = useState("moving");
  const [neededBy, setNeededBy] = useState("2026-12-20T10:00:00Z");
  const [expiresAt, setExpiresAt] = useState("2026-12-28T20:00:00Z");
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setRequests(await api.listHelpRequests());
      setError(null);
    } catch (e) {
      setError((e as Error).message || "Volunteer board unavailable");
    }
  }, [api]);

  useEffect(() => {
    void load();
  }, [load]);

  async function submitRequest() {
    if (!needText.trim() || busy) return;
    setBusy("create");
    setError(null);
    try {
      const created = await api.createHelpRequest({
        district,
        need_text: needText.trim(),
        skills: skillsText
          .split(",")
          .map((s) => s.trim())
          .filter(Boolean),
        needed_by: neededBy.trim(),
        expires_at: expiresAt.trim(),
      });
      setRequests((prev) => [created, ...prev]);
      setNeedText("");
    } catch (e) {
      setError((e as Error).message || "Could not create help request");
    } finally {
      setBusy(null);
    }
  }

  function toggleVol(reqId: string, volOwner: string) {
    setSelectedVols((prev) => {
      const cur = prev[reqId] ?? [];
      return {
        ...prev,
        [reqId]: cur.includes(volOwner)
          ? cur.filter((x) => x !== volOwner)
          : [...cur, volOwner],
      };
    });
  }

  async function approveContact(reqId: string) {
    const picked = selectedVols[reqId] ?? [];
    if (!picked.length || busy) {
      setError("Select at least one matched volunteer to contact.");
      return;
    }
    setBusy(`approve:${reqId}`);
    setError(null);
    try {
      const updated = await api.approveVolunteerContact(reqId, picked);
      setRequests((prev) => prev.map((r) => (r.id === reqId ? updated : r)));
    } catch (e) {
      setError((e as Error).message || "Could not approve contact");
    } finally {
      setBusy(null);
    }
  }

  async function respond(reqId: string, decision: "accept" | "decline") {
    if (busy) return;
    setBusy(`resp:${reqId}`);
    setError(null);
    try {
      const updated = await api.respondHelpRequest(reqId, decision);
      setRequests((prev) => prev.map((r) => (r.id === reqId ? updated : r)));
    } catch (e) {
      setError((e as Error).message || "Could not send response");
    } finally {
      setBusy(null);
    }
  }

  async function resolve(reqId: string) {
    if (busy) return;
    setBusy(`res:${reqId}`);
    setError(null);
    try {
      const updated = await api.resolveHelpRequest(reqId);
      setRequests((prev) => prev.map((r) => (r.id === reqId ? updated : r)));
    } catch (e) {
      setError((e as Error).message || "Could not mark resolved");
    } finally {
      setBusy(null);
    }
  }

  return (
    <section data-testid="volunteer-board">
      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}

      <article className="card">
        <h2>Ask for Neighbourhood Help</h2>
        <p className="meta">
          District-level only. Nobody is contacted until you approve the exact volunteers. Handover arrives in March.
        </p>
        <div className="user-box" style={{ marginTop: 8 }}>
          <label htmlFor="vol-district">District</label>
          <select
            id="vol-district"
            value={district}
            onChange={(e) => setDistrict(e.target.value)}
            style={{ display: "block", width: "100%", marginTop: 4, marginBottom: 8, padding: 8 }}
          >
            {DUBAI_AREAS.map((area) => (
              <option key={area} value={area}>
                {area}
              </option>
            ))}
          </select>
          <label htmlFor="vol-need">What you need help with</label>
          <input
            id="vol-need"
            type="text"
            placeholder="e.g. Carrying boxes up two flights in Dubai Marina"
            value={needText}
            onChange={(e) => setNeedText(e.target.value)}
            style={{ marginTop: 4, marginBottom: 8 }}
          />
          <label htmlFor="vol-skills">Skills (comma separated)</label>
          <input
            id="vol-skills"
            type="text"
            value={skillsText}
            onChange={(e) => setSkillsText(e.target.value)}
            style={{ marginTop: 4, marginBottom: 8 }}
          />
          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
            <div>
              <label htmlFor="vol-needed-by">Needed by</label>
              <input
                id="vol-needed-by"
                type="text"
                value={neededBy}
                onChange={(e) => setNeededBy(e.target.value)}
              />
            </div>
            <div>
              <label htmlFor="vol-expires">Expires at</label>
              <input
                id="vol-expires"
                type="text"
                value={expiresAt}
                onChange={(e) => setExpiresAt(e.target.value)}
              />
            </div>
          </div>
        </div>
        <button
          type="button"
          className="primary"
          disabled={busy !== null || !needText.trim()}
          onClick={() => void submitRequest()}
        >
          Find matching volunteers
        </button>
      </article>

      <article className="card">
        <h2>On-Call Help Requests</h2>
        {requests.length === 0 && <p className="meta">No open help requests right now.</p>}
        {requests.map((req) => {
          const isRequester = !!viewerOwner && req.requester_owner === viewerOwner;
          const isApprovedVol = !!viewerOwner && req.approved_volunteers.includes(viewerOwner);
          return (
            <article key={req.id} className="card" data-testid="help-request-card" style={{ marginTop: 10 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                <strong>{req.district}</strong>
                <span className="why-chip" data-testid="help-request-status">
                  {req.status}
                </span>
                {req.provenance === "demo_fixture" && <DemoPill />}
              </div>
              <p style={{ margin: "6px 0" }}>{req.need_text}</p>
              <p className="meta">
                Needed by: {req.needed_by.slice(0, 10)} · Expires: {req.expires_at.slice(0, 10)}
              </p>

              {isRequester && req.status === "proposed" && req.proposed_volunteers.length > 0 && (
                <div style={{ marginTop: 8 }}>
                  <span className="meta">Approve exact volunteers to contact:</span>
                  {req.proposed_volunteers.map((v) => (
                    <label key={v.owner} className="toggle-row" style={{ cursor: "pointer" }}>
                      <span>
                        <input
                          type="checkbox"
                          checked={(selectedVols[req.id] ?? []).includes(v.owner)}
                          onChange={() => toggleVol(req.id, v.owner)}
                          style={{ marginRight: 8 }}
                        />
                        @{v.handle} ({v.district} · {v.skills.join(", ")})
                      </span>
                    </label>
                  ))}
                  <button
                    type="button"
                    className="primary"
                    disabled={busy !== null}
                    onClick={() => void approveContact(req.id)}
                  >
                    Approve contact
                  </button>
                </div>
              )}

              {isApprovedVol && req.status === "contacted" && (
                <div className="actions" style={{ marginTop: 8 }}>
                  <button
                    type="button"
                    className="action-box"
                    disabled={busy !== null}
                    onClick={() => void respond(req.id, "accept")}
                  >
                    Accept request
                  </button>
                  <button
                    type="button"
                    className="action-box"
                    disabled={busy !== null}
                    onClick={() => void respond(req.id, "decline")}
                  >
                    Decline
                  </button>
                </div>
              )}

              {isRequester && req.status === "accepted" && (
                <button
                  type="button"
                  className="primary"
                  disabled={busy !== null}
                  onClick={() => void resolve(req.id)}
                >
                  Mark resolved
                </button>
              )}
            </article>
          );
        })}
      </article>
    </section>
  );
}
