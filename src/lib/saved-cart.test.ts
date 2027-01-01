import { describe, expect, it } from "vitest";
import { CART_TTL, emptyCart, parseCart } from "./saved-cart";

const now = Date.UTC(2027, 0, 6, 10);
const line = { productId: "p-morning-field", slug: "morning-field", name: "Morning Field", size: "250g", grind: "whole", qty: 1 };

describe("the saved bag", () => {
  it("starts empty on a first visit", () => {
    expect(parseCart(null, now)).toEqual(emptyCart);
    expect(parseCart(undefined, now).lines).toHaveLength(0);
  });

  it("ignores a bag saved without a time, as earlier versions did", () => {
    expect(parseCart({ lines: [line], code: "", method: "standard" }, now).lines).toHaveLength(0);
  });

  it("forgets a bag left alone for more than two weeks", () => {
    expect(parseCart({ lines: [line], savedAt: now - CART_TTL - 1 }, now).lines).toHaveLength(0);
    expect(parseCart({ lines: [line], savedAt: now - CART_TTL + 60_000 }, now).lines).toHaveLength(1);
  });

  it("ignores a time from the future", () => {
    expect(parseCart({ lines: [line], savedAt: now + 3 * 86_400_000 }, now).lines).toHaveLength(0);
  });

  it("keeps a recent bag and drops lines it can't price", () => {
    const bag = parseCart(
      {
        lines: [line, { ...line, qty: 0 }, { ...line, size: "500g" }, { ...line, grind: "turkish" }, { ...line, every: 3 }, "junk", { ...line, every: 2, qty: 2 }],
        code: "WELCOME10",
        method: "express",
        savedAt: now - 1000,
      },
      now,
    );
    expect(bag.lines).toEqual([line, { ...line, every: 2, qty: 2 }]);
    expect(bag.code).toBe("WELCOME10");
    expect(bag.method).toBe("express");
  });
});
