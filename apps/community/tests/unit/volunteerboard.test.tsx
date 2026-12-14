import { createRoot } from "react-dom/client";
import { act } from "react";
import { afterEach, describe, expect, test, vi } from "vitest";
import VolunteerBoard, { type VolunteerApi } from "@/components/VolunteerBoard";

(globalThis as unknown as { IS_REACT_ACT_ENVIRONMENT: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

afterEach(() => {
  document.body.innerHTML = "";
});

describe("VolunteerBoard (Stretch 4d)", () => {
  test("renders request card with needed-by & expiry and approves selected volunteer contact", async () => {
    const api: VolunteerApi = {
      listHelpRequests: vi.fn(async () => [
        {
          id: "hr-1",
          requester_owner: "layla",
          requester_handle: "marina_newcomer_demo",
          district: "Dubai Marina",
          need_text: "Help carrying moving boxes",
          skills: ["moving"],
          needed_by: "2026-12-20T10:00:00Z",
          expires_at: "2026-12-28T20:00:00Z",
          status: "proposed",
          proposed_volunteers: [
            {
              owner: "faisal",
              handle: "marina_vol_demo",
              district: "Dubai Marina",
              skills: ["moving"],
              matched_skills: ["moving"],
            },
          ],
          approved_volunteers: [],
          provenance: "demo_fixture",
          as_of: "2026-12-14T12:00:00Z",
        },
      ]),
      upsertVolunteer: vi.fn(),
      createHelpRequest: vi.fn(),
      approveVolunteerContact: vi.fn(async (id, owners) => ({
        id,
        requester_owner: "layla",
        requester_handle: "marina_newcomer_demo",
        district: "Dubai Marina",
        need_text: "Help carrying moving boxes",
        skills: ["moving"],
        needed_by: "2026-12-20T10:00:00Z",
        expires_at: "2026-12-28T20:00:00Z",
        status: "contacted",
        proposed_volunteers: [],
        approved_volunteers: owners,
        provenance: "demo_fixture",
        as_of: "2026-12-14T12:00:00Z",
      })),
      respondHelpRequest: vi.fn(),
      resolveHelpRequest: vi.fn(),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<VolunteerBoard api={api} viewerOwner="layla" />);
    });

    expect(el.textContent).toContain("Needed by: 2026-12-20");
    expect(el.textContent).toContain("Expires: 2026-12-28");
    expect(el.querySelector("[data-testid=demo-pill]")?.textContent).toBe("Demo data");

    const cb = el.querySelector("input[type=checkbox]") as HTMLInputElement;
    await act(async () => {
      cb.click();
    });
    const approveBtn = [...el.querySelectorAll("button")].find((b) => b.textContent === "Approve contact")!;
    await act(async () => {
      approveBtn.click();
    });

    expect(api.approveVolunteerContact).toHaveBeenCalledWith("hr-1", ["faisal"]);
    expect(el.querySelector("[data-testid=help-request-status]")?.textContent).toBe("contacted");
  });

  test("failure path refuses Approve contact when no volunteer is selected", async () => {
    const api: VolunteerApi = {
      listHelpRequests: vi.fn(async () => [
        {
          id: "hr-2",
          requester_owner: "layla",
          requester_handle: "layla",
          district: "Dubai Marina",
          need_text: "Boxes",
          skills: ["moving"],
          needed_by: "2026-12-20T10:00:00Z",
          expires_at: "2026-12-28T20:00:00Z",
          status: "proposed",
          proposed_volunteers: [
            { owner: "faisal", handle: "faisal", district: "Dubai Marina", skills: ["moving"], matched_skills: ["moving"] },
          ],
          approved_volunteers: [],
          provenance: "user_supplied",
          as_of: "2026-12-14T12:00:00Z",
        },
      ]),
      upsertVolunteer: vi.fn(),
      createHelpRequest: vi.fn(),
      approveVolunteerContact: vi.fn(),
      respondHelpRequest: vi.fn(),
      resolveHelpRequest: vi.fn(),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<VolunteerBoard api={api} viewerOwner="layla" />);
    });

    await act(async () => {
      [...el.querySelectorAll("button")].find((b) => b.textContent === "Approve contact")!.click();
    });
    expect(api.approveVolunteerContact).not.toHaveBeenCalled();
    expect(el.querySelector("[role=alert]")?.textContent).toContain("Select at least one");
  });
});
