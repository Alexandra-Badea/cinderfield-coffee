/**
 * The roastery's week, in one place: when orders close, when we roast and post, when the coffee arrives.
 * Every page, email and the subscription dates read from here, so moving roast day is one edit.
 *
 * Times are the shop's (Europe/London). Standard delivery is a 48-hour tracked service posted on roast day,
 * so a Friday roast lands on Monday; express is 24-hour tracked, so it lands on Saturday.
 */
export const roastWeek = {
  cutoffDay: "Thursday",
  cutoffTime: "2pm",
  roastDay: "Friday",
  postDay: "Friday",
  arrivesDay: "Monday",
  expressDay: "Saturday",
} as const;

/** The promise, in the words used across the site */
export const deliveryLine = "Order by Thursday 2pm, roasted Friday, with you Monday.";
export const lateLine = "Missed Thursday 2pm? We roast every Friday, so your order goes in next week's roast.";
export const bankHolidayLine = "Bank holiday weeks may arrive a day later. We'll email you if so.";

const ZONE = "Europe/London";
const CUTOFF_WEEKDAY = 4; // Thursday
const CUTOFF_HOUR = 14;
const ROAST_WEEKDAY = 5; // Friday
const DAY = 86_400_000;
const weekdays = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

/** The calendar date and time in London for a moment */
function london(at: Date) {
  const parts = new Intl.DateTimeFormat("en-GB", {
    timeZone: ZONE,
    weekday: "short",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    hourCycle: "h23",
  }).formatToParts(at);
  const get = (type: string) => parts.find((p) => p.type === type)?.value ?? "";
  return { weekday: weekdays.indexOf(get("weekday")), year: Number(get("year")), month: Number(get("month")), day: Number(get("day")), hour: Number(get("hour")) };
}

/** A London calendar day as a Date at noon UTC, so adding days never trips over the clocks changing */
function calendarDay(year: number, month: number, day: number) {
  return new Date(Date.UTC(year, month - 1, day, 12));
}

export function addDays(day: Date, n: number) {
  return new Date(day.getTime() + n * DAY);
}

/**
 * The Friday an order placed at `at` is roasted: this week's until Thursday 2pm, next week's after that.
 * Returned as a calendar day (noon UTC); format it with timeZone "UTC".
 */
export function roastDayFor(at: Date): Date {
  const t = london(at);
  let ahead = (ROAST_WEEKDAY - t.weekday + 7) % 7;
  const missed = t.weekday === ROAST_WEEKDAY || (t.weekday === CUTOFF_WEEKDAY && t.hour >= CUTOFF_HOUR);
  if (missed) ahead += 7;
  return addDays(calendarDay(t.year, t.month, t.day), ahead);
}

/** When a bag roasted on `roastDay` reaches a UK address */
export function arrivalFor(roastDay: Date, method: "standard" | "express" = "standard"): Date {
  return addDays(roastDay, method === "express" ? 1 : 3);
}

/** "Friday 9 January" */
export function formatDay(day: Date, withWeekday = true) {
  return day.toLocaleDateString("en-GB", { timeZone: "UTC", day: "numeric", month: "long", ...(withWeekday ? { weekday: "long" } : {}) });
}

/** The day as YYYY-MM-DD, for storing */
export function isoDay(day: Date) {
  return day.toISOString().slice(0, 10);
}

/** Back from YYYY-MM-DD to a calendar day */
export function fromIsoDay(s: string) {
  const [y, m, d] = s.split("-").map(Number);
  return calendarDay(y, m, d);
}
