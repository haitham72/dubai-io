"use client";

import { useCallback, useEffect, useState } from "react";
import DemoPill from "@/components/DemoPill";
import * as realApi from "@/lib/api";
import type { MakerOrder, MakerShop } from "@/lib/api";

export interface MakerApi {
  listMakerShops: () => Promise<MakerShop[]>;
  listMakerOrders: () => Promise<{ inbox_orders: MakerOrder[]; placed_orders: MakerOrder[] }>;
  confirmMakerLicence: (shopId: string) => Promise<MakerShop>;
  createMakerOrder: typeof realApi.createMakerOrder;
  decideMakerOrder: (
    orderId: string,
    decision: "confirm" | "decline",
    reason?: string,
  ) => Promise<MakerOrder>;
}

export default function MakerInbox({
  api = realApi,
  viewerOwner,
}: {
  api?: MakerApi;
  viewerOwner?: string | null;
}) {
  const [shops, setShops] = useState<MakerShop[]>([]);
  const [inboxOrders, setInboxOrders] = useState<MakerOrder[]>([]);
  const [placedOrders, setPlacedOrders] = useState<MakerOrder[]>([]);
  const [quantities, setQuantities] = useState<Record<string, number>>({});
  const [declineReasons, setDeclineReasons] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [s, o] = await Promise.all([api.listMakerShops(), api.listMakerOrders()]);
      setShops(s);
      setInboxOrders(o.inbox_orders);
      setPlacedOrders(o.placed_orders);
      setError(null);
    } catch (e) {
      setError((e as Error).message || "Maker inbox unavailable");
    }
  }, [api]);

  useEffect(() => {
    void load();
  }, [load]);

  async function tapConfirmLicence(shopId: string) {
    if (busy) return;
    setBusy(`lic:${shopId}`);
    setError(null);
    try {
      const updated = await api.confirmMakerLicence(shopId);
      setShops((prev) => prev.map((s) => (s.id === shopId ? updated : s)));
    } catch (e) {
      setError((e as Error).message || "Could not confirm licence");
    } finally {
      setBusy(null);
    }
  }

  async function submitOrder(shop: MakerShop) {
    if (busy) return;
    const selected = shop.items
      .map((it) => ({ item: it, quantity: quantities[it.id] ?? 0 }))
      .filter((x) => x.quantity > 0);
    if (selected.length === 0) {
      setError("Pick at least one fixed-price item before sending an order request.");
      return;
    }
    const total = Number(
      selected.reduce((sum, x) => sum + x.item.price_aed * x.quantity, 0).toFixed(2),
    );
    setBusy(`order:${shop.id}`);
    setError(null);
    try {
      const order = await api.createMakerOrder(shop.id, {
        items: selected.map((x) => ({ item_id: x.item.id, quantity: x.quantity })),
        approved: true,
        approved_total_aed: total,
      });
      setPlacedOrders((prev) => [order, ...prev]);
    } catch (e) {
      setError((e as Error).message || "Could not place order request");
    } finally {
      setBusy(null);
    }
  }

  async function decideOrder(orderId: string, decision: "confirm" | "decline") {
    if (busy) return;
    const reason = (declineReasons[orderId] ?? "").trim();
    if (decision === "decline" && !reason) {
      setError("Write a short reason before declining an order.");
      return;
    }
    setBusy(`decide:${orderId}`);
    setError(null);
    try {
      const updated = await api.decideMakerOrder(orderId, decision, reason);
      setInboxOrders((prev) => prev.map((o) => (o.id === orderId ? updated : o)));
    } catch (e) {
      setError((e as Error).message || "Could not update order");
    } finally {
      setBusy(null);
    }
  }

  return (
    <section data-testid="maker-inbox-root">
      {error && (
        <div className="error" role="alert">
          {error}
        </div>
      )}

      <article className="card">
        <h2>Local Maker Shops</h2>
        <p className="meta">
          Fixed prices only. Payment and handover happen outside Majlis — nothing here marks orders as settled or completed in-app.
        </p>
        {shops.length === 0 && <p className="meta">No maker shops available yet.</p>}
        {shops.map((shop) => {
          const isOwner = !!viewerOwner && shop.owner === viewerOwner;
          const total = shop.items.reduce(
            (sum, it) => sum + it.price_aed * (quantities[it.id] ?? 0),
            0,
          );
          return (
            <article key={shop.id} className="card" data-testid="maker-shop-card" style={{ marginTop: 10 }}>
              <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
                <h3 style={{ margin: 0 }}>{shop.name}</h3>
                <span className="why-chip" data-testid="maker-licence-badge">
                  {shop.licence_badge}
                </span>
                {shop.provenance === "demo_fixture" && <DemoPill />}
              </div>
              <p className="meta">
                @{shop.maker_handle} · {shop.district} · template: {shop.template_id}
              </p>
              {shop.description && <p>{shop.description}</p>}
              {isOwner && !shop.licence_confirmed && (
                <button
                  type="button"
                  className="primary"
                  disabled={busy !== null}
                  onClick={() => void tapConfirmLicence(shop.id)}
                >
                  Confirm home-business licence to go live
                </button>
              )}
              <div style={{ marginTop: 8 }}>
                {shop.items.map((it) => (
                  <div key={it.id} className="toggle-row">
                    <span>
                      <strong>{it.title}</strong> · AED {it.price_aed.toFixed(2)} / {it.unit_label}
                    </span>
                    {!isOwner && shop.status === "live" && (
                      <input
                        type="number"
                        min={0}
                        max={20}
                        aria-label={`Quantity for ${it.title}`}
                        value={quantities[it.id] ?? 0}
                        onChange={(e) =>
                          setQuantities((prev) => ({
                            ...prev,
                            [it.id]: Math.max(0, Number(e.target.value) || 0),
                          }))
                        }
                        style={{ width: 64, padding: 6 }}
                      />
                    )}
                  </div>
                ))}
              </div>
              {!isOwner && shop.status === "live" && (
                <div style={{ marginTop: 10 }}>
                  <p className="meta">
                    Order approval total: <strong>AED {total.toFixed(2)}</strong>
                  </p>
                  <button
                    type="button"
                    className="primary"
                    disabled={busy !== null || total <= 0}
                    onClick={() => void submitOrder(shop)}
                  >
                    Send order request
                  </button>
                </div>
              )}
            </article>
          );
        })}
      </article>

      <article className="card" data-testid="maker-orders-inbox">
        <h2>Maker Order Inbox</h2>
        {inboxOrders.length === 0 && <p className="meta">No incoming order requests.</p>}
        {inboxOrders.map((ord) => (
          <article key={ord.id} className="card" data-testid="maker-order-card" style={{ marginTop: 10 }}>
            <div style={{ display: "flex", alignItems: "center", gap: 8, flexWrap: "wrap" }}>
              <strong>
                {ord.shop_name} · AED {ord.total_aed.toFixed(2)}
              </strong>
              <span className="why-chip" data-testid="maker-order-status">
                {ord.status}
              </span>
              {ord.provenance === "demo_fixture" && <DemoPill />}
            </div>
            <p className="meta">
              From @{ord.buyer_handle} · {ord.status_note}
            </p>
            <ul style={{ margin: "6px 0", paddingLeft: 18, fontSize: 13 }}>
              {ord.items.map((it) => (
                <li key={it.item_id}>
                  {it.quantity}x {it.title} (AED {it.subtotal_aed.toFixed(2)})
                </li>
              ))}
            </ul>
            {ord.decline_reason && (
              <p className="meta">
                <strong>Decline reason:</strong> {ord.decline_reason}
              </p>
            )}
            {ord.status === "order_requested" && (
              <div style={{ marginTop: 8 }}>
                <input
                  type="text"
                  aria-label={`Decline reason for ${ord.id}`}
                  placeholder="Reason if declining..."
                  value={declineReasons[ord.id] ?? ""}
                  onChange={(e) =>
                    setDeclineReasons((prev) => ({ ...prev, [ord.id]: e.target.value }))
                  }
                />
                <div className="actions">
                  <button
                    type="button"
                    className="action-box"
                    disabled={busy !== null}
                    onClick={() => void decideOrder(ord.id, "confirm")}
                  >
                    Confirm order
                  </button>
                  <button
                    type="button"
                    className="action-box"
                    disabled={busy !== null}
                    onClick={() => void decideOrder(ord.id, "decline")}
                  >
                    Decline
                  </button>
                </div>
              </div>
            )}
          </article>
        ))}
      </article>

      {placedOrders.length > 0 && (
        <article className="card" data-testid="buyer-placed-orders">
          <h2>Your Order Requests</h2>
          {placedOrders.map((ord) => (
            <div key={ord.id} className="toggle-row">
              <span>
                {ord.shop_name} · AED {ord.total_aed.toFixed(2)}
              </span>
              <span className="why-chip">{ord.status}</span>
            </div>
          ))}
        </article>
      )}
    </section>
  );
}
