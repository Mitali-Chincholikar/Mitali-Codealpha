# Task 2 — Random Quote Generator

**Domain:** App Development  
**Source:** `App Development Tasks & Instructions — CodeAlpha M1.pdf`

## Task Details

Develop an app that:
- The app should display a random quote every time the user opens the app or clicks a button.
- Include a "New Quote" button that shows a different quote on each click.
- Each quote should display text and author name clearly.
- The app must have a clean and minimal UI for better user experience.

**Built in:** `App Development/app/src/features/quotes` · **Route:** `#/quotes` · **Tests:** 19

## What it does

- On open, a quote appears — text, author, and nothing else competing for
  attention.
- **New quote** fetches from `zenquotes.io` (free, no key, no signup). While it
  loads, the button shows a spinner and further clicks are ignored, so you can't
  end up with three requests racing and the last one winning.
- A badge on the card says **Live** when the quote came from the API and
  **Saved** when it didn't; a toast explains the fallback the first time it
  happens.
- **Copy** puts the quote and author on the clipboard with a confirmation
  toast, and **Share** uses the Web Share API where the browser has one.
  **Save** (star) adds it to the favourites list underneath, which survives a
  reload.

## Beyond the brief

"New Quote" that always works is the whole point of the task, so the failure
path got as much attention as the happy path:

- **The request never throws.** `shared/api.ts` wraps `fetch` with an 8-second
  `AbortController` timeout and returns `{ ok, data } | { ok: false, error }`.
  Bad JSON, a 404, a network drop, or a hung connection all land in the same
  place instead of becoming an unhandled rejection.
- **Twelve quotes ship inside the bundle.** If the API is unreachable, the app
  serves one of those and labels it *offline* — the feature degrades, it doesn't
  break. This matters on planes, on bad hotel Wi-Fi, and in a sandbox that
  can't reach the outside world.
- **The payload is validated, not trusted.** ZenQuotes returns an array of
  objects whose fields can be missing; anything without non-empty `q` and `a`
  strings is discarded rather than rendered as "undefined".
- **Repeats are avoided within a session** where the deck allows it, because a
  generator that shows the same quote twice in a row feels broken.

## Files

| File | Responsibility |
| --- | --- |
| `logic.ts` | API response validation, offline fallback, dedupe, favourites, formatting |
| `QuotesApp.tsx` | quote card, actions, toast, favourites list |
| `logic.test.ts` | 13 tests — validation, fallback, repeats, favourites |
| `QuotesApp.test.tsx` | 6 tests — load, fetch, copy, star, offline path |

## Tests

```bash
cd "App Development/app"
npx vitest run src/features/quotes
```

19 passing. The API is mocked with `vi.stubGlobal("fetch", …)` so the live path
is exercised without a network: a good payload, a 500, invalid JSON, a timeout,
and an empty array each produce the expected screen state.

## Decisions

- **ZenQuotes over the alternatives** — quotable.io is unmaintained and needs a
  proxy for CORS in some setups; API Ninjas wants a key. ZenQuotes is keyless
  and CORS-friendly.
- **Favourites are a set of quote texts, not ids.** The API has no stable id,
  so identity is derived from the text plus author — which also means favouriting
  the same quote twice does nothing instead of duplicating it.
- **No auto-rotating carousel.** A quote that changes by itself while you're
  reading it is hostile. It changes when you ask it to.

## Limitations

- ZenQuotes rate-limits by IP (about 5 requests per 30 seconds). The app doesn't
  count requests, it just trusts the fallback when the API says no.
- Quotes are English only; ZenQuotes doesn't serve translations.
