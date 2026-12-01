/**
 * Quote app rules.
 *
 * The API is optional: the bundled quotes below mean the screen is never
 * empty, and the network only ever upgrades what's shown.
 */

export interface Quote {
  text: string;
  author: string;
  source: "api" | "offline";
}

export const API_URL = "https://zenquotes.io/api/random";

export const OFFLINE_QUOTES: ReadonlyArray<Quote> = [
  { text: "Simplicity is the soul of efficiency.", author: "Austin Freeman", source: "offline" },
  { text: "First, solve the problem. Then write the code.", author: "John Johnson", source: "offline" },
  { text: "Programs must be written for people to read.", author: "Harold Abelson", source: "offline" },
  { text: "The best way to predict the future is to invent it.", author: "Alan Kay", source: "offline" },
  { text: "Make it work, make it right, make it fast.", author: "Kent Beck", source: "offline" },
  { text: "Talk is cheap. Show me the code.", author: "Linus Torvalds", source: "offline" },
  { text: "Any fool can write code that a computer understands.", author: "Martin Fowler", source: "offline" },
  { text: "Premature optimisation is the root of all evil.", author: "Donald Knuth", source: "offline" },
  { text: "Deleted code is debugged code.", author: "Jeff Sickel", source: "offline" },
  { text: "You can't fix by analysis what you broke by design.", author: "Unknown", source: "offline" },
  { text: "A little progress each day adds up to big results.", author: "Satya Nani", source: "offline" },
  { text: "Discipline beats motivation on the days both are missing.", author: "Unknown", source: "offline" },
];

/** ZenQuotes returns `[{ q: "text", a: "author", h: "<html>" }]`. */
export function parseApiResponse(payload: unknown): Quote | null {
  if (!Array.isArray(payload) || payload.length === 0) return null;

  const first = payload[0] as Record<string, unknown>;
  const text = typeof first.q === "string" ? first.q.trim() : "";
  const author = typeof first.a === "string" ? first.a.trim() : "";

  if (!text) return null;

  return { text, author: author || "Unknown", source: "api" };
}

/** A random bundled quote that isn't the one already on screen. */
export function offlineQuote(random: number = Math.random(), avoid?: Quote): Quote {
  const pool =
    avoid && OFFLINE_QUOTES.length > 1
      ? OFFLINE_QUOTES.filter((quote) => quote.text !== avoid.text)
      : OFFLINE_QUOTES;

  const index = Math.min(pool.length - 1, Math.floor(random * pool.length));
  return pool[index];
}

export function sameQuote(a: Quote, b: Quote): boolean {
  return a.text.trim().toLowerCase() === b.text.trim().toLowerCase();
}

export function isFavourite(favourites: Quote[], quote: Quote): boolean {
  return favourites.some((item) => sameQuote(item, quote));
}

export function toggleFavourite(favourites: Quote[], quote: Quote): Quote[] {
  return isFavourite(favourites, quote)
    ? favourites.filter((item) => !sameQuote(item, quote))
    : [...favourites, quote];
}

export function formatForSharing(quote: Quote): string {
  return `"${quote.text}" — ${quote.author}`;
}
