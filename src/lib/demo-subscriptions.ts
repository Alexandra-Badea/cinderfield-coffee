import { browserStore } from "./browser-store";
import { addDays, fromIsoDay, isoDay, roastDayFor } from "./roast-week";
import type { Every, Grind, Order, Size } from "./types";

/*
 * Subscriptions before payments are switched on. They live in this browser, and skip, pause and cancel
 * work on them the way they will in the account once Stripe is connected. Nothing is sent anywhere.
 */

export type DemoSubscription = {
  id: string;
  productId: string;
  slug: string;
  name: string;
  size: Size;
  grind: Grind;
  every: Every;
  /** per delivery, in pence, with the subscription discount */
  unitPrice: number;
  qty: number;
  status: "active" | "paused" | "cancelled";
  /** the Friday the next bag is roasted, YYYY-MM-DD; while paused, the Friday deliveries start again */
  nextRoast: string;
  startedAt: string;
};

export const demoSubscriptions = browserStore<DemoSubscription[]>("cinderfield:subscriptions:v1", [], (v) => (Array.isArray(v) ? (v as DemoSubscription[]) : []));

const weeks = (n: number) => n * 7;

/** The subscriptions an order starts: its first bag is in the order, the next comes `every` weeks after that roast */
export function subscriptionsFrom(order: Order, slugOf: (productId: string) => string | undefined): DemoSubscription[] {
  const first = roastDayFor(new Date(order.createdAt));
  return order.lines
    .filter((l) => l.every)
    .map((l, i) => ({
      id: `${order.id}-${i}`,
      productId: l.productId,
      slug: slugOf(l.productId) ?? "",
      name: l.name,
      size: l.size,
      grind: l.grind,
      every: l.every as Every,
      unitPrice: l.unitPrice,
      qty: l.qty,
      status: "active" as const,
      nextRoast: isoDay(addDays(first, weeks(l.every as Every))),
      startedAt: order.createdAt,
    }));
}

/**
 * Brings a saved subscription up to date: deliveries that have gone out since it was last looked at move the
 * next roast on, and a pause that has ended turns back into an active subscription. The date shown is always
 * one the customer can still change (before that week's Thursday 2pm).
 */
export function current(sub: DemoSubscription, now: Date): DemoSubscription {
  if (sub.status === "cancelled") return sub;
  const earliest = roastDayFor(now);
  let next = fromIsoDay(sub.nextRoast);
  if (next >= earliest) return sub;
  // a pause ends on its own: that bag went out, and the ones after it every `every` weeks
  while (next < earliest) next = addDays(next, weeks(sub.every));
  return { ...sub, status: "active", nextRoast: isoDay(next) };
}

/** Skips the next bag: the one after it comes as usual */
export function skip(sub: DemoSubscription): DemoSubscription {
  return { ...sub, nextRoast: isoDay(addDays(fromIsoDay(sub.nextRoast), weeks(sub.every))) };
}

/** No bags for `n` weeks; deliveries start again by themselves */
export function pause(sub: DemoSubscription, n: number): DemoSubscription {
  return { ...sub, status: "paused", nextRoast: isoDay(addDays(fromIsoDay(sub.nextRoast), weeks(n))) };
}

/** Back on from the next roast that can still take the order */
export function resume(sub: DemoSubscription, now: Date): DemoSubscription {
  const soonest = roastDayFor(now);
  const planned = fromIsoDay(sub.nextRoast);
  return { ...sub, status: "active", nextRoast: isoDay(planned < soonest ? planned : soonest) };
}

export function cancel(sub: DemoSubscription): DemoSubscription {
  return { ...sub, status: "cancelled" };
}

/** A cancelled subscription back on, from the next roast */
export function restart(sub: DemoSubscription, now: Date): DemoSubscription {
  return { ...sub, status: "active", nextRoast: isoDay(roastDayFor(now)) };
}

/** Adds the subscriptions from a demo order to the ones already in this browser */
export function saveDemoSubscriptions(order: Order, slugOf: (productId: string) => string | undefined) {
  const added = subscriptionsFrom(order, slugOf);
  if (added.length) demoSubscriptions.set((list) => [...added, ...list].slice(0, 10));
}
