import { describe, expect, it } from "vitest";
import {
  OFFLINE_QUOTES,
  formatForSharing,
  isFavourite,
  offlineQuote,
  parseApiResponse,
  sameQuote,
  toggleFavourite,
  type Quote,
} from "./logic";

const quote = (text: string, author = "Someone"): Quote => ({ text, author, source: "offline" });

describe("parseApiResponse", () => {
  it("reads the zenquotes shape", () => {
    expect(parseApiResponse([{ q: "Stay hungry.", a: "Steve Jobs" }])).toEqual({
      text: "Stay hungry.",
      author: "Steve Jobs",
      source: "api",
    });
  });

  it("trims whitespace", () => {
    const parsed = parseApiResponse([{ q: "  spaced  ", a: "  Name  " }]);
    expect(parsed?.text).toBe("spaced");
    expect(parsed?.author).toBe("Name");
  });

  it("falls back to 'Unknown' for a missing author", () => {
    expect(parseApiResponse([{ q: "No author" }])?.author).toBe("Unknown");
  });

  it("rejects anything unusable", () => {
    expect(parseApiResponse(null)).toBeNull();
    expect(parseApiResponse([])).toBeNull();
    expect(parseApiResponse([{}])).toBeNull();
    expect(parseApiResponse([{ q: "" }])).toBeNull();
    expect(parseApiResponse([{ a: "author only" }])).toBeNull();
    expect(parseApiResponse({ q: "not an array" })).toBeNull();
    expect(parseApiResponse([{ q: 42 }])).toBeNull();
  });
});

describe("offlineQuote", () => {
  it("picks from the bundled list", () => {
    expect(OFFLINE_QUOTES).toContainEqual(offlineQuote(0));
  });

  it("never repeats the quote currently on screen", () => {
    const current = OFFLINE_QUOTES[0];
    for (const random of [0, 0.2, 0.5, 0.99]) {
      expect(offlineQuote(random, current).text).not.toBe(current.text);
    }
  });

  it("stays inside the list for edge values", () => {
    expect(offlineQuote(0.999999)).toBeTruthy();
    expect(offlineQuote(0)).toBeTruthy();
  });
});

describe("favourites", () => {
  it("adds a quote", () => {
    expect(toggleFavourite([], quote("a"))).toHaveLength(1);
  });

  it("removes it again", () => {
    const list = [quote("a")];
    expect(toggleFavourite(list, quote("a"))).toHaveLength(0);
  });

  it("compares case-insensitively and trimmed", () => {
    expect(sameQuote(quote("Stay Hungry"), quote("  stay hungry  "))).toBe(true);
  });

  it("does not store duplicates", () => {
    const list = toggleFavourite([], quote("a"));
    expect(toggleFavourite(list, quote("A"))).toHaveLength(0);
  });

  it("recognises a saved quote", () => {
    expect(isFavourite([quote("a")], quote("A"))).toBe(true);
    expect(isFavourite([quote("a")], quote("b"))).toBe(false);
  });
});

describe("formatForSharing", () => {
  it("quotes the text and credits the author", () => {
    expect(formatForSharing(quote("Be kind", "Someone"))).toBe('"Be kind" — Someone');
  });
});
