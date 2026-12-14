import { createRoot } from "react-dom/client";
import { act } from "react";
import { afterEach, describe, expect, test, vi } from "vitest";
import HelperRecordCard, { type HelperRecordApi } from "@/components/HelperRecordCard";

(globalThis as unknown as { IS_REACT_ACT_ENVIRONMENT: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

afterEach(() => {
  document.body.innerHTML = "";
});

describe("HelperRecordCard (Stretch 4a)", () => {
  test("renders event counts with Demo data pill and increments thanks on tap", async () => {
    const api: HelperRecordApi = {
      getHelperRecord: vi.fn(async () => ({
        handle: "huda_demo",
        answers_cited: 2,
        questions_resolved: 1,
        thanks_received: 3,
        has_demo_data: true,
        provenance: "demo_fixture",
        as_of: "2026-12-14T12:00:00Z",
      })),
      thankHelper: vi.fn(async () => ({
        thanked: true,
        thanks_received: 4,
      })),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<HelperRecordCard handle="huda_demo" canThank api={api} />);
    });

    expect(el.querySelector("[data-testid=helper-answers-cited]")?.textContent).toContain("2");
    expect(el.querySelector("[data-testid=helper-questions-resolved]")?.textContent).toContain("1");
    expect(el.querySelector("[data-testid=helper-thanks-received]")?.textContent).toContain("3");
    expect(el.querySelector("[data-testid=demo-pill]")?.textContent).toBe("Demo data");

    const thanksBtn = [...el.querySelectorAll("button")].find((b) => b.textContent === "Say thanks")!;
    await act(async () => {
      thanksBtn.click();
    });

    expect(api.thankHelper).toHaveBeenCalledWith("huda_demo");
    expect(el.querySelector("[data-testid=helper-thanks-received]")?.textContent).toContain("4");
  });

  test("failure path surfaces error when thankHelper fails", async () => {
    const api: HelperRecordApi = {
      getHelperRecord: vi.fn(async () => ({
        handle: "huda_demo",
        answers_cited: 0,
        questions_resolved: 0,
        thanks_received: 0,
        has_demo_data: false,
        provenance: "user_supplied",
        as_of: "2026-12-14T12:00:00Z",
      })),
      thankHelper: vi.fn(async () => {
        throw new Error("You cannot thank yourself");
      }),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<HelperRecordCard handle="huda_demo" canThank api={api} />);
    });

    await act(async () => {
      [...el.querySelectorAll("button")].find((b) => b.textContent === "Say thanks")!.click();
    });
    expect(el.querySelector("[role=alert]")?.textContent).toContain("You cannot thank yourself");
  });
});
