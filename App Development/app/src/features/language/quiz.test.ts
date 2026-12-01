import { describe, expect, it } from "vitest";
import {
  QUIZ_OPTIONS,
  applyQuizResults,
  buildQuiz,
  gradeForResult,
  scoreQuiz,
} from "./quiz";
import { wordsFor, type Progress } from "./logic";

/** Deterministic RNG so a failure is reproducible. */
function seeded(seed: number): () => number {
  let state = seed;
  return () => {
    state = (state * 1664525 + 1013904223) % 4294967296;
    return state / 4294967296;
  };
}

describe("buildQuiz", () => {
  it("builds the requested number of questions", () => {
    const quiz = buildQuiz("es", { size: 5, rng: seeded(1) });
    expect(quiz).toHaveLength(5);
  });

  it("never asks more questions than the language has words", () => {
    const quiz = buildQuiz("fr", { size: 999, rng: seeded(2) });
    expect(quiz).toHaveLength(wordsFor("fr").length);
  });

  it("does not repeat a word within one quiz", () => {
    const quiz = buildQuiz("hi", { size: 6, rng: seeded(3) });
    const ids = new Set(quiz.map((question) => question.wordId));
    expect(ids.size).toBe(quiz.length);
  });

  it("offers four distinct options including the answer", () => {
    for (const question of buildQuiz("es", { rng: seeded(4) })) {
      expect(question.options).toHaveLength(QUIZ_OPTIONS);
      expect(new Set(question.options).size).toBe(QUIZ_OPTIONS);
      expect(question.options).toContain(question.answer);
    }
  });

  it("draws the answer from the word's real translation", () => {
    const words = wordsFor("fr");
    for (const question of buildQuiz("fr", { rng: seeded(5) })) {
      const word = words.find((item) => item.id === question.wordId);
      expect(question.answer).toBe(word?.translation);
      expect(question.term).toBe(word?.term);
    }
  });

  it("filters by category", () => {
    const quiz = buildQuiz("es", { size: 4, category: "phrases", rng: seeded(6) });
    expect(quiz).toHaveLength(4);
    const phraseIds = new Set(wordsFor("es", "phrases").map((item) => item.id));
    for (const question of quiz) expect(phraseIds.has(question.wordId)).toBe(true);
  });

  it("returns nothing when a language can't supply two choices", () => {
    expect(buildQuiz("xx")).toEqual([]);
  });

  it("is deterministic for a fixed seed", () => {
    const first = buildQuiz("es", { rng: seeded(7) });
    const second = buildQuiz("es", { rng: seeded(7) });
    expect(first).toEqual(second);
  });
});

describe("scoreQuiz", () => {
  it("counts correct answers and rounds the percentage", () => {
    const score = scoreQuiz([
      { wordId: "a", correct: true },
      { wordId: "b", correct: true },
      { wordId: "c", correct: false },
    ]);
    expect(score).toEqual({ correct: 2, total: 3, percent: 67 });
  });

  it("scores an empty quiz as zero rather than NaN", () => {
    expect(scoreQuiz([])).toEqual({ correct: 0, total: 0, percent: 0 });
  });

  it("scores a perfect run as 100", () => {
    const score = scoreQuiz([
      { wordId: "a", correct: true },
      { wordId: "b", correct: true },
    ]);
    expect(score.percent).toBe(100);
  });
});

describe("applyQuizResults", () => {
  const now = Date.UTC(2026, 0, 5);

  it("turns a correct answer into a normal review step", () => {
    expect(gradeForResult(true)).toBe(1);
    expect(gradeForResult(false)).toBe(0);
  });

  it("schedules correct and missed words differently", () => {
    const progress: Progress = {};
    const next = applyQuizResults(
      progress,
      [
        { wordId: "es:hola", correct: true },
        { wordId: "es:agua", correct: false },
      ],
      now,
    );

    expect(next["es:hola"]).toBeDefined();
    expect(next["es:agua"]).toBeDefined();
    // A miss comes back almost immediately; a hit waits at least a day.
    expect(next["es:agua"].due - now).toBeLessThan(60 * 60 * 1000);
    expect(next["es:hola"].due - now).toBeGreaterThanOrEqual(24 * 60 * 60 * 1000);
  });

  it("keeps existing progress for untouched words", () => {
    const progress: Progress = {
      "es:trabajo": { ease: 2.2, intervalDays: 12, due: now + 5_000, reps: 4, lapses: 1 },
    };
    const next = applyQuizResults(progress, [{ wordId: "es:hola", correct: true }], now);

    expect(next["es:trabajo"]).toEqual(progress["es:trabajo"]);
    expect(progress["es:hola"]).toBeUndefined();
  });
});
