import { describe, expect, it } from "vitest";
import {
  MAX_EASE,
  MAX_INTERVAL_DAYS,
  MIN_EASE,
  RELEARN_MINUTES,
  humaniseInterval,
  isDue,
  newSchedule,
  scheduleAfter,
} from "./srs";

const NOW = new Date("2026-03-01T09:00:00Z").getTime();
const DAY = 24 * 60 * 60 * 1000;

describe("newSchedule", () => {
  it("starts due immediately with a neutral ease", () => {
    const schedule = newSchedule(NOW);
    expect(schedule).toMatchObject({ ease: 2.5, intervalDays: 0, reps: 0, lapses: 0 });
    expect(isDue(schedule, NOW)).toBe(true);
  });
});

describe("grade 'again'", () => {
  it("brings the card back in ten minutes and counts a lapse", () => {
    const next = scheduleAfter(newSchedule(NOW), 0, NOW);
    expect(next.intervalDays).toBe(0);
    expect(next.due).toBe(NOW + RELEARN_MINUTES * 60 * 1000);
    expect(next.reps).toBe(0);
    expect(next.lapses).toBe(1);
  });

  it("lowers ease but never below the floor", () => {
    let schedule = newSchedule(NOW);
    for (let i = 0; i < 20; i += 1) schedule = scheduleAfter(schedule, 0, NOW);
    expect(schedule.ease).toBe(MIN_EASE);
  });

  it("is not due straight away", () => {
    const next = scheduleAfter(newSchedule(NOW), 0, NOW);
    expect(isDue(next, NOW)).toBe(false);
  });
});

describe("grade 'good'", () => {
  it("walks 1 day, then 3 days, then multiplies by ease", () => {
    const first = scheduleAfter(newSchedule(NOW), 1, NOW);
    expect(first.intervalDays).toBe(1);

    const second = scheduleAfter(first, 1, NOW);
    expect(second.intervalDays).toBe(3);

    const third = scheduleAfter(second, 1, NOW);
    expect(third.intervalDays).toBe(Math.round(3 * 2.5));
  });

  it("keeps ease unchanged", () => {
    const next = scheduleAfter(newSchedule(NOW), 1, NOW);
    expect(next.ease).toBe(2.5);
  });

  it("schedules into the future", () => {
    const next = scheduleAfter(newSchedule(NOW), 1, NOW);
    expect(next.due).toBe(NOW + DAY);
  });
});

describe("grade 'easy'", () => {
  it("gives longer intervals than 'good' on the same card", () => {
    const base = newSchedule(NOW);
    expect(scheduleAfter(base, 2, NOW).intervalDays).toBeGreaterThan(
      scheduleAfter(base, 1, NOW).intervalDays,
    );
  });

  it("raises ease, capped", () => {
    let schedule = newSchedule(NOW);
    for (let i = 0; i < 20; i += 1) schedule = scheduleAfter(schedule, 2, NOW);
    expect(schedule.ease).toBeLessThanOrEqual(MAX_EASE);
  });
});

describe("interval limits", () => {
  it("never exceeds the maximum interval", () => {
    let schedule = newSchedule(NOW);
    for (let i = 0; i < 40; i += 1) schedule = scheduleAfter(schedule, 2, NOW);
    expect(schedule.intervalDays).toBeLessThanOrEqual(MAX_INTERVAL_DAYS);
  });

  it("never drops below one day on a successful review", () => {
    const schedule = { ...newSchedule(NOW), intervalDays: 1 };
    expect(scheduleAfter(schedule, 1, NOW).intervalDays).toBeGreaterThanOrEqual(1);
  });
});

describe("isDue", () => {
  it("is true at the due moment", () => {
    expect(isDue({ ...newSchedule(NOW), due: NOW }, NOW)).toBe(true);
  });

  it("is false one millisecond early", () => {
    expect(isDue({ ...newSchedule(NOW), due: NOW + 1 }, NOW)).toBe(false);
  });
});

describe("humaniseInterval", () => {
  it("describes each range in words", () => {
    expect(humaniseInterval({ ...newSchedule(NOW), intervalDays: 0 })).toContain("minutes");
    expect(humaniseInterval({ ...newSchedule(NOW), intervalDays: 1 })).toBe("tomorrow");
    expect(humaniseInterval({ ...newSchedule(NOW), intervalDays: 5 })).toBe("in 5 days");
    expect(humaniseInterval({ ...newSchedule(NOW), intervalDays: 30 })).toContain("month");
  });
});
