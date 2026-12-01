/**
 * Fitness tracker rules.
 *
 * Entries are immutable records (`{day, type, value}`) rather than running
 * totals, so the week chart, the streak and the history list can all be
 * derived from one source of truth - and deletions never corrupt a counter.
 */

import { addDays, newId, percent, toDayKey } from "../../shared/format";

export type ActivityType = "steps" | "water" | "workout";

export interface Entry {
  id: string;
  day: string; // YYYY-MM-DD
  type: ActivityType;
  value: number;
  at: number;
}

export interface Goals {
  steps: number;
  water: number; // glasses
  workout: number; // minutes
}

export const DEFAULT_GOALS: Goals = { steps: 8000, water: 8, workout: 30 };

export const UNITS: Record<ActivityType, string> = {
  steps: "steps",
  water: "glasses",
  workout: "minutes",
};

export const LABELS: Record<ActivityType, string> = {
  steps: "Steps",
  water: "Water",
  workout: "Workout",
};

export function addEntry(
  entries: Entry[],
  type: ActivityType,
  value: number,
  day: string = toDayKey(),
  now = Date.now(),
): Entry[] {
  if (!Number.isFinite(value) || value <= 0) return entries;
  return [...entries, { id: newId("log"), day, type, value: Math.round(value), at: now }];
}

export function removeEntry(entries: Entry[], id: string): Entry[] {
  return entries.filter((entry) => entry.id !== id);
}

export type DayTotals = Record<ActivityType, number>;

export const EMPTY_TOTALS: DayTotals = { steps: 0, water: 0, workout: 0 };

export function totalsForDay(entries: Entry[], day: string): DayTotals {
  const totals: DayTotals = { ...EMPTY_TOTALS };
  for (const entry of entries) {
    if (entry.day === day) totals[entry.type] += entry.value;
  }
  return totals;
}

export interface DayPoint extends DayTotals {
  day: string;
  label: string;
  isToday: boolean;
}

/** Seven days ending today, oldest first. */
export function weekSeries(
  entries: Entry[],
  today: Date = new Date(),
  days = 7,
): DayPoint[] {
  const points: DayPoint[] = [];
  for (let offset = days - 1; offset >= 0; offset -= 1) {
    const date = addDays(today, -offset);
    const day = toDayKey(date);
    points.push({
      day,
      label: date.toLocaleDateString(undefined, { weekday: "narrow" }),
      isToday: offset === 0,
      ...totalsForDay(entries, day),
    });
  }
  return points;
}

/** Consecutive days with at least one log, ending today (or yesterday). */
export function currentStreak(entries: Entry[], today: Date = new Date()): number {
  const logged = new Set(entries.map((entry) => entry.day));
  let streak = 0;
  let cursor = new Date(today);

  // A day that hasn't been logged *yet* shouldn't break yesterday's streak.
  if (!logged.has(toDayKey(cursor))) {
    cursor = addDays(cursor, -1);
  }

  while (logged.has(toDayKey(cursor))) {
    streak += 1;
    cursor = addDays(cursor, -1);
  }

  return streak;
}

export function goalPercent(value: number, goal: number): number {
  return percent(value, goal);
}

export function allGoalsMet(totals: DayTotals, goals: Goals = DEFAULT_GOALS): boolean {
  return (
    totals.steps >= goals.steps &&
    totals.water >= goals.water &&
    totals.workout >= goals.workout
  );
}

export function entriesForDay(entries: Entry[], day: string): Entry[] {
  return entries
    .filter((entry) => entry.day === day)
    .sort((a, b) => b.at - a.at);
}

export interface WeekSummary {
  steps: number;
  water: number;
  workout: number;
  bestDay: DayPoint | null;
}

export function weekSummary(points: DayPoint[]): WeekSummary {
  const summary = points.reduce<WeekSummary>(
    (accumulator, point) => ({
      steps: accumulator.steps + point.steps,
      water: accumulator.water + point.water,
      workout: accumulator.workout + point.workout,
      bestDay:
        accumulator.bestDay === null || point.steps > accumulator.bestDay.steps
          ? point
          : accumulator.bestDay,
    }),
    { steps: 0, water: 0, workout: 0, bestDay: null },
  );

  return summary;
}
