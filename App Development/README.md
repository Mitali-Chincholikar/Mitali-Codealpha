# App Development

Tasks from **`App Development Tasks & Instructions — CodeAlpha M1.pdf`**.

All four tasks are built as one installable web app (PWA) with four
independent features and a shared design system.

| # | Task | Feature folder | Tests |
| --- | --- | --- | --- |
| 1 | [Flashcard Quiz App](Task%201%20-%20Flashcard%20Quiz%20App/README.md) | `app/src/features/flashcards` | 26 |
| 2 | [Random Quote Generator](Task%202%20-%20Random%20Quote%20Generator/README.md) | `app/src/features/quotes` | 19 |
| 3 | [Fitness Tracker App](Task%203%20-%20Fitness%20Tracker%20App/README.md) | `app/src/features/fitness` | 30 |
| 4 | [Language Learning App](Task%204%20-%20Language%20Learning%20App/README.md) | `app/src/features/language` | 43 |

**154 tests, TypeScript strict mode, production build passing.**

## Why a web app

The task says "app" without naming a platform. Three options existed:

- **Flutter / React Native** — a real native build needs a mobile SDK and an
  emulator. Neither is available in this environment, which means the code
  could be written but never actually run or tested. Shipping untested code is
  worse than choosing a different stack.
- **A desktop app (Tkinter/Electron)** — testable, but ties the project to one
  machine and has no shareable link.
- **A web app** — runs everywhere, can be tested headlessly, can be installed
  to a home screen, and gives you a URL to put in your submission form.

So: **React 18 + TypeScript + Vite**, tested with **Vitest + Testing Library**.

## Running it

```bash
cd "App Development/app"
npm install
npm run dev        # http://localhost:5173
```

```bash
npm run build      # typecheck + production bundle into dist/
npm run preview    # serve the built bundle
npm test           # 154 tests
npm run typecheck  # tsc --noEmit
```

Requires Node 18 or newer (developed on Node 22).

## What's here

```
App Development/app/
├── index.html                  # single entry, PWA metadata
├── public/
│   ├── manifest.webmanifest    # installable
│   ├── icon.svg
│   └── sw.js                   # offline shell cache
├── src/
│   ├── App.tsx                 # shell: routing, theme, offline banner
│   ├── Home.tsx                # launcher for the four apps
│   ├── styles.css              # design tokens + components
│   ├── shared/
│   │   ├── api.ts              # fetch with timeouts, never throws
│   │   ├── storage.ts          # versioned localStorage + memory fallback
│   │   ├── srs.ts              # spaced repetition (SM-2 flavoured)
│   │   ├── hooks.ts            # stored state, hash route, theme, online, speech
│   │   ├── format.ts           # dates, plurals, percentages, ids
│   │   └── icons.tsx           # inline SVG, no icon dependency
│   ├── features/
│   │   ├── flashcards/         # Task 1
│   │   ├── quotes/             # Task 2
│   │   ├── fitness/            # Task 3
│   │   └── language/           # Task 4
│   └── test/setup.ts           # jsdom shims for matchMedia, speech, clipboard
└── vite.config.ts              # dev + preview host config, Vitest setup
```

Each feature folder holds its own `logic.ts` (pure rules), its component, and a
test file — so a task can be read, tested and changed without touching the
others.

## How the four apps work

1. **Flashcard Quiz** — write your own cards; study mode schedules each one
   with spaced repetition, so a card you found hard comes back sooner. Keyboard:
   space flips, 1/2/3 grade.
2. **Random Quote** — fetches from zenquotes.io (free, no key). If the request
   fails or the payload is junk it falls back to a bundled list, and the badge
   tells you which one you're looking at. Favourites persist.
3. **Fitness Tracker** — log steps, water and workouts. Entries are immutable
   records rather than running totals, so the week chart, streak and history all
   stay consistent and deleting one entry can't corrupt a counter.
4. **Language Learning** — vocabulary and phrase categories in Spanish, Hindi
   and French; a practice loop with pronunciation (Web Speech API); a scored
   multiple-choice quiz whose results feed the same spaced repetition as the
   flashcard app; and a free translation lookup.

## Shared decisions

- **Everything is stored locally.** No account, no backend, no data leaving the
  browser — which also makes the whole thing work offline.
- **Network is optional.** Both API calls (quotes, translation) return a result
  object instead of throwing, and both screens have a working offline state.
- **Storage is versioned.** Values are wrapped in `{ v, data }`; a version bump
  or corrupt JSON returns the default instead of crashing the app. If
  localStorage is unavailable (private mode, full quota) it falls back to memory
  so the session still works.
- **Accessibility is built in**, not bolted on: skip link, semantic landmarks,
  labelled controls, `aria-pressed` toggles, progress bars with `aria-valuenow`,
  visible focus rings, and `prefers-reduced-motion` handling.
- **No UI framework.** A design system of CSS variables is ~400 lines and keeps
  the bundle at ~50 kB gzipped, with no dependency to update.

## Tests

```bash
cd "App Development/app"
npm test
```

154 tests: scheduling maths, quiz generation, storage versioning and corruption, the fetch
wrapper (timeout, 404, bad JSON, abort), each feature's rules, and component
tests that click through the real UI — adding a card, grading it, logging water,
saving a favourite, switching language, translating a word, sitting a quiz.

## Known limitations

- **Live APIs are stubbed in tests.** The sandbox that built this could only
  reach GitHub and the npm registry, so quotes and translation were verified
  with mocked responses. Run the app and press "New quote" once to confirm the
  live path on your own machine.
- **No icons PNG set.** The manifest points at an SVG icon, which Chrome and
  Firefox accept; older iOS versions want PNGs for the home-screen icon.
- **Speech synthesis** depends on the browser and OS voices installed. The
  button reports when it isn't available rather than failing silently.
- **Single user, single device.** There's no sync; clearing site data clears
  your progress.
