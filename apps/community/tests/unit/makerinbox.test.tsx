import { createRoot } from "react-dom/client";
import { act } from "react";
import { afterEach, describe, expect, test, vi } from "vitest";
import MakerInbox, { type MakerApi } from "@/components/MakerInbox";

(globalThis as unknown as { IS_REACT_ACT_ENVIRONMENT: boolean }).IS_REACT_ACT_ENVIRONMENT = true;

afterEach(() => {
  document.body.innerHTML = "";
});

describe("MakerInbox (Stretch 4c)", () => {
  test("renders shop with Demo data, Maker tapped confirm badge, confirm/decline actions, and zero Paid labels", async () => {
    const api: MakerApi = {
      listMakerShops: vi.fn(async () => [
        {
          id: "shop-1",
          owner: "nadia",
          maker_handle: "nadia_baker_demo",
          name: "Nadia's Marina Bakehouse (Demo)",
          district: "Dubai Marina",
          description: "Fresh weekend loaves.",
          template_id: "home_maker_v1",
          photo_url: "/demo/scenes/bakehouse.jpg",
          campaign_posts: [],
          licence_confirmed: true,
          licence_badge: "Maker tapped confirm",
          status: "live",
          provenance: "demo_fixture",
          as_of: "2026-12-14T12:00:00Z",
          items: [
            { id: "item-1", title: "Date & Cardamom Loaf", price_aed: 45, unit_label: "loaf", available: true },
          ],
        },
      ]),
      listMakerOrders: vi.fn(async () => ({
        inbox_orders: [
          {
            id: "ord-1",
            shop_id: "shop-1",
            shop_name: "Nadia's Marina Bakehouse (Demo)",
            district: "Dubai Marina",
            buyer_owner: "layla",
            buyer_handle: "marina_newcomer_demo",
            maker_owner: "nadia",
            maker_handle: "nadia_baker_demo",
            items: [{ item_id: "item-1", title: "Date & Cardamom Loaf", quantity: 1, unit_price_aed: 45, subtotal_aed: 45 }],
            total_aed: 45,
            note: "Pickup 5pm",
            status: "order_requested",
            decline_reason: "",
            payment_status: null,
            status_note: "Order requested — waiting for maker confirm",
            provenance: "demo_fixture",
            as_of: "2026-12-14T12:00:00Z",
          },
        ],
        placed_orders: [],
      })),
      confirmMakerLicence: vi.fn(),
      createMakerOrder: vi.fn(),
      decideMakerOrder: vi.fn(async (id, decision, reason) => ({
        id,
        shop_id: "shop-1",
        shop_name: "Nadia's Marina Bakehouse (Demo)",
        district: "Dubai Marina",
        buyer_owner: "layla",
        buyer_handle: "marina_newcomer_demo",
        maker_owner: "nadia",
        maker_handle: "nadia_baker_demo",
        items: [],
        total_aed: 45,
        note: "",
        status: decision === "confirm" ? "confirmed_by_maker" : "declined",
        decline_reason: reason ?? "",
        payment_status: null,
        status_note: "Confirmed by maker — payment and handover happen outside Majlis.",
        provenance: "demo_fixture",
        as_of: "2026-12-14T12:00:00Z",
      })),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<MakerInbox api={api} viewerOwner="nadia" />);
    });

    expect(el.querySelector("[data-testid=maker-licence-badge]")?.textContent).toBe("Maker tapped confirm");
    expect(el.querySelectorAll("[data-testid=demo-pill]").length).toBeGreaterThanOrEqual(1);
    expect(el.textContent).not.toContain("Paid");

    const confirmBtn = [...el.querySelectorAll("button")].find((b) => b.textContent === "Confirm order")!;
    await act(async () => {
      confirmBtn.click();
    });

    expect(api.decideMakerOrder).toHaveBeenCalledWith("ord-1", "confirm", "");
    expect(el.querySelector("[data-testid=maker-order-status]")?.textContent).toBe("confirmed_by_maker");
    expect(el.textContent).not.toContain("Paid");
  });

  test("failure path blocks declining without a reason", async () => {
    const api: MakerApi = {
      listMakerShops: vi.fn(async () => []),
      listMakerOrders: vi.fn(async () => ({
        inbox_orders: [
          {
            id: "ord-2",
            shop_id: "shop-1",
            shop_name: "Shop",
            district: "Dubai Marina",
            buyer_owner: "b",
            buyer_handle: "b",
            maker_owner: "m",
            maker_handle: "m",
            items: [],
            total_aed: 20,
            note: "",
            status: "order_requested",
            decline_reason: "",
            payment_status: null,
            status_note: "Order requested",
            provenance: "user_supplied",
            as_of: "2026-12-14T12:00:00Z",
          },
        ],
        placed_orders: [],
      })),
      confirmMakerLicence: vi.fn(),
      createMakerOrder: vi.fn(),
      decideMakerOrder: vi.fn(),
    };

    const el = document.createElement("div");
    document.body.appendChild(el);
    await act(async () => {
      createRoot(el).render(<MakerInbox api={api} viewerOwner="m" />);
    });

    const declineBtn = [...el.querySelectorAll("button")].find((b) => b.textContent === "Decline")!;
    await act(async () => {
      declineBtn.click();
    });

    expect(api.decideMakerOrder).not.toHaveBeenCalled();
    expect(el.querySelector("[role=alert]")?.textContent).toContain("reason");
  });
});
