import { describe, expect, it } from "vitest";
import { cancel, current, pause, restart, resume, skip, subscriptionsFrom, type DemoSubscription } from "./demo-subscriptions";
import type { Order } from "./types";

// Monday 5 January 2026, 10am in London
const monday = new Date(Date.UTC(2026, 0, 5, 10));

const order: Order = {
  id: "demo-1",
  number: 1001,
  createdAt: monday.toISOString(),
  email: "a@b.co",
  name: "Ann",
  address: null,
  shippingMethod: "standard",
  lines: [
    { productId: "p-morning-field", name: "Morning Field", size: "250g", grind: "whole", qty: 1, unitPrice: 855, every: 2 },
    { productId: "p-guji", name: "Guji Natural", size: "250g", grind: "filter", qty: 1, unitPrice: 1200 },
  ],
  subtotal: 2055,
  discount: 0,
  shipping: 0,
  total: 2055,
  code: null,
  status: "paid",
};

const sub = (over: Partial<DemoSubscription> = {}): DemoSubscription => ({ ...subscriptionsFrom(order, () => "morning-field")[0], ...over });

describe("demo subscriptions", () => {
  it("start from the order's subscription lines, the next bag two roasts on", () => {
    const list = subscriptionsFrom(order, () => "morning-field");
    expect(list).toHaveLength(1);
    // first bag roasted Friday 9 January with the order; the next on Friday 23 January
    expect(list[0]).toMatchObject({ name: "Morning Field", every: 2, status: "active", nextRoast: "2026-01-23", slug: "morning-field" });
  });

  it("skip moves the next bag on by one interval", () => {
    expect(skip(sub()).nextRoast).toBe("2026-02-06");
  });

  it("pause holds deliveries for a number of weeks", () => {
    const p = pause(sub(), 4);
    expect(p.status).toBe("paused");
    expect(p.nextRoast).toBe("2026-02-20");
  });

  it("resume brings a paused subscription back at the next roast", () => {
    expect(resume(pause(sub(), 4), monday)).toMatchObject({ status: "active", nextRoast: "2026-01-09" });
  });

  it("cancel and restart", () => {
    const c = cancel(sub());
    expect(c.status).toBe("cancelled");
    expect(current(c, new Date(Date.UTC(2026, 5, 1))).status).toBe("cancelled");
    expect(restart(c, monday)).toMatchObject({ status: "active", nextRoast: "2026-01-09" });
  });

  it("catches up on deliveries that went out since the last visit", () => {
    // three weeks later (Monday 26 January): the 23 January bag has gone, the next is 6 February
    expect(current(sub(), new Date(Date.UTC(2026, 0, 26, 10))).nextRoast).toBe("2026-02-06");
  });

  it("turns a finished pause back on", () => {
    const p = pause(sub(), 2); // restarts with the 6 February roast
    const later = current(p, new Date(Date.UTC(2026, 1, 9, 10))); // Monday 9 February: that bag has gone
    expect(later).toMatchObject({ status: "active", nextRoast: "2026-02-20" });
  });
});
