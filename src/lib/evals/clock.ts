import { afterEach, beforeEach, vi } from "vitest";

/**
 * The date the golden cases were written for. Rules with a later effectiveDate (WARN "not yet in force") or
 * supersededOn date switch on their own day, so a case that says "WARN until 2027-01-01" is only true before
 * then. Tests pin the clock to this date so they don't flip when the real date passes a switch.
 */
export const CASES_AS_OF = "2026-12-18";

/** Set the clock (Date only) to noon UTC on the given day. Undo with vi.useRealTimers(). */
export function setDay(day: string): void {
  vi.useFakeTimers({ toFake: ["Date"] });
  vi.setSystemTime(new Date(`${day}T12:00:00Z`));
}

/** Pin every test in the enclosing describe block to `day` (default: CASES_AS_OF). */
export function pinDate(day: string = CASES_AS_OF): void {
  beforeEach(() => setDay(day));
  afterEach(() => vi.useRealTimers());
}
