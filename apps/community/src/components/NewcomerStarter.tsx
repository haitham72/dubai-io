"use client";

import Link from "next/link";
import { useState } from "react";
import DemoPill from "@/components/DemoPill";
import * as realApi from "@/lib/api";
import type { StarterPlanResult, StarterPostResult } from "@/lib/api";
import { DUBAI_AREAS } from "@/lib/feed";

export interface StarterApi {
  planStarter: typeof realApi.planStarter;
  postStarter: typeof realApi.postStarter;
  joinGroup: (id: string) => Promise<unknown>;
}

const LANGUAGE_OPTIONS = ["English", "Arabic", "Hindi", "Urdu", "Tagalog", "Malayalam", "French"];

export default function NewcomerStarter({
  api = realApi,
}: {
  api?: StarterApi;
}) {
  const [district, setDistrict] = useState<string>(DUBAI_AREAS[0]);
  const [languages, setLanguages] = useState<string[]>(["English"]);
  const [weeklyNeed, setWeeklyNeed] = useState("");
  const [question, setQuestion] = useState("");

  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [plan, setPlan] = useState<StarterPlanResult | null>(null);
  const [postResult, setPostResult] = useState<StarterPostResult | null>(null);
  const [joinedIds, setJoinedIds] = useState<Record<string, boolean>>({});
  const [selectedGroupId, setSelectedGroupId] = useState<string>("");

  function toggleLang(lang: string) {
    setLanguages((prev) =>
      prev.includes(lang) ? prev.filter((l) => l !== lang) : [...prev, lang],
    );
  }

  async function buildPlan() {
    if (!weeklyNeed.trim() || !question.trim() || languages.length === 0) {
      setError("Complete all four steps: district, language, weekly need, and question.");
      return;
    }
    setBusy(true);
    setError(null);
    setPostResult(null);
    try {
      const res = await api.planStarter({
        district,
        languages,
        weekly_need: weeklyNeed.trim(),
        question: question.trim(),
      });
      setPlan(res);
      setJoinedIds(
        Object.fromEntries(res.suggested_groups.map((g) => [g.id, !!g.is_member])),
      );
      setSelectedGroupId("");
    } catch (e) {
      setError((e as Error).message || "Could not prepare starter plan");
    } finally {
      setBusy(false);
    }
  }

  async function approveAndPost() {
    if (!plan || busy) return;
    setBusy(true);
    setError(null);
    try {
      const targetGroup =
        selectedGroupId && joinedIds[selectedGroupId] ? selectedGroupId : null;
      const res = await api.postStarter({
        draft_id: plan.draft_id,
        snapshot_hash: plan.snapshot_hash,
        group_id: targetGroup,
        approved: true,
      });
      setPostResult(res);
    } catch (e) {
      setError((e as Error).message || "Could not post your question");
    } finally {
      setBusy(false);
    }
  }

  async function joinSuggested(groupId: string) {
    if (busy || joinedIds[groupId]) return;
    setBusy(true);
    setError(null);
    try {
      await api.joinGroup(groupId);
      setJoinedIds((prev) => ({ ...prev, [groupId]: true }));
      setSelectedGroupId(groupId);
    } catch (e) {
      setError((e as Error).message || "Could not join group");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section data-testid="newcomer-starter">
      <article className="card">
        <h2>Newcomer Starter Path</h2>
        <p className="meta">
          Four quick steps. District-level location only — we never ask for your address. Nothing is posted or joined until you tap.
        </p>

        <div className="user-box" style={{ marginTop: 10 }}>
          <label htmlFor="starter-district">
            <strong>1. District (district only)</strong>
          </label>
          <select
            id="starter-district"
            value={district}
            onChange={(e) => setDistrict(e.target.value)}
            style={{ display: "block", width: "100%", marginTop: 6, marginBottom: 12, padding: 8, borderRadius: 10 }}
          >
            {DUBAI_AREAS.map((area) => (
              <option key={area} value={area}>
                {area}
              </option>
            ))}
          </select>

          <strong style={{ display: "block", marginBottom: 6 }}>2. Languages you speak</strong>
          <div className="lanes" style={{ marginTop: 4, marginBottom: 12 }}>
            {LANGUAGE_OPTIONS.map((lang) => {
              const active = languages.includes(lang);
              return (
                <button
                  key={lang}
                  type="button"
                  className={active ? "lane-btn active" : "lane-btn"}
                  aria-pressed={active}
                  onClick={() => toggleLang(lang)}
                >
                  {lang}
                </button>
              );
            })}
          </div>

          <label htmlFor="starter-need">
            <strong>3. What you need this week</strong>
          </label>
          <input
            id="starter-need"
            type="text"
            placeholder="e.g. Find a family clinic and weekend walking group"
            value={weeklyNeed}
            onChange={(e) => setWeeklyNeed(e.target.value)}
            style={{ marginTop: 6, marginBottom: 12 }}
          />

          <label htmlFor="starter-question">
            <strong>4. One question to ask neighbours</strong>
          </label>
          <textarea
            id="starter-question"
            placeholder="e.g. How do I find a good family doctor near Dubai Marina?"
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            style={{ minHeight: 84, marginTop: 6 }}
          />
        </div>

        {error && (
          <div className="error" role="alert">
            {error}
          </div>
        )}

        <button
          type="button"
          className="primary"
          disabled={busy || !weeklyNeed.trim() || !question.trim() || languages.length === 0}
          onClick={() => void buildPlan()}
        >
          {busy ? "Checking resident posts…" : "Check resident answers & suggest groups"}
        </button>
      </article>

      {plan && (
        <>
          <article className="card" data-testid="starter-answer-card">
            <div style={{ display: "flex", alignItems: "center", gap: 8 }}>
              <h2 style={{ margin: 0 }}>Resident Answer Check</h2>
              {plan.answer.provenance === "demo_fixture" && <DemoPill />}
            </div>
            {plan.answer.answered ? (
              <>
                <p className="ai-text" style={{ marginTop: 8 }}>
                  {plan.answer.summary}
                </p>
                <div data-testid="starter-citations">
                  <span className="meta">Cited resident posts:</span>
                  <ul style={{ margin: "6px 0 0", paddingLeft: 18 }}>
                    {plan.answer.citations.map((c) => (
                      <li key={c.post_id} style={{ marginBottom: 6 }}>
                        <strong>@{c.author_handle}</strong>{" "}
                        <span className="why-chip">post:{c.post_id}</span>{" "}
                        {c.provenance === "demo_fixture" && <DemoPill />}
                        <div className="meta">{c.excerpt}</div>
                      </li>
                    ))}
                  </ul>
                </div>
              </>
            ) : (
              <div className="notice" data-testid="starter-no-evidence">
                {plan.answer.honest_notice ||
                  "Not enough evidence in resident posts yet. You can post your question below."}
              </div>
            )}
          </article>

          <article className="card" data-testid="starter-groups-card">
            <h2>Suggested Groups (tap to join)</h2>
            <p className="meta">Joining is optional and only happens when you tap Join.</p>
            {plan.suggested_groups.length === 0 && (
              <p className="meta">No matching public groups yet.</p>
            )}
            {plan.suggested_groups.map((g) => {
              const isJoined = !!joinedIds[g.id];
              return (
                <div
                  key={g.id}
                  className="toggle-row"
                  data-testid="starter-suggested-group"
                >
                  <div>
                    <strong>{g.name}</strong>{" "}
                    {g.provenance === "demo_fixture" && <DemoPill />}
                    <div className="meta">{g.why_this} · {g.member_count} members</div>
                  </div>
                  <button
                    type="button"
                    className="action-box"
                    style={{ maxWidth: 120 }}
                    disabled={busy || isJoined}
                    onClick={() => void joinSuggested(g.id)}
                  >
                    {isJoined ? "Joined" : "Join"}
                  </button>
                </div>
              );
            })}
          </article>

          <article className="card" data-testid="starter-approve-post">
            <h2>Post Your Question</h2>
            <p className="ai-text">
              <strong>Exact question:</strong> {plan.question}
            </p>
            <p className="meta">
              District: {plan.district} · Languages: {plan.languages.join(", ")}
            </p>
            {postResult ? (
              postResult.held ? (
                <div className="notice" role="status">
                  Your question was held by the pre-publish safety check ({postResult.rule_name}).{" "}
                  <Link href="/moderation">Open Moderation Queue</Link>
                </div>
              ) : (
                <div className="notice" role="status" data-testid="starter-posted-ok">
                  Question posted (id: {postResult.post.id}). <Link href="/">View in Feed</Link>
                </div>
              )
            ) : (
              <button
                type="button"
                className="primary"
                disabled={busy}
                onClick={() => void approveAndPost()}
              >
                {busy ? "Posting…" : "Tap to post my question"}
              </button>
            )}
          </article>
        </>
      )}
    </section>
  );
}
