import { describe, expect, it } from "vitest";
import { toDayKey } from "../../shared/format";
import {
  DEFAULT_GOALS,
  addEntry,
  allGoalsMet,
  currentStreak,
  entriesForDay,
  goalPercent,
  removeEntry,
  totalsForDay,
  weekSeries,
  weekSummary,
  type Entry,
} from "./logic";

const TODAY = new Date("2026-05-10T12:00:00Z");
const dayKey = (offset: number) => {
  const date = new Date(TODAY);
  date.setDate(date.getDate() + offset);
  return toDayKey(date);
};

describe("addEntry", () => {
  it("adds a rounded entry for today by default", () => {
    const entries = addEntry([], "steps", 1200.7, undefined, 1000);
    expect(entries).toHaveLength(1);
    expect(entries[0]).toMatchObject({
      type: "steps",
      value: 1201,
      day: toDayKey(),
      at: 1000,
    });
  });

  it("ignores zero, negative and non-finite values", () => {
    expect(addEntry([], "steps", 0)).toHaveLength(0);
    expect(addEntry([], "steps", -5)).toHaveLength(0);
    expect(addEntry([], "steps", Number.NaN)).toHaveLength(0);
  });

  it("does not mutate the existing list", () => {
    const original: Entry[] = [];
    addEntry(original, "water", 1);
    expect(original).toHaveLength(0);
  });

  it("gives each entry a unique id", () => {
    const entries = addEntry(addEntry([], "water", 1), "water", 2);
    expect(new Set(entries.map((entry) => entry.id)).size).toBe(2);
  });
});

describe("removeEntry", () => {
  it("removes only the requested entry", () => {
    const entries = addEntry(addEntry([], "water", 1), "water", 2);
    expect(removeEntry(entries, entries[0].id)).toHaveLength(1);
  });

  it("is safe for unknown ids", () => {
    const entries = addEntry([], "water", 1);
    expect(removeEntry(entries, "missing")).toHaveLength(1);
  });
});

describe("totalsForDay", () => {
  it("sums each activity type separately", () => {
    let entries = addEntry([], "steps", 3000, "2026-05-10");
    entries = addEntry(entries, "steps", 2000, "2026-05-10");
    entries = addEntry(entries, "water", 3, "2026-05-10");
    entries = addEntry(entries, "steps", 9999, "2026-05-09");

    expect(totalsForDay(entries, "2026-05-10")).toEqual({
      steps: 5000,
      water: 3,
      workout: 0,
    });
  });

  it("returns zeroes for a day with nothing logged", () => {
    expect(totalsForDay([], "2026-05-10")).toEqual({ steps: 0, water: 0, workout: 0 });
  });
});

describe("weekSeries", () => {
  it("returns seven days ending today", () => {
    const points = weekSeries([], TODAY);
    expect(points).toHaveLength(7);
    expect(points[6].day).toBe(dayKey(0));
    expect(points[6].isToday).toBe(true);
    expect(points[0].day).toBe(dayKey(-6));
  });

  it("fills in each day's totals", () => {
    const entries = addEntry([], "steps", 4000, dayKey(-2));
    const points = weekSeries(entries, TODAY);
    expect(points[4].steps).toBe(4000);
    expect(points[6].steps).toBe(0);
  });

  it("supports a different window length", () => {
    expect(weekSeries([], TODAY, 30)).toHaveLength(30);
  });
});

describe("currentStreak", () => {
  it("counts consecutive logged days", () => {
    let entries = addEntry([], "water", 1, dayKey(0));
    entries = addEntry(entries, "water", 1, dayKey(-1));
    entries = addEntry(entries, "water", 1, dayKey(-2));
    expect(currentStreak(entries, TODAY)).toBe(3);
  });

  it("keeps yesterday's streak alive if today is not logged yet", () => {
    let entries = addEntry([], "water", 1, dayKey(-1));
    entries = addEntry(entries, "water", 1, dayKey(-2));
    expect(currentStreak(entries, TODAY)).toBe(2);
  });

  it("stops at a gap", () => {
    const entries = addEntry([], "water", 1, dayKey(-3));
    expect(currentStreak(entries, TODAY)).toBe(0);
  });

  it("is zero with no entries", () => {
    expect(currentStreak([], TODAY)).toBe(0);
  });

  it("ignores multiple entries on the same day", () => {
    let entries = addEntry([], "water", 1, dayKey(0));
    entries = addEntry(entries, "water", 2, dayKey(0));
    expect(currentStreak(entries, TODAY)).toBe(1);
  });
});

describe("goals", () => {
  it("computes a capped percentage", () => {
    expect(goalPercent(4000, 8000)).toBe(50);
    expect(goalPercent(20000, 8000)).toBe(100);
    expect(goalPercent(0, 8000)).toBe(0);
    expect(goalPercent(5, 0)).toBe(0);
  });

  it("knows when everything is done", () => {
    expect(allGoalsMet({ steps: 8000, water: 8, workout: 30 })).toBe(true);
    expect(allGoalsMet({ steps: 7999, water: 8, workout: 30 })).toBe(false);
    expect(allGoalsMet({ steps: 9000, water: 9, workout: 45 }, DEFAULT_GOALS)).toBe(true);
  });
});

describe("entriesForDay", () => {
  it("returns only that day, newest first", () => {
    const entries = [
      { id: "a", day: "2026-05-10", type: "steps" as const, value: 1, at: 100 },
      { id: "b", day: "2026-05-10", type: "steps" as const, value: 2, at: 300 },
      { id: "c", day: "2026-05-09", type: "steps" as const, value: 3, at: 200 },
    ];
    expect(entriesForDay(entries, "2026-05-10").map((entry) => entry.id)).toEqual(["b", "a"]);
  });
});

describe("weekSummary", () => {
  it("totals the week and finds the best day", () => {
    const entries = [
      { id: "a", day: dayKey(-1), type: "steps" as const, value: 5000, at: 1 },
      { id: "b", day: dayKey(-2), type: "steps" as const, value: 9000, at: 2 },
      { id: "c", day: dayKey(-2), type: "water" as const, value: 4, at: 3 },
    ];
    const summary = weekSummary(weekSeries(entries, TODAY));
    expect(summary.steps).toBe(14000);
    expect(summary.water).toBe(4);
    expect(summary.bestDay?.steps).toBe(9000);
  });

  it("has no best day when nothing is logged", () => {
    const summary = weekSummary(weekSeries([], TODAY));
    expect(summary.bestDay?.steps ?? 0).toBe(0);
  });
});
