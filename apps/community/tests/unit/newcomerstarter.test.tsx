import { createRoot } from "react-dom/client";
import { act } from "react";
import { afterEach, describe, expect, test, vi } from "vitest";
import NewcomerStarter, { type StarterApi } from "@/components/NewcomerStarter";

(globalThis as unknown as { IS_REACT_ACT_ENVIRONMENT: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

afterEach(() => {
  document.body.innerHTML = "";
});

function setNativeValue(el: HTMLInputElement | HTMLTextAreaElement, value: string) {
  const proto = el instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype;
  const setter = Object.getOwnPropertyDescriptor(proto, "value")!.set!;
  setter.call(el, value);
  el.dispatchEvent(new Event("input", { bubbles: true }));
}

describe("NewcomerStarter (Job 1)", () => {
  test("plans cited resident answer, suggests 2 groups (tap to join), and posts only on tap", async () => {
    const api: StarterApi = {
      planStarter: vi.fn(async () => ({
        draft_id: "d-1",
        revision: 1,
        snapshot_hash: "hash123456",
        district: "Dubai Marina",
        languages: ["English"],
        weekly_need: "Find a family clinic",
        question: "How do I find a good family doctor near Dubai Marina?",
        answer: {
          answered: true,
          summary: "Residents shared these answers: @huda_demo: Marina Walk Clinic",
          citations: [
            {
              post_id: "p-doc-1",
              author_owner: "huda",
              author_handle: "huda_demo",
              excerpt: "Marina Walk Clinic takes walk-ins.",
              provenance: "demo_fixture",
              as_of: "2026-12-14T12:00:00Z",
            },
          ],
          honest_notice: null,
          provenance: "demo_fixture",
        },
        suggested_groups: [
          {
            id: "g-1",
            name: "Marina Neighbours (Demo)",
            handle: "marina-neighbours",
            description: "Local advice",
            member_count: 12,
            is_member: false,
            why_this: "Matches marina (Dubai Marina)",
            provenance: "demo_fixture",
            as_of: "2026-12-14T12:00:00Z",
          },
          {
            id: "g-2",
            name: "New in Dubai (Demo)",
            handle: "new-in-dubai",
            description: "Newcomers",
            member_count: 8,
            is_member: false,
            why_this: "Active public community",
            provenance: "demo_fixture",
            as_of: "2026-12-14T12:00:00Z",
          },
        ],
        posted: false,
        auto_joined: false,
        provenance: "user_supplied",
        as_of: "2026-12-14T12:00:00Z",
      })),
      joinGroup: vi.fn(async () => ({})),
      postStarter: vi.fn(async () => ({
        post: { id: "new-q-1", text: "How do I find a good family doctor near Dubai Marina?", author: { handle: "you" } },
        held: false,
        answer: { answered: true, summary: "", citations: [], honest_notice: null, provenance: "user_supplied" },
        suggested_groups: [],
        idempotent: false,
      })),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<NewcomerStarter api={api} />);
    });

    const needInput = el.querySelector("#starter-need") as HTMLInputElement;
    const qInput = el.querySelector("#starter-question") as HTMLTextAreaElement;
    await act(async () => {
      setNativeValue(needInput, "Find a family clinic");
      setNativeValue(qInput, "How do I find a good family doctor near Dubai Marina?");
    });

    const planBtn = [...el.querySelectorAll("button")].find((b) =>
      b.textContent?.includes("Check resident answers"),
    )!;
    await act(async () => {
      planBtn.click();
    });

    expect(api.planStarter).toHaveBeenCalledTimes(1);
    expect(api.joinGroup).not.toHaveBeenCalled();
    expect(api.postStarter).not.toHaveBeenCalled();
    expect(el.querySelector("[data-testid=starter-citations]")?.textContent).toContain("post:p-doc-1");
    expect(el.querySelectorAll("[data-testid=starter-suggested-group]")).toHaveLength(2);

    const joinBtn = [...el.querySelectorAll("[data-testid=starter-suggested-group] button")][0] as HTMLButtonElement;
    await act(async () => {
      joinBtn.click();
    });
    expect(api.joinGroup).toHaveBeenCalledWith("g-1");

    const postBtn = [...el.querySelectorAll("button")].find((b) =>
      b.textContent?.includes("Tap to post my question"),
    )!;
    await act(async () => {
      postBtn.click();
    });
    expect(api.postStarter).toHaveBeenCalledWith({
      draft_id: "d-1",
      snapshot_hash: "hash123456",
      group_id: "g-1",
      approved: true,
    });
    expect(el.querySelector("[data-testid=starter-posted-ok]")?.textContent).toContain("new-q-1");
  });

  test("failure path shows honest no-evidence branch and surfaces API errors", async () => {
    const api: StarterApi = {
      planStarter: vi.fn(async () => ({
        draft_id: "d-2",
        revision: 1,
        snapshot_hash: "hash999999",
        district: "JLT",
        languages: ["English"],
        weekly_need: "Repair",
        question: "Any typewriter repair bench?",
        answer: {
          answered: false,
          summary: null,
          citations: [],
          honest_notice: "Not enough evidence in resident posts yet.",
          provenance: "user_supplied",
        },
        suggested_groups: [],
        posted: false,
        auto_joined: false,
        provenance: "user_supplied",
        as_of: "2026-12-14T12:00:00Z",
      })),
      joinGroup: vi.fn(async () => ({})),
      postStarter: vi.fn(async () => {
        throw new Error("Posting failed");
      }),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<NewcomerStarter api={api} />);
    });

    await act(async () => {
      setNativeValue(el.querySelector("#starter-need") as HTMLInputElement, "Repair");
      setNativeValue(el.querySelector("#starter-question") as HTMLTextAreaElement, "Any typewriter repair bench?");
    });
    await act(async () => {
      [...el.querySelectorAll("button")].find((b) => b.textContent?.includes("Check resident answers"))!.click();
    });
    expect(el.querySelector("[data-testid=starter-no-evidence]")?.textContent).toContain("Not enough evidence");

    await act(async () => {
      [...el.querySelectorAll("button")].find((b) => b.textContent?.includes("Tap to post my question"))!.click();
    });
    expect(el.querySelector("[role=alert]")?.textContent).toContain("Posting failed");
  });
});
