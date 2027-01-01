"use client";

import Link from "next/link";
import { useState } from "react";
import { Pause, Play, RotateCcw, SkipForward, X } from "lucide-react";
import { BagPhoto } from "./bag-photo";
import { useCart, type CartProduct } from "./cart/cart-provider";
import { buttonClass } from "./ui/button";
import { useBrowserStore, useHydrated, useNow } from "@/lib/browser-store";
import { grinds, shop } from "@/lib/config";
import { cancel, current, demoSubscriptions, pause, restart, resume, skip, type DemoSubscription } from "@/lib/demo-subscriptions";
import { formatGBP, unitPrice } from "@/lib/pricing";
import { arrivalFor, formatDay, fromIsoDay, isoDay, roastDayFor, roastWeek } from "@/lib/roast-week";
import type { Product } from "@/lib/types";

/*
 * The subscription controls from the account page: skip the next bag, pause for a few weeks, cancel,
 * and undo each of those. In the demo store they change the subscriptions kept in this browser; on the
 * subscriptions page they work on an example, so visitors can try them before they sign up.
 */

const status = {
  active: { label: "Active", tone: "bg-sage/20 text-[#3c4a2c]" },
  paused: { label: "Paused", tone: "bg-crema/40 text-roast" },
  cancelled: { label: "Cancelled", tone: "bg-espresso/10 text-muted" },
};

const small = "inline-flex h-10 items-center gap-1.5 rounded-full border px-4 text-sm font-semibold transition disabled:opacity-40";
const outline = `${small} border-line bg-cream hover:border-espresso/40`;
const dark = `${small} border-espresso bg-espresso text-cream hover:bg-roast`;

export function SubscriptionCard({
  sub,
  product,
  now,
  onChange,
}: {
  sub: DemoSubscription;
  product?: CartProduct;
  now: Date;
  onChange: (next: DemoSubscription) => void;
}) {
  const [mode, setMode] = useState<"idle" | "pausing" | "cancelling">("idle");
  const [note, setNote] = useState("");
  const next = fromIsoDay(sub.nextRoast);
  const roastLine = (s: DemoSubscription) => {
    const d = fromIsoDay(s.nextRoast);
    return `roasted ${formatDay(d)}, with you ${formatDay(arrivalFor(d))}`;
  };

  function act(updated: DemoSubscription, message: string) {
    onChange(updated);
    setNote(message);
    setMode("idle");
  }

  return (
    <li className="rounded-[1.5rem] bg-cream p-5 shadow-soft sm:p-6">
      <div className="flex gap-4">
        {product && (
          <span className="relative h-20 w-16 shrink-0 overflow-hidden rounded-xl bg-sand/70">
            <BagPhoto product={product} sizes="64px" crop="bag" />
          </span>
        )}
        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <p className="font-display text-xl leading-tight">{sub.qty > 1 ? `${sub.qty} × ` : ""}{sub.name}</p>
            <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${status[sub.status].tone}`}>{status[sub.status].label}</span>
          </div>
          <p className="mt-1 text-sm text-muted">
            {sub.size} · {grinds[sub.grind].label} · every {sub.every} weeks · {formatGBP(sub.unitPrice * sub.qty)} a delivery, free postage
          </p>
          <p className="mt-3 text-[0.95rem]">
            {sub.status === "active" && <>Next bag {roastLine(sub)}.</>}
            {sub.status === "paused" && <>Paused. Deliveries start again with the roast on {formatDay(next)}.</>}
            {sub.status === "cancelled" && <>Cancelled. No more bags and no more charges.</>}
          </p>
        </div>
      </div>

      <div className="mt-5 flex flex-wrap items-center gap-2">
        {sub.status === "active" && mode === "idle" && (
          <>
            <button type="button" className={outline} onClick={() => act(skip(sub), `Skipped. Your next bag is ${roastLine(skip(sub))}.`)}>
              <SkipForward className="h-4 w-4" aria-hidden="true" /> Skip next bag
            </button>
            <button type="button" className={outline} onClick={() => setMode("pausing")}>
              <Pause className="h-4 w-4" aria-hidden="true" /> Pause
            </button>
            <button type="button" className={`${outline} text-ember`} onClick={() => setMode("cancelling")}>
              <X className="h-4 w-4" aria-hidden="true" /> Cancel
            </button>
          </>
        )}
        {mode === "pausing" && (
          <div role="group" aria-label="Pause for how long?" className="flex flex-wrap items-center gap-2">
            <span className="mr-1 text-sm font-semibold">Pause for</span>
            {[2, 4, 8].map((w) => (
              <button
                key={w}
                type="button"
                className={dark}
                onClick={() => {
                  const p = pause(sub, w);
                  act(p, `Paused for ${w} weeks. We'll start again with the roast on ${formatDay(fromIsoDay(p.nextRoast))}.`);
                }}
              >
                {w} weeks
              </button>
            ))}
            <button type="button" className={outline} onClick={() => setMode("idle")}>Never mind</button>
          </div>
        )}
        {mode === "cancelling" && (
          <div role="group" aria-label="Cancel this subscription?" className="flex flex-wrap items-center gap-2">
            <span className="mr-1 text-sm font-semibold">Cancel {sub.name}? You won&apos;t be charged again.</span>
            <button type="button" className={`${small} border-ember bg-ember text-white hover:bg-ember-dark`} onClick={() => act(cancel(sub), "Cancelled. We won't roast or charge for any more bags. You can restart it here any time.")}>
              Yes, cancel
            </button>
            <button type="button" className={outline} onClick={() => setMode("idle")}>Keep it</button>
          </div>
        )}
        {sub.status === "paused" && mode === "idle" && (
          <>
            <button type="button" className={dark} onClick={() => { const r = resume(sub, now); act(r, `Back on. Your next bag is ${roastLine(r)}.`); }}>
              <Play className="h-4 w-4" aria-hidden="true" /> Resume now
            </button>
            <button type="button" className={`${outline} text-ember`} onClick={() => setMode("cancelling")}>
              <X className="h-4 w-4" aria-hidden="true" /> Cancel
            </button>
          </>
        )}
        {sub.status === "cancelled" && (
          <button type="button" className={dark} onClick={() => { const r = restart(sub, now); act(r, `Restarted. Your next bag is ${roastLine(r)}.`); }}>
            <RotateCcw className="h-4 w-4" aria-hidden="true" /> Restart
          </button>
        )}
      </div>
      <p className="mt-3 min-h-5 text-sm font-medium text-sage" role="status">{note}</p>
      <p className="mt-1 text-xs text-muted">
        Changes made before {roastWeek.cutoffDay} {roastWeek.cutoffTime} count for that {roastWeek.roastDay}&apos;s roast.
      </p>
    </li>
  );
}

