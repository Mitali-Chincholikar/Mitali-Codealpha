import { describe, expect, it } from "vitest";
import {
  MAX_LENGTH,
  SAMPLE_CARDS,
  addCard,
  createCard,
  deleteCard,
  dueCards,
  gradeCard,
  nextDue,
  seedCards,
  stats,
  updateCard,
  validateCard,
  type Flashcard,
} from "./logic";

const NOW = new Date("2026-04-01T10:00:00Z").getTime();

describe("validateCard", () => {
  it("accepts a normal card", () => {
    expect(validateCard("Capital of France?", "Paris")).toBeNull();
  });

  it("rejects empty sides", () => {
    expect(validateCard("", "")).toMatch(/both sides/i);
    expect(validateCard("Question", "")).toMatch(/answer/i);
    expect(validateCard("   ", "Answer")).toMatch(/question/i);
  });

  it("rejects identical sides", () => {
    expect(validateCard("Paris", "paris")).toMatch(/same/i);
  });

  it("rejects overly long text", () => {
    expect(validateCard("a".repeat(MAX_LENGTH + 1), "b")).toMatch(/under/i);
  });
});

describe("createCard", () => {
  it("trims whitespace and starts due", () => {
    const card = createCard("  Q  ", "  A  ", NOW);
    expect(card.front).toBe("Q");
    expect(card.back).toBe("A");
    expect(card.schedule.due).toBe(NOW);
  });

  it("gives every card a unique id", () => {
    const ids = new Set(Array.from({ length: 50 }, () => createCard("q", "a").id));
    expect(ids.size).toBe(50);
  });
});

describe("addCard / updateCard / deleteCard", () => {
  it("adds without mutating the original array", () => {
    const original: Flashcard[] = [];
    const next = addCard(original, "Q", "A", NOW);
    expect(next).toHaveLength(1);
    expect(original).toHaveLength(0);
  });

  it("updates the matching card only", () => {
    const cards = [createCard("one", "1", NOW), createCard("two", "2", NOW)];
    const next = updateCard(cards, cards[1].id, { front: "TWO" });
    expect(next[0].front).toBe("one");
    expect(next[1].front).toBe("TWO");
  });

  it("deletes by id", () => {
    const cards = [createCard("one", "1", NOW), createCard("two", "2", NOW)];
    expect(deleteCard(cards, cards[0].id).map((card) => card.front)).toEqual(["two"]);
  });

  it("ignores unknown ids", () => {
    const cards = [createCard("one", "1", NOW)];
    expect(deleteCard(cards, "nope")).toHaveLength(1);
    expect(updateCard(cards, "nope", { front: "x" })).toEqual(cards);
  });
});

describe("scheduling", () => {
  it("pushes a graded card into the future", () => {
    const cards = [createCard("Q", "A", NOW)];
    const graded = gradeCard(cards, cards[0].id, 1, NOW);
    expect(graded[0].schedule.due).toBeGreaterThan(NOW);
  });

  it("keeps an 'again' card due within the hour", () => {
    const cards = [createCard("Q", "A", NOW)];
    const graded = gradeCard(cards, cards[0].id, 0, NOW);
    expect(graded[0].schedule.due - NOW).toBeLessThan(60 * 60 * 1000);
  });

  it("leaves other cards untouched", () => {
    const cards = [createCard("one", "1", NOW), createCard("two", "2", NOW)];
    const graded = gradeCard(cards, cards[0].id, 1, NOW);
    expect(graded[1]).toEqual(cards[1]);
  });
});

describe("dueCards and nextDue", () => {
  it("returns due cards soonest first", () => {
    const early = { ...createCard("early", "1", NOW), schedule: { ...createCard("x", "y", NOW).schedule, due: NOW - 5000 } };
    const late = { ...createCard("late", "2", NOW), schedule: { ...createCard("x", "y", NOW).schedule, due: NOW - 1000 } };
    const future = { ...createCard("future", "3", NOW), schedule: { ...createCard("x", "y", NOW).schedule, due: NOW + 999999 } };

    expect(dueCards([future, late, early], NOW).map((card) => card.front)).toEqual([
      "early",
      "late",
    ]);
  });

  it("returns null when nothing is due", () => {
    const card = { ...createCard("later", "x", NOW), schedule: { ...createCard("x", "y", NOW).schedule, due: NOW + 10000 } };
    expect(nextDue([card], NOW)).toBeNull();
  });

  it("handles an empty deck", () => {
    expect(dueCards([], NOW)).toEqual([]);
    expect(nextDue([], NOW)).toBeNull();
  });
});

describe("stats", () => {
  it("counts totals, learning and known cards", () => {
    const base = createCard("q", "a", NOW);
    const cards = [
      { ...base, id: "new" },
      { ...base, id: "learning", schedule: { ...base.schedule, reps: 1 } },
      { ...base, id: "known", schedule: { ...base.schedule, reps: 5 } },
    ];
    const result = stats(cards, NOW);
    expect(result.total).toBe(3);
    expect(result.learning).toBe(1);
    expect(result.known).toBe(1);
    expect(result.due).toBe(3);
  });
});

describe("seedCards", () => {
  it("ships with the sample deck", () => {
    const cards = seedCards(NOW);
    expect(cards).toHaveLength(SAMPLE_CARDS.length);
    expect(new Set(cards.map((card) => card.id)).size).toBe(cards.length);
  });

  it("is all due immediately", () => {
    expect(seedCards(NOW).every((card) => card.schedule.due <= NOW)).toBe(true);
  });
});
