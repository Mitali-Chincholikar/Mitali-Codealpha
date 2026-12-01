/**
 * Flashcard app rules.
 *
 * Pure functions over a plain array of cards, so every operation can be
 * tested without a component, a browser or a clock.
 */

import { newId } from "../../shared/format";
import { isDue, newSchedule, scheduleAfter, type CardSchedule, type Grade } from "../../shared/srs";

export interface Flashcard {
  id: string;
  front: string;
  back: string;
  created: number;
  schedule: CardSchedule;
}

export const MAX_LENGTH = 300;

export function validateCard(front: string, back: string): string | null {
  const f = front.trim();
  const b = back.trim();

  if (!f && !b) return "Fill in both sides of the card.";
  if (!f) return "The question side is empty.";
  if (!b) return "The answer side is empty.";
  if (f.length > MAX_LENGTH) return `Keep the question under ${MAX_LENGTH} characters.`;
  if (b.length > MAX_LENGTH) return `Keep the answer under ${MAX_LENGTH} characters.`;
  if (f.toLowerCase() === b.toLowerCase()) return "The two sides are the same.";
  return null;
}

export function createCard(front: string, back: string, now = Date.now()): Flashcard {
  return {
    id: newId("card"),
    front: front.trim(),
    back: back.trim(),
    created: now,
    schedule: newSchedule(now),
  };
}

export function addCard(cards: Flashcard[], front: string, back: string, now = Date.now()): Flashcard[] {
  return [...cards, createCard(front, back, now)];
}

export function updateCard(
  cards: Flashcard[],
  id: string,
  patch: Partial<Pick<Flashcard, "front" | "back">>,
): Flashcard[] {
  return cards.map((card) =>
    card.id === id
      ? {
          ...card,
          front: patch.front !== undefined ? patch.front.trim() : card.front,
          back: patch.back !== undefined ? patch.back.trim() : card.back,
        }
      : card,
  );
}

export function deleteCard(cards: Flashcard[], id: string): Flashcard[] {
  return cards.filter((card) => card.id !== id);
}

export function gradeCard(
  cards: Flashcard[],
  id: string,
  grade: Grade,
  now = Date.now(),
): Flashcard[] {
  return cards.map((card) =>
    card.id === id ? { ...card, schedule: scheduleAfter(card.schedule, grade, now) } : card,
  );
}

/** Cards that are due, soonest first. */
export function dueCards(cards: Flashcard[], now = Date.now()): Flashcard[] {
  return cards
    .filter((card) => isDue(card.schedule, now))
    .sort((a, b) => a.schedule.due - b.schedule.due);
}

export function nextDue(cards: Flashcard[], now = Date.now()): Flashcard | null {
  return dueCards(cards, now)[0] ?? null;
}

export interface CardStats {
  total: number;
  due: number;
  learning: number;
  known: number;
}

export function stats(cards: Flashcard[], now = Date.now()): CardStats {
  return {
    total: cards.length,
    due: cards.filter((card) => isDue(card.schedule, now)).length,
    learning: cards.filter((card) => card.schedule.reps > 0 && card.schedule.reps < 3).length,
    known: cards.filter((card) => card.schedule.reps >= 3).length,
  };
}

export const SAMPLE_CARDS: ReadonlyArray<[string, string]> = [
  ["What does HTTP stand for?", "HyperText Transfer Protocol"],
  ["Which data structure is FIFO?", "A queue (first in, first out)"],
  ["What is Big-O of binary search?", "O(log n)"],
  ["In Python, what does `len()` return for a dict?", "The number of key-value pairs"],
  ["What is a pure function?", "Same input always gives same output, no side effects"],
  ["What does CSS `flex: 1` do?", "Grows to fill the available space"],
];

export function seedCards(now = Date.now()): Flashcard[] {
  return SAMPLE_CARDS.map(([front, back], index) => ({
    id: newId("card"),
    front,
    back,
    created: now - index,
    schedule: newSchedule(now),
  }));
}
