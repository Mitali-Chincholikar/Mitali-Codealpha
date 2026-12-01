/**
 * Spaced repetition, SM-2 flavoured.
 *
 * Shared by the flashcard app and the language app: both show a prompt, you
 * grade how it went, and when the card comes back depends on that grade.
 * Kept pure (dates in, dates out) so the scheduling maths can be tested
 * without a clock or a browser.
 */

export type Grade = 0 | 1 | 2; // again | good | easy

export interface CardSchedule {
  /** Multiplier for how fast intervals grow. */
  ease: number;
  /** Days until the next review (0 means "later today"). */
  intervalDays: number;
  /** Epoch ms when this card is due again. */
  due: number;
  /** Consecutive successful reviews. */
  reps: number;
  /** Times the learner forgot it. */
  lapses: number;
}

export const MIN_EASE = 1.3;
export const MAX_EASE = 2.8;
export const MAX_INTERVAL_DAYS = 180;
export const RELEARN_MINUTES = 10;
const DAY_MS = 24 * 60 * 60 * 1000;

export function newSchedule(now: number = Date.now()): CardSchedule {
  return { ease: 2.5, intervalDays: 0, due: now, reps: 0, lapses: 0 };
}

export function isDue(schedule: CardSchedule, now: number = Date.now()): boolean {
  return schedule.due <= now;
}

export function scheduleAfter(
  schedule: CardSchedule,
  grade: Grade,
  now: number = Date.now(),
): CardSchedule {
  const ease = schedule.ease;

  if (grade === 0) {
    return {
      ease: Math.max(MIN_EASE, round2(ease - 0.2)),
      intervalDays: 0,
      due: now + RELEARN_MINUTES * 60 * 1000,
      reps: 0,
      lapses: schedule.lapses + 1,
    };
  }

  const reps = schedule.reps + 1;
  const multiplier = grade === 2 ? ease * 1.3 : ease;

  let intervalDays: number;
  if (reps === 1) {
    intervalDays = grade === 2 ? 2 : 1;
  } else if (reps === 2) {
    intervalDays = grade === 2 ? 5 : 3;
  } else {
    intervalDays = Math.round(Math.max(schedule.intervalDays, 1) * multiplier);
  }

    intervalDays = clamp(intervalDays, 1, MAX_INTERVAL_DAYS);

  return {
    ease:
      grade === 2
        ? Math.min(MAX_EASE, round2(ease + 0.15))
        : ease,
    intervalDays,
    due: now + intervalDays * DAY_MS,
    reps,
    lapses: schedule.lapses,
  };
}

export function humaniseInterval(schedule: CardSchedule): string {
  if (schedule.intervalDays <= 0) return `in ${RELEARN_MINUTES} minutes`;
  if (schedule.intervalDays === 1) return "tomorrow";
  if (schedule.intervalDays < 30) return `in ${schedule.intervalDays} days`;
  const months = Math.round(schedule.intervalDays / 30);
  return months === 1 ? "in about a month" : `in about ${months} months`;
}

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

function round2(value: number): number {
  return Math.round(value * 100) / 100;
}
