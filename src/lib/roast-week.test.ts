import { describe, expect, it } from "vitest";
import { arrivalFor, formatDay, isoDay, roastDayFor } from "./roast-week";

// London times written as UTC: GMT in January, BST (UTC+1) in July
const jan = (day: number, hour: number, minute = 0) => new Date(Date.UTC(2026, 0, day, hour, minute));

describe("roast day", () => {
  it("is this Friday for orders placed by Thursday 2pm", () => {
    expect(isoDay(roastDayFor(jan(5, 9)))).toBe("2026-01-09"); // Monday
    expect(isoDay(roastDayFor(jan(8, 13, 59)))).toBe("2026-01-09"); // Thursday 1:59pm
  });

  it("moves to next Friday from Thursday 2pm", () => {
    expect(isoDay(roastDayFor(jan(8, 14)))).toBe("2026-01-16");
    expect(isoDay(roastDayFor(jan(9, 8)))).toBe("2026-01-16"); // Friday morning: today's roast is already full
    expect(isoDay(roastDayFor(jan(10, 12)))).toBe("2026-01-16"); // Saturday
    expect(isoDay(roastDayFor(jan(11, 23)))).toBe("2026-01-16"); // Sunday night
  });

  it("uses London time in summer", () => {
    // Thursday 2 July 2026, 13:30 UTC is 2:30pm in London: too late for that Friday
    expect(isoDay(roastDayFor(new Date(Date.UTC(2026, 6, 2, 13, 30))))).toBe("2026-07-10");
    expect(isoDay(roastDayFor(new Date(Date.UTC(2026, 6, 2, 12, 30))))).toBe("2026-07-03");
  });

  it("works across the clocks changing", () => {
    // British Summer Time starts on Sunday 29 March 2026
    expect(isoDay(roastDayFor(new Date(Date.UTC(2026, 2, 28, 12))))).toBe("2026-04-03");
  });

  it("arrives Monday by standard delivery, Saturday by express", () => {
    const friday = roastDayFor(jan(5, 9));
    expect(formatDay(arrivalFor(friday))).toBe("Monday 12 January");
    expect(formatDay(arrivalFor(friday, "express"))).toBe("Saturday 10 January");
  });
});
