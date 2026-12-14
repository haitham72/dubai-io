import { createRoot } from "react-dom/client";
import { act } from "react";
import { afterEach, describe, expect, test, vi } from "vitest";
import ImpactStrip, { type ImpactApi } from "@/components/ImpactStrip";

(globalThis as unknown as { IS_REACT_ACT_ENVIRONMENT: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

afterEach(() => {
  document.body.innerHTML = "";
});

describe("ImpactStrip", () => {
  test("renders wins and honesty counters with Demo data pill and opens event list on click", async () => {
    const api: ImpactApi = {
      getImpactSummary: vi.fn(async () => ({
        as_of: "2026-12-14T12:00:00Z",
        metrics: [
          {
            key: "answered_with_sources",
            label: "Answered with sources",
            category: "win",
            count: 3,
            live_count: 1,
            demo_count: 2,
            has_demo_data: true,
            provenance: "mixed",
            as_of: "2026-12-14T12:00:00Z",
          },
          {
            key: "no_answer",
            label: "No answer",
            category: "honesty",
            count: 1,
            live_count: 1,
            demo_count: 0,
            has_demo_data: false,
            provenance: "user_supplied",
            as_of: "2026-12-14T12:00:00Z",
          },
        ],
      })),
      getImpactEvents: vi.fn(async (metric: string) => [
        {
          id: "ie-1",
          metric_key: metric,
          entity_type: "post",
          entity_id: "p-1",
          actor: "marina_newcomer_demo",
          summary: "Newcomer question answered from 2 resident posts",
          provenance: "demo_fixture",
          as_of: "2026-12-14T12:00:00Z",
        },
      ]),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<ImpactStrip api={api} />);
    });

    expect(el.textContent).toContain("Answered with sources");
    expect(el.textContent).toContain("No answer (honesty)");
    expect(el.querySelectorAll("[data-testid=demo-pill]").length).toBe(1);

    const btn = el.querySelector("[data-testid=impact-metric-answered_with_sources]") as HTMLButtonElement;
    await act(async () => {
      btn.click();
    });

    expect(api.getImpactEvents).toHaveBeenCalledWith("answered_with_sources", 50);
    expect(el.querySelector("[data-testid=impact-event-drawer]")?.textContent).toContain(
      "Newcomer question answered from 2 resident posts",
    );
  });

  test("failure path shows honest error when summary fails", async () => {
    const api: ImpactApi = {
      getImpactSummary: vi.fn(async () => {
        throw new Error("Impact service offline");
      }),
      getImpactEvents: vi.fn(async () => []),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<ImpactStrip api={api} />);
    });

    expect(el.querySelector("[role=alert]")?.textContent).toContain("Impact service offline");
  });
});
