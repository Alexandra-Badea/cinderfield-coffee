import type { DiscountCode, Review } from "@/lib/types";

/**
 * Example reviews for the demo store, shown when no database is connected and labelled as examples on the
 * site. They're written the way customers write: specific, uneven, a few with a gripe. The database only gets
 * them if SEED_SAMPLE_REVIEWS is set (see scripts/migrate.mjs); a real shop starts with none.
 */
export const reviews: Review[] = [
  { id: "r1", productId: "p-pink-bourbon", author: "Jonah", rating: 5, body: "Honestly tastes like red grapes. V60, 15g to 250g, ground a bit finer than I normally would. Best coffee I've made at home.", createdAt: "2026-12-18" },
  { id: "r2", productId: "p-morning-field", author: "Hannah K.", rating: 5, body: "Third bag now. It's what's in the cafetière most mornings and it copes fine when I leave it brewing too long, which is often.", createdAt: "2026-12-14" },
  { id: "r3", productId: "p-guji", author: "Noah", rating: 5, body: "My partner \"doesn't like fruity coffee\" and finished the bag before me. Big blueberry, especially on the Aeropress.", createdAt: "2026-12-08" },
  { id: "r4", productId: "p-night-shift", author: "Marcus", rating: 5, body: "Finally an espresso that doesn't vanish in oat milk. I'm pulling 18g in, 40g out, about 28 seconds.", createdAt: "2026-12-03" },
  { id: "r5", productId: "p-decaf", author: "Ruth", rating: 5, body: "I can have a cup after dinner again and it actually tastes of something. The box didn't fit our letterbox though, the neighbour took it in.", createdAt: "2026-12-01" },
  { id: "r6", productId: "p-morning-field", author: "Tom", rating: 4, body: "Good in a flat white. Straight through my Gaggia it's a bit soft for me, so I've gone over to Night Shift for espresso.", createdAt: "2026-11-30" },
  { id: "r7", productId: "p-cerrado", author: "Chloe", rating: 5, body: "Tastes like chocolate digestives, in a good way. My go-to for lattes now.", createdAt: "2026-11-23" },
  { id: "r8", productId: "p-pink-bourbon", author: "Sofia", rating: 4, body: "Lovely and floral once it cools down a bit. £12.50 a bag is a treat price for me though, not an every-week one.", createdAt: "2026-11-16" },
  { id: "r9", productId: "p-morning-field", author: "Priya", rating: 5, body: "Ordered on a Wednesday night, came Monday like it said. Stamped roasted Friday and you can smell it the second you cut the bag open.", createdAt: "2026-11-09" },
  { id: "r10", productId: "p-guji", author: "Amira", rating: 4, body: "Wild as espresso. Took me four shots to dial in and I wasted a fair bit. As filter it was lovely straight away.", createdAt: "2026-10-28" },
  { id: "r11", productId: "p-night-shift", author: "Ella", rating: 3, body: "Tasty but darker than I expected, a bit smoky in the moka pot. Better once I turned the heat down, so maybe that was me.", createdAt: "2026-10-21" },
  { id: "r12", productId: "p-huehue", author: "Daniel", rating: 4, body: "A safe pick for guests who like normal coffee. Chocolate orange is fair. Nice, not life-changing.", createdAt: "2026-10-12" },
];

/** Starting discount codes. With Supabase connected they live in the discount_codes table. */
export const discountCodes: DiscountCode[] = [
  { code: "WELCOME10", kind: "percent", value: 10, minSubtotal: 0, active: true, description: "10% off your first order" },
  { code: "FREESHIP", kind: "shipping", value: 0, minSubtotal: 1500, active: true, description: "Free standard delivery over £15" },
  { code: "BREW5", kind: "amount", value: 500, minSubtotal: 3000, active: true, description: "£5 off orders over £30" },
  { code: "SUMMER25", kind: "percent", value: 25, minSubtotal: 0, active: false, description: "Summer sale (expired)" },
];
