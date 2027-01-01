# Cinderfield Coffee Roasters

A complete online shop for a small-batch coffee roaster: catalogue, bag, checkout, subscriptions, customer accounts and an admin for the owner. Built with Next.js, Supabase and Stripe, and ready to hand over to a real roastery. Live at [cinderfield.pagesbyalexa.com](https://cinderfield.pagesbyalexa.com).

![The Cinderfield home page](docs/screenshots/home.webp)

> Cinderfield is a sample brand: the coffees, prices, example reviews and the rendered photos are placeholders for the roaster's own. Until live Stripe keys are added, the site shows a one-line "demo store" notice with the Stripe test card, keeps itself out of search engines, and no real money changes hands.
>
> Built by Alexandra Badea · [Pages by Alexa](https://pagesbyalexa.com)

## What's in it

**For customers**

- Shop with search, filters (roast, type, flavour) and sorting. Filters live in the URL, so a filtered page can be shared or bookmarked.
- A 3D home page: the week's coffees as bags you can spin with a finger or a mouse, among drifting beans and embers. Click a bag to open its page.
- "Roasted Friday", a film you scroll through on the home page: green beans in the sack, the drum turning as they brown, the cooling tray, the bag sealed and stamped on the packing bench, and Monday's cup. Frames drawn on a canvas, with steam over the tray and the cup; phones get their own upright frames, and reduced motion gets the five scenes as stills.
- A product photo for every coffee: the bag on an oak table, same set and light for each, its label printed with the name, origin and a "Roasted: ____" stamp.
- Product pages with that photo and the 3D bag one tap away, tasting notes, origin details, a brew recipe for that coffee, reviews and structured data for search engines. On a phone, an "Add to bag" bar follows you down the page.
- The delivery promise in plain words everywhere it matters (hero, product pages, footer, delivery page, emails): order by Thursday 2pm, roasted Friday, with you Monday. Roast day and cut-off live in one file, `src/lib/roast-week.ts`.
- A slide-out bag that's saved between visits, shows how far you are from free delivery and syncs across tabs. A first visit always starts with an empty bag, and a bag left for two weeks is forgotten.
- Discount codes: percentage off, fixed amount off, free delivery, with optional minimum spend. Try `WELCOME10`.
- Subscriptions every 2 or 4 weeks at 10% off with free delivery, and a subscription builder that shows the price per delivery, per month and what it saves in a year. The subscriptions page has the account's controls to try on an example: skip the next bag, pause for 2, 4 or 8 weeks, resume, cancel and restart, with the next roast and delivery dates updating as you go. In the demo store they work on the subscriptions you start from your browser too.
- A coffee finder quiz: four questions score every coffee in stock and explain why the match fits. Results have their own URL.
- Brew guides with a coffee-to-water calculator and a "fix my coffee" section.
- Customer accounts: sign up, sign in, forgot/reset password, change name and password, order history, and subscriptions with their next delivery date. "Update card or cancel" opens Stripe's customer portal.
- Emails that look like the shop: an animated welcome for newsletter sign-ups (with one-click unsubscribe), an order confirmation with a picture of each bag, and matching templates for Supabase's account emails (confirm your email, reset password, sign-in link, change email, invite).
- A 404 page with a coffee stirring itself, and an error page that offers to try again.

**For the owner** (`/admin`)

- Dashboard: sales over 30 days, average order, how many bags to roast on Friday, best sellers and low stock.
- Orders that move from paid to roasting, shipped and delivered, with search and status filters.
- Edit prices and stock, feature a coffee on the home page or take it off sale. The shop updates immediately.
- Create discount codes and switch them off.

**Under the hood**

- The server re-prices every order from the database. The browser sends what's in the bag, never what it costs.
- Row Level Security on every table: customers can only read their own orders, and only admins can change products, orders and codes. The admin pages are locked by the database, not just hidden.
- Payments are confirmed twice over: the order page checks with Stripe, and the signed Stripe webhook does the same. Either can arrive first and repeats change nothing, so an order is never lost or counted twice.
- Every subscription renewal Stripe charges becomes a new order to roast, with stock taken off.
- The database sets itself up: each build applies any new migrations and loads the starting catalogue into an empty shop.
- Pages are prerendered and the catalogue is cached, then refreshed the moment an admin saves a change.
- Accessible: real buttons and form labels, visible focus, a skip link, keyboard-friendly quiz, drawer and menu, and no animation for people who've turned motion off.
- The 3D is three.js through React Three Fiber, loaded after the page and only where it can run: phones and laptops get a lighter scene, it pauses when scrolled out of view, and anyone with reduced motion, data saver or no WebGL gets the same bags drawn flat, so nothing is ever missing.
- Tests for pricing and discounts, the coffee finder, roast days and cut-offs (London time, across the clocks changing), the saved bag, the subscription controls, the example-review migration, and every database security rule (run against real Postgres in memory with PGlite).

## Screenshots

| | |
|---|---|
| ![Shop with filters](docs/screenshots/shop.webp) | ![Product page](docs/screenshots/product.webp) |
| ![The bag](docs/screenshots/bag.webp) | ![Coffee finder result](docs/screenshots/finder.webp) |
| ![Skip, pause or cancel, on the subscriptions page](docs/screenshots/subscriptions.webp) | ![Admin dashboard](docs/screenshots/admin.webp) |

![Roasted Friday, the film on the home page](docs/screenshots/roast-day.webp)

![Orders in the admin](docs/screenshots/admin-orders.webp)

![On a phone](docs/screenshots/mobile.webp)

## Stack

Next.js 16 (App Router, Cache Components) · React 19 · TypeScript · Tailwind CSS 4 · three.js with React Three Fiber · Supabase (Postgres, Auth, Row Level Security) · Stripe Checkout and webhooks · Resend · Vitest and PGlite · Vercel

## Running it

You need Node 20 or newer.

### On your machine

```bash
npm install
npm run dev
```

Open http://localhost:3000. With no keys, the shop runs on the catalogue in `src/data`, orders and admin changes are kept in your browser, and checkout takes no payment. Copy `.env.example` to `.env.local` and fill it in to connect Supabase and Stripe; `npm run db:migrate` then sets up the database.

### Deploying on Vercel, with Supabase and Stripe

1. **Import the repository** on [vercel.com/new](https://vercel.com/new). It deploys straight away, with no database and no payments.
2. **Add Supabase** from the project's Storage tab (Create Database → Supabase). Vercel creates the database and adds its keys to the project. The next build creates the tables and the starting coffees. For a demo store, also add `SEED_SAMPLE_REVIEWS` = `true`.
3. **Add Stripe** from the Vercel Marketplace (or paste your own test keys as `STRIPE_SECRET_KEY`). Checkout now goes through Stripe.
4. **Give it its address.** This shop is served at `cinderfield.pagesbyalexa.com` by Cloudflare: a route on the pagesbyalexa.com worker passes every request on to the Vercel deployment (see `worker/cinderfield.js` in [personal-site](https://github.com/Alexandra-Badea/personal-site)), so nothing is set up in Vercel. The worker marks each request with an `x-pagesbyalexa-proxy` header, and `next.config.ts` sends anyone who opens `cinderfield-coffee.vercel.app` directly to the real address. Links in emails, Stripe and social previews use `publicUrl` in `src/lib/config.ts`. For your own shop, either add your domain in Vercel → Settings → Domains and set `publicUrl` to it, or put it behind a proxy the same way; and change `VERCEL_HOST` in `next.config.ts` to your project's vercel.app address.
5. **Tell Supabase where the site lives.** In Supabase → Authentication → URL Configuration, set the Site URL to the shop's address and add `https://your-shop.com/**` to the redirect URLs, so confirmation and password-reset links come back to the shop.
6. **Add the Stripe webhook** (recommended): in Stripe → Developers → Webhooks, add `https://your-shop.com/api/stripe/webhook` with the events `checkout.session.completed`, `checkout.session.async_payment_succeeded`, `checkout.session.expired` and `invoice.paid`, then save its signing secret as `STRIPE_WEBHOOK_SECRET` in Vercel. Orders go through without it, but subscription renewals need it.
7. **Turn on Stripe's customer portal** (Stripe → Settings → Billing → Customer portal → Save), so customers can update their card or cancel.
8. **Set up the emails** (see [Emails](#emails) below).
9. **Redeploy**, create your account on the site, and make it an admin in Supabase's SQL editor:

   ```sql
   update public.profiles set role = 'admin'
   where id = (select id from auth.users where email = 'you@example.com');
   ```

To try a payment, use the card `4242 4242 4242 4242` with any future date and any CVC.

### Going live for a real shop

- Replace the coffees in `src/data/products.ts` (then `npm run db:seed-file`), or edit them in the admin.
- Don't set `SEED_SAMPLE_REVIEWS`, so the shop starts with real reviews only.
- Set `SHOP_EMAIL` to the shop's email and `SHOP_ADDRESS` to the roastery's postal address (lines separated by `|`), and check the privacy and terms pages against the business.
- Check roast day, cut-off and delivery days in `src/lib/roast-week.ts` and `shipping` in `src/lib/config.ts` against the roaster's courier.
- Replace the rendered photos and film frames with the roaster's own (see [scripts/photos/README.md](scripts/photos/README.md#swapping-in-real-photos)).
- Switch on Stripe's emails for successful payments (Stripe → Settings → Customer emails), so customers get a receipt.
- Give Supabase your own email sender (see [Emails](#emails)), since its built-in one only sends to the project's own team.
- Add the live Stripe keys and a live webhook. The demo-store notice and the noindex tag go away on their own.

## Emails

There are two kinds, and both are designed to match the shop: a dark header with an animated pour, cream body, glowing ember button. They are table-based HTML so they hold up in Gmail, Outlook and Apple Mail, and the animation is a GIF, so it plays everywhere that shows images.

**Account emails** are sent by Supabase. Paste each file from `supabase/templates` into Supabase → Authentication → Emails, with its subject:

| Template | File | Subject |
|---|---|---|
| Confirm sign up | `confirmation.html` | Confirm your email for Cinderfield |
| Reset password | `recovery.html` | Choose a new password |
| Magic link | `magic-link.html` | Your sign-in link |
| Change email address | `email-change.html` | Confirm your new email address |
| Invite user | `invite.html` | You've been invited to Cinderfield |

Supabase's built-in sender only delivers to the members of your Supabase team, so for real customers add your own under Authentication → Emails → SMTP Settings. With Resend that's host `smtp.resend.com`, port `465`, user `resend` and your API key as the password.

**Shop emails** (newsletter welcome, order confirmation) are sent through [Resend](https://resend.com) when `RESEND_API_KEY` and `EMAIL_FROM` are set. Verify your domain in Resend first. The images load from the live site's `public/email` folder.

To change the design, edit `src/emails/templates.ts` and run `npm run email:templates`. It rewrites `supabase/templates` and saves previews of every email to `email-previews/`, to open in a browser.

## Scripts

| Command | What it does |
|---|---|
| `npm run dev` | Start the development server |
| `npm run build` / `npm start` | Production build (sets up the database first, if one is connected) and server |
| `npm run db:migrate` | Apply new migrations and load the starting catalogue |
| `npm test` | Run the tests (pricing, coffee finder, database security rules) |
| `npm run lint` | ESLint |
| `npm run typecheck` | TypeScript, without building |
| `npm run db:seed-file` | Rebuild `supabase/seed.sql` (and the sample reviews) from `src/data` |
| `npm run email:templates` | Rebuild the Supabase email templates and write email previews |
| `sh scripts/photos/run.sh` | Render the product photos and the roast-day film in Blender (see [scripts/photos/README.md](scripts/photos/README.md)) |

## Where things are

```
src/
  app/                  pages and routes
    admin/              the owner's dashboard, orders, products and codes (+ server actions)
    api/checkout/       prices the bag on the server and starts Stripe Checkout
    api/stripe/webhook/ confirms payments and records subscription renewals
    account/            sign in, details, subscriptions and orders
  components/           UI, including the cart, quiz and admin tables
    three/              the 3D bags, beans and embers (three.js)
  emails/               every email, as HTML built in code
  data/                 the demo catalogue, reviews and discount codes
  lib/
    pricing.ts          every price, discount and delivery rule, in one place
    checkout.ts         checks a bag against the catalogue and stock
    catalog.ts          reads products and reviews (cached), from Supabase or src/data
    fulfil.ts           marks orders paid, emails the confirmation, turns renewals into orders
    email.ts            sends through Resend and signs unsubscribe links
    finder.ts           the coffee finder's scoring
    browser-store.ts    local storage for the bag and demo data, without effects
  proxy.ts              keeps the Supabase session fresh
scripts/migrate.mjs     sets up and updates the database on every build
scripts/photos/         renders the product photos and the roast-day film (Blender)
supabase/
  migrations/           tables, security rules and the stock function
  templates/            the account emails, to paste into Supabase
  tests/                tests for every security rule, on an in-memory Postgres
```

## A few decisions

- **Prices are in pence**, as integers, everywhere. No floating-point pennies.
- **One pricing module** (`src/lib/pricing.ts`) is used by the bag, the checkout API and the admin, so the number a customer sees is the number they're charged.
- **It runs with or without its services.** With no keys, the same components and pricing run on built-in data, so the shop can be previewed anywhere; Supabase and Stripe switch on as their keys appear.
- **One set of colours makes every bag.** The same few colours and a pattern draw the flat SVG bag, print the 3D one and print the label on the rendered product photo, so the three always match. A new coffee gets its drawn and 3D bag straight away, and its photo from one render (or a real shoot) later.
- **Motion that's always optional.** Scroll reveals use CSS scroll-driven animations, and everything that moves, 3D included, stands still for people who've asked for less motion.

## Not built yet

- Shipping emails ("your coffee is on its way") when an order is marked shipped in the admin. They'd use the same templates and Resend.
- Gift subscriptions.

## Copyright

© 2026 Alexandra Badea. All rights reserved: the code is public to read, but please ask before reusing it. The fonts (Bricolage Grotesque, Instrument Serif and Instrument Sans) are under the SIL Open Font License; see `src/fonts/OFL.txt`.
