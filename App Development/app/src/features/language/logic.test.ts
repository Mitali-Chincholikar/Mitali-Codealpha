import { describe, expect, it } from "vitest";
import { newSchedule, scheduleAfter } from "../../shared/srs";
import {
  LANGUAGES,
  languageCodes,
  nextWord,
  parseTranslation,
  resetLanguage,
  statsFor,
  translateUrl,
  wordById,
  categoriesFor,
  wordsFor,
  type Progress,
} from "./logic";

const NOW = new Date("2026-06-01T08:00:00Z").getTime();

describe("bundled languages", () => {
  it("ships Spanish, Hindi and French", () => {
    expect(languageCodes().sort()).toEqual(["es", "fr", "hi"]);
  });

  it("gives every language a full word list in both categories", () => {
    for (const code of languageCodes()) {
      expect(wordsFor(code, "vocabulary")).toHaveLength(8);
      expect(wordsFor(code, "phrases")).toHaveLength(4);
      expect(wordsFor(code)).toHaveLength(12);
    }
  });

  it("lists only categories that have content", () => {
    for (const code of languageCodes()) {
      expect(categoriesFor(code)).toEqual(["vocabulary", "phrases"]);
    }
    expect(categoriesFor("xx")).toEqual([]);
  });

  it("has complete, unique words", () => {
    for (const code of languageCodes()) {
      const ids = new Set<string>();
      for (const item of wordsFor(code)) {
        expect(item.term).toBeTruthy();
        expect(item.translation).toBeTruthy();
        expect(item.phonetic).toBeTruthy();
        expect(item.example).toBeTruthy();
        ids.add(item.id);
      }
      expect(ids.size).toBe(12);
    }
  });

  it("uses the right speech locale per language", () => {
    expect(wordsFor("es")[0].speechLang).toBe("es-ES");
    expect(wordsFor("hi")[0].speechLang).toBe("hi-IN");
    expect(wordsFor("fr")[0].speechLang).toBe("fr-FR");
  });

  it("returns an empty list for an unknown language", () => {
    expect(wordsFor("xx")).toEqual([]);
    expect(LANGUAGES.xx).toBeUndefined();
  });
});

describe("wordById", () => {
  it("finds a word by id", () => {
    expect(wordById("es", "es:hola")?.translation).toBe("hello");
  });

  it("returns undefined for an unknown id", () => {
    expect(wordById("es", "nope")).toBeUndefined();
  });
});

describe("nextWord", () => {
  it("starts with the first unseen word", () => {
    expect(nextWord("es", {}, NOW)?.term).toBe("hola");
  });

  it("prefers a due word over an unseen one", () => {
    const progress: Progress = {
      "es:gracias": { ...newSchedule(NOW), due: NOW - 1000 },
    };
    expect(nextWord("es", progress, NOW)?.term).toBe("gracias");
  });

  it("falls back to the next unseen word", () => {
    const progress: Progress = {
      "es:hola": scheduleAfter(newSchedule(NOW), 1, NOW),
    };
    expect(nextWord("es", progress, NOW)?.term).toBe("gracias");
  });

  it("returns null once everything is scheduled", () => {
    const progress: Progress = {};
    for (const item of wordsFor("es")) {
      progress[item.id] = scheduleAfter(newSchedule(NOW), 1, NOW);
    }
    expect(nextWord("es", progress, NOW)).toBeNull();
  });
});

describe("statsFor", () => {
  it("counts seen, due and learned words", () => {
    const progress: Progress = {
      "es:hola": { ...newSchedule(NOW), reps: 4, due: NOW + 86400000 },
      "es:gracias": { ...newSchedule(NOW), reps: 1, due: NOW - 5000 },
    };
    const result = statsFor("es", progress, NOW);
    expect(result.total).toBe(12);
    expect(result.seen).toBe(2);
    expect(result.due).toBe(1);
    expect(result.learned).toBe(1);
  });

  it("is all zeroes for a fresh language", () => {
    expect(statsFor("fr", {}, NOW)).toEqual({ total: 12, seen: 0, due: 0, learned: 0 });
  });
});

describe("resetLanguage", () => {
  it("clears only the requested language", () => {
    const progress: Progress = {
      "es:hola": newSchedule(NOW),
      "fr:bonjour": newSchedule(NOW),
    };
    const reset = resetLanguage("es", progress);
    expect(Object.keys(reset)).toEqual(["fr:bonjour"]);
  });
});

describe("translation helpers", () => {
  it("builds an encoded MyMemory URL", () => {
    const url = translateUrl("ice cream", "es");
    expect(url).toContain("q=ice%20cream");
    expect(url).toContain("langpair=en%7Ces");
  });

  it("reads a successful response", () => {
    const payload = { responseData: { translatedText: "hola" }, responseStatus: 200 };
    expect(parseTranslation(payload)).toBe("hola");
  });

  it("rejects the API's warning strings", () => {
    const payload = { responseData: { translatedText: "MYMEMORY WARNING: quota exceeded" } };
    expect(parseTranslation(payload)).toBeNull();
  });

  it("rejects malformed payloads", () => {
    expect(parseTranslation(null)).toBeNull();
    expect(parseTranslation({})).toBeNull();
    expect(parseTranslation({ responseData: {} })).toBeNull();
    expect(parseTranslation({ responseData: { translatedText: 42 } })).toBeNull();
    expect(parseTranslation({ responseData: { translatedText: "   " } })).toBeNull();
  });
});
