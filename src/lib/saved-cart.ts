import { grinds, sizes } from "./config";
import type { CartLine, ShippingMethod } from "./types";

/*
 * The bag as it's kept in the browser. A first visit always starts empty: a saved bag only counts if this
 * version of the shop saved it (it has a savedAt time) and it isn't left over from weeks ago.
 */

export type SavedCart = { lines: CartLine[]; code: string; method: ShippingMethod; savedAt: number };

export const CART_KEY = "cinderfield:cart:v2";
/** Bags saved by earlier versions of the shop, cleared on the next visit */
export const OLD_CART_KEYS = ["cinderfield:cart:v1"];

const DAY = 86_400_000;
/** A bag nobody has touched for this long starts empty again: the coffee in it has been roasted twice since */
export const CART_TTL = 14 * DAY;

export const emptyCart: SavedCart = { lines: [], code: "", method: "standard", savedAt: 0 };

function isLine(l: unknown): l is CartLine {
  if (!l || typeof l !== "object") return false;
  const v = l as Partial<CartLine>;
  return (
    typeof v.productId === "string" &&
    typeof v.slug === "string" &&
    typeof v.name === "string" &&
    typeof v.size === "string" && v.size in sizes &&
    typeof v.grind === "string" && v.grind in grinds &&
    Number.isInteger(v.qty) && (v.qty as number) >= 1 && (v.qty as number) <= 99 &&
    (v.every === undefined || v.every === 2 || v.every === 4)
  );
}

/** Whatever is in storage, as a bag: anything stale, from another version or malformed reads as empty */
export function parseCart(raw: unknown, now: number): SavedCart {
  const v = (raw && typeof raw === "object" ? raw : {}) as Partial<SavedCart>;
  const savedAt = typeof v.savedAt === "number" ? v.savedAt : 0;
  if (!savedAt || now - savedAt > CART_TTL || savedAt > now + DAY) return emptyCart;
  return {
    lines: Array.isArray(v.lines) ? v.lines.filter(isLine) : [],
    code: typeof v.code === "string" ? v.code : "",
    method: v.method === "express" ? "express" : "standard",
    savedAt,
  };
}
