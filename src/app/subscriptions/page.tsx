import type { Metadata } from "next";
import { CalendarClock, Coffee, Flame, PiggyBank, RefreshCw, SlidersHorizontal, Truck } from "lucide-react";
import { SubscriptionBuilder } from "@/components/subscription-builder";
import { SubscriptionPreview } from "@/components/subscription-manager";
import { getProducts } from "@/lib/catalog";
import { shop } from "@/lib/config";

export const metadata: Metadata = {
  title: "Coffee subscriptions",
  description: `Any coffee, roasted fresh and posted every 2 or 4 weeks. ${shop.subscriptionDiscount}% off every bag and free delivery. Change or cancel anytime.`,
};

const perks = [
  { icon: PiggyBank, t: `${shop.subscriptionDiscount}% off every bag`, d: "For as long as you subscribe." },
  { icon: Truck, t: "Free delivery", d: "On every order, whatever the size." },
  { icon: SlidersHorizontal, t: "Skip, pause or cancel", d: "Any time, from your account, in two taps." },
];

const timeline = [
  { icon: CalendarClock, t: "By Thursday 2pm", d: "Choose your coffee and how often. You pay for the first bag now." },
  { icon: Flame, t: "Friday", d: "We roast it in a small batch and post it that afternoon, in a letterbox-friendly box." },
  { icon: Coffee, t: "Monday", d: "It's on your doormat, three days rested, which is when it tastes best." },
  { icon: RefreshCw, t: "Then, every 2 or 4 weeks", d: "The next bag comes the same way, with a receipt each time. Skip one whenever you like." },
];

const faqs = [
  { q: "When am I charged?", a: "Your first bag is paid at checkout. After that, your card is charged every 2 or 4 weeks from that day, just before the next roast. No fees and no minimum term." },
  { q: "Can I skip a bag, pause or cancel?", a: "Yes, yourself, from your account, as in the example above. Anything you change by Thursday 2pm counts for that Friday's roast. No phone calls, no forms, no fees." },
  { q: "Can I change my coffee or how often it comes?", a: "Yes. Email us by Thursday 2pm and we'll switch the next delivery to any coffee in the shop, or change the size, grind or frequency." },
  { q: "How do I update my card?", a: "From your account: it opens a secure page from Stripe, our payment provider, where you can change your card in a couple of clicks." },
  { q: "What if I'm away?", a: "Pause your subscription for 2, 4 or 8 weeks from your account. It starts again by itself, or you can resume it sooner." },
  { q: "Can I give a subscription as a gift?", a: "Gift subscriptions of 3, 6 or 12 deliveries are coming soon. Until then, you can send any order to a different address at checkout." },
];

export default async function SubscriptionsPage() {
  const products = await getProducts();
  return (
    <>
      <section className="container-x pb-14 pt-12 md:pb-20 md:pt-20">
        <div className="max-w-3xl animate-rise">
          <p className="eyebrow">Subscriptions</p>
          <h1 className="mt-4 text-[2.6rem] leading-[1.04] sm:text-6xl">
            Fresh coffee, on repeat.
          </h1>
          <p className="mt-6 max-w-xl text-lg text-roast">
            Any coffee from the shop, roasted for you and posted every two or four weeks, so you never open an empty bag on a Monday morning.
          </p>
        </div>
        <ul className="mt-10 grid gap-3 sm:grid-cols-3">
          {perks.map(({ icon: Icon, t, d }) => (
            <li key={t} className="flex items-center gap-4 rounded-card bg-cream p-5 shadow-soft">
              <span className="grid h-11 w-11 shrink-0 place-items-center rounded-full bg-ember/10 text-ember"><Icon className="h-5 w-5" aria-hidden="true" /></span>
              <span><span className="block font-display text-xl">{t}</span><span className="text-sm text-muted">{d}</span></span>
            </li>
          ))}
        </ul>
      </section>

      <section className="container-x" aria-labelledby="build-title">
        <h2 id="build-title" className="mb-8 text-3xl md:text-4xl">Build your subscription</h2>
        <SubscriptionBuilder products={products} />
      </section>

      <section className="container-x grid gap-10 pt-24 md:pt-32 lg:grid-cols-[1fr_1.3fr] lg:items-center" aria-labelledby="controls-title">
        <div>
          <h2 id="controls-title" className="text-3xl md:text-4xl">Skip, pause or cancel in two taps</h2>
          <p className="mt-4 max-w-md text-lg text-roast">
            Away for a fortnight? Still got half a bag? This is your subscription as it appears in your account. Try the buttons: it&apos;s an example, so nothing changes.
          </p>
        </div>
        <SubscriptionPreview product={products.find((p) => p.slug === "morning-field") ?? products[0]} />
      </section>

      <section className="container-x pt-24 md:pt-32" aria-labelledby="next-title">
        <h2 id="next-title" className="text-3xl md:text-4xl">What happens next</h2>
        <ol className="relative mt-10 grid gap-8 md:grid-cols-4 md:gap-6">
          <span className="absolute left-[1.35rem] top-2 h-[calc(100%-1rem)] w-px bg-line md:left-0 md:top-[1.35rem] md:h-px md:w-full" aria-hidden="true" />
          {timeline.map(({ icon: Icon, t, d }) => (
            <li key={t} className="relative flex gap-4 md:block">
              <span className="relative grid h-11 w-11 shrink-0 place-items-center rounded-full bg-espresso text-cream ring-8 ring-paper"><Icon className="h-5 w-5" aria-hidden="true" /></span>
              <span className="md:mt-5 md:block">
                <span className="block font-display text-xl">{t}</span>
                <span className="mt-1 block text-roast">{d}</span>
              </span>
            </li>
          ))}
        </ol>
      </section>

      <section className="container-x grid gap-10 pt-24 md:grid-cols-[1fr_1.6fr] md:pt-32" aria-labelledby="faq-title">
        <div>
          <h2 id="faq-title" className="text-3xl md:text-4xl">Questions, answered</h2>
          <p className="mt-4 text-roast">
            Anything else? Email <a href={`mailto:${shop.email}`} className="font-semibold underline decoration-line underline-offset-2">{shop.email}</a> and a real person will reply.
          </p>
        </div>
        <div className="divide-y divide-line border-y border-line">
          {faqs.map((f) => (
            <details key={f.q} className="group py-5">
              <summary className="flex cursor-pointer list-none items-center justify-between gap-6 font-display text-xl [&::-webkit-details-marker]:hidden">
                {f.q}
                <span className="grid h-8 w-8 shrink-0 place-items-center rounded-full border border-line text-lg transition group-open:rotate-45" aria-hidden="true">+</span>
              </summary>
              <p className="mt-3 max-w-2xl text-roast">{f.a}</p>
            </details>
          ))}
        </div>
      </section>
    </>
  );
}
