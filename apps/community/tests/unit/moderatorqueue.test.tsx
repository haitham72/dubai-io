import { createRoot } from "react-dom/client";
import { act } from "react";
import { afterEach, describe, expect, test, vi } from "vitest";
import ModeratorQueuePanel, { type ModeratorQueueApi } from "@/components/ModeratorQueuePanel";
import type { ModerationEvent } from "@/lib/api";

(globalThis as unknown as { IS_REACT_ACT_ENVIRONMENT: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

afterEach(() => {
  document.body.innerHTML = "";
});

describe("ModeratorQueuePanel (Job 3)", () => {
  test("renders held post with rule, reason, appeal, Demo data pill and handles release/uphold/ask_author", async () => {
    const item: ModerationEvent = {
      id: "ev-1",
      target_type: "post",
      target_id: "post-1",
      target_owner: "author-1",
      rule_name: "scam_pattern",
      reason: "Matched advance payment rule; model drafted explanation only.",
      appeal_text: "Asking how to avoid rental deposit scams.",
      post_text: "Should I pay a deposit before viewing?",
      status: "held",
      target_state: "held",
      provenance: "demo_fixture",
      decisions: [],
    };

    const api: ModeratorQueueApi = {
      getModerationQueue: vi.fn(async () => [{ ...item }]),
      resolveModeration: vi.fn(async (eventId, decision, note) => ({
        target_state: decision === "release" ? "released" : decision === "uphold" ? "upheld" : "needs_author_info",
        event: {
          ...item,
          id: eventId,
          status: decision === "release" ? "released" : decision === "uphold" ? "upheld" : "needs_author_info",
          target_state: decision === "release" ? "released" : "held",
          decisions: [
            {
              id: "d-1",
              event_id: eventId,
              post_id: "post-1",
              decision,
              actor: "marina_mod_demo",
              note: note ?? "",
              decided_at: "2026-12-14T12:00:00Z",
            },
          ],
        },
      })),
    };

    const onResolved = vi.fn();
    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<ModeratorQueuePanel api={api} onResolved={onResolved} />);
    });

    expect(el.textContent).toContain("Rule: scam_pattern");
    expect(el.textContent).toContain("Matched advance payment rule");
    expect(el.textContent).toContain("Asking how to avoid rental deposit scams.");
    expect(el.querySelector("[data-testid=demo-pill]")?.textContent).toBe("Demo data");

    const buttons = [...el.querySelectorAll("button")];
    const releaseBtn = buttons.find((b) => b.textContent === "Release")!;
    expect(buttons.some((b) => b.textContent === "Uphold")).toBe(true);
    expect(buttons.some((b) => b.textContent === "Ask author")).toBe(true);

    await act(async () => {
      releaseBtn.click();
    });

    expect(api.resolveModeration).toHaveBeenCalledWith("ev-1", "release", undefined);
    expect(onResolved).toHaveBeenCalledWith("ev-1", "release");
    expect(el.querySelector("[data-testid=moderation-decisions]")?.textContent).toContain("marina_mod_demo");
  });

  test("failure path surfaces error when resolveModeration rejects", async () => {
    const api: ModeratorQueueApi = {
      getModerationQueue: vi.fn(async () => [
        {
          id: "ev-2",
          target_type: "post",
          target_id: "post-2",
          rule_name: "safety_check_unavailable",
          reason: "Fail-closed hold",
          status: "held",
        },
      ]),
      resolveModeration: vi.fn(async () => {
        throw new Error("Moderator permission required");
      }),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<ModeratorQueuePanel api={api} />);
    });

    const upholdBtn = [...el.querySelectorAll("button")].find((b) => b.textContent === "Uphold")!;
    await act(async () => {
      upholdBtn.click();
    });

    expect(el.querySelector("[role=alert]")?.textContent).toContain("Moderator permission required");
  });
});
