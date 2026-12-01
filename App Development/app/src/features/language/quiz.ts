/**
 * Multiple-choice quiz built from the bundled word lists.
 *
 * The practice loop asks you to recall a meaning and grade yourself, which is
 * easy to game. The quiz generates distractors from the same language so the
 * answers are plausible, scores you, and feeds the result back into the same
 * scheduler the practice loop uses.
 */

import { newSchedule, scheduleAfter, type CardSchedule, type Grade } from "../../shared/srs";
import { wordsFor, type Category, type Progress, type Word } from "./logic";

export interface QuizQuestion {
  wordId: string;
  /** The term shown to the learner. */
  term: string;
  phonetic: string;
  /** The correct translation. */
  answer: string;
  /** Answer plus distractors, already shuffled. */
  options: string[];
}

export interface QuizResult {
  wordId: string;
  correct: boolean;
}

export interface QuizScore {
  correct: number;
  total: number;
  /** 0-100, rounded. Zero questions scores zero rather than NaN. */
  percent: number;
}

/** How many options a question offers, if the language has enough words. */
export const QUIZ_OPTIONS = 4;

/** Default quiz length - short enough to finish in one sitting. */
export const QUIZ_LENGTH = 6;

export interface BuildQuizOptions {
  size?: number;
  category?: Category;
  /** Injectable so tests are deterministic. */
  rng?: () => number;
}

function shuffle<T>(items: readonly T[], rng: () => number): T[] {
  const copy = [...items];
  for (let i = copy.length - 1; i > 0; i -= 1) {
    const j = Math.floor(rng() * (i + 1));
    [copy[i], copy[j]] = [copy[j], copy[i]];
  }
  return copy;
}

function distractors(pool: Word[], answer: Word, rng: () => number): string[] {
  const seen = new Set([answer.translation]);
  const picks: string[] = [];
  for (const candidate of shuffle(pool, rng)) {
    if (seen.has(candidate.translation)) continue;
    seen.add(candidate.translation);
    picks.push(candidate.translation);
    if (picks.length === QUIZ_OPTIONS - 1) break;
  }
  return picks;
}

/**
 * Build a quiz. Returns an empty array when there aren't two words to tell
 * apart - a one-option "quiz" would be nonsense.
 */
export function buildQuiz(code: string, options: BuildQuizOptions = {}): QuizQuestion[] {
  const { size = QUIZ_LENGTH, category, rng = Math.random } = options;
  const pool = wordsFor(code, category);
  if (pool.length < 2) return [];

  const chosen = shuffle(pool, rng).slice(0, Math.max(1, Math.min(size, pool.length)));

  return chosen.map((item) => ({
    wordId: item.id,
    term: item.term,
    phonetic: item.phonetic,
    answer: item.translation,
    options: shuffle([item.translation, ...distractors(pool, item, rng)], rng),
  }));
}

export function scoreQuiz(results: readonly QuizResult[]): QuizScore {
  const total = results.length;
  const correct = results.filter((result) => result.correct).length;
  return { total, correct, percent: total === 0 ? 0 : Math.round((correct / total) * 100) };
}

/** A right answer earns a normal review step; a wrong one comes back soon. */
export function gradeForResult(correct: boolean): Grade {
  return correct ? 1 : 0;
}

/** Fold quiz results into the shared schedule so quizzes count as practice. */
export function applyQuizResults(
  progress: Progress,
  results: readonly QuizResult[],
  now: number = Date.now(),
): Progress {
  const next: Progress = { ...progress };
  for (const result of results) {
    const previous: CardSchedule = next[result.wordId] ?? newSchedule(now);
    next[result.wordId] = scheduleAfter(previous, gradeForResult(result.correct), now);
  }
  return next;
}