/** The subscriptions started from this browser, in the demo store's account page */
export function DemoSubscriptions() {
  const saved = useBrowserStore(demoSubscriptions);
  const hydrated = useHydrated();
  const nowMs = useNow();
  const { products } = useCart();
  if (!hydrated) return <div className="h-28 animate-pulse rounded-card bg-cream" aria-hidden="true" />;
  const now = new Date(nowMs);
  const list = saved.map((s) => current(s, now));
  if (!list.length)
    return (
      <div className="rounded-card border border-dashed border-espresso/20 p-8 text-center">
        <p className="font-display text-2xl">No subscriptions yet</p>
        <p className="mx-auto mt-2 max-w-md text-muted">
          Start one and check out: it shows up here, and you can skip, pause or cancel it. Any coffee every 2 or 4 weeks, with {shop.subscriptionDiscount}% off.
        </p>
        <Link href="/subscriptions" className={buttonClass("dark", "md", "mt-6")}>Start a subscription</Link>
      </div>
    );
  return (
    <ul className="space-y-4">
      {list.map((s) => (
        <SubscriptionCard key={s.id} sub={s} product={products.get(s.productId)} now={now} onChange={(u) => demoSubscriptions.set((all) => all.map((x) => (x.id === u.id ? u : x)))} />
      ))}
    </ul>
  );
}

/** An example subscription to try the controls on, for the subscriptions page. Nothing is saved. */
export function SubscriptionPreview({ product }: { product: Product }) {
  const nowMs = useNow();
  const hydrated = useHydrated();
  const [sub, setSub] = useState<DemoSubscription | null>(null);
  if (!hydrated) return <div className="h-64 animate-pulse rounded-card bg-cream" aria-hidden="true" />;
  const now = new Date(nowMs);
  const example: DemoSubscription = sub ?? {
    id: "example",
    productId: product.id,
    slug: product.slug,
    name: product.name,
    size: "250g",
    grind: "whole",
    every: 2,
    unitPrice: unitPrice(product, "250g", true),
    qty: 1,
    status: "active",
    nextRoast: isoDay(roastDayFor(now)),
    startedAt: now.toISOString(),
  };
  return (
    <div className="overflow-hidden rounded-[2rem] border border-line bg-paper shadow-soft">
      <div className="flex items-center justify-between gap-3 border-b border-line bg-sand/50 px-5 py-3 text-sm">
        <span className="font-semibold">Your account · Subscriptions</span>
        <span className="text-muted">Example: nothing is saved or charged</span>
      </div>
      <ul className="p-4 sm:p-6">
        <SubscriptionCard sub={example} product={product} now={now} onChange={setSub} />
      </ul>
    </div>
  );
}
