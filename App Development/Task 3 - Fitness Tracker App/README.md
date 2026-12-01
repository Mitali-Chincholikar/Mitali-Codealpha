# Task 3 — Fitness Tracker App

**Domain:** App Development  
**Source:** `App Development Tasks & Instructions — CodeAlpha M1.pdf`

## Task Details

Create a fitness tracking app:
- The app should allow users to track daily fitness activities like steps, workouts, calories burned, etc.
- Users can add or log their fitness data manually (e.g., workout time, exercise type, calories).
- Include a dashboard or summary screen showing daily/weekly progress.
- UI should be simple, clean, and user-friendly, with visual elements like graphs or progress bars.
- Data can be stored using local storage (like SQLite) or integrated with a backend like Firebase for saving user records.

**Built in:** `App Development/app/src/features/fitness` · **Route:** `#/fitness` · **Tests:** 30

## What it does

- **Today's dashboard** — three progress bars for steps, water and workout
  minutes, each showing `current / goal` and a percentage. Bars are
  `role="progressbar"` with real `aria-valuenow`, so they're readable by a
  screen reader, not just coloured rectangles.
- **Quick add** — `+500 steps`, `+1 glass`, `+10 min` for the things you log
  twenty times a day, plus a form for an exact number.
- **This week** — a seven-bar chart of daily steps, with the highest day scaled
  to full height and each bar labelled, plus a week summary line.
- **Streak** — consecutive days where *all three* goals were met. A day you
  haven't logged yet doesn't break yesterday's streak; a day that ended short
  does.
- **History** — everything logged today, individually removable.

## Beyond the brief

The brief says "store the data". The interesting question is *what* to store:

- **Entries are immutable records, not counters.** `{ id, type, value, day }`
  rather than `steps: 4500`. Counters drift the moment you add undo, editing,
  or a second device; records don't. Totals, the chart, the streak and the
  history list are all derived from the same list, so they can't disagree.
- **Deleting one entry can't corrupt a total.** Remove a mistaken `+500 steps`
  and every number that depends on it recomputes; there's no compensating
  write to forget.
- **Dates are day keys (`YYYY-MM-DD`), not timestamps.** "Today's steps" means
  the local calendar day, so a log at 23:58 and one at 00:02 land on the right
  days even across a DST change, and the chart doesn't sprout a phantom
  23-hour day.
- **Goals are per-activity, stored, and editable** on the page, defaulting to
  8,000 steps, 8 glasses and 30 minutes — the common-guidance defaults that
  make the bars mean something on day one.

## Files

| File | Responsibility |
| --- | --- |
| `logic.ts` | entry model, daily totals, week series, streak, goal maths, week summary |
| `FitnessApp.tsx` | dashboard, quick add, form, chart, history, goals |
| `logic.test.ts` | 21 tests — totals, week boundaries, streak edge cases, percentages |
| `FitnessApp.test.tsx` | 9 tests — quick add, manual entry, delete, persistence, goal change, chart |

## Tests

```bash
cd "App Development/app"
npx vitest run src/features/fitness
```

30 passing. The streak tests are the ones worth reading: they cover today
logged, today not yet logged, a missed day in the middle, an entry logged twice
in one day, and a streak that should stop counting when the day before was
short. Week-boundary tests run on fixed dates rather than "now" so they don't
fail on a Sunday.

## Decisions

- **No calories field.** Steps, water and workout minutes are things you can
  count honestly; calories burned is a guess dressed up as a number, and a
  tracker that lies to you is worse than one with three fields.
- **localStorage, not SQLite or Firebase.** This is a browser app with no
  backend — an embedded database would add a dependency, a worker and a
  migration path to solve a problem one JSON array already solves. If a sync
  backend were ever added, the entry list is exactly the shape you'd post.
- **One chart, not five.** Steps over the last seven days is the question
  people actually ask ("how was my week?"); stacking four charts on one screen
  makes none of them readable.
- **No "edit entry".** Deleting and re-adding is two taps and removes a whole
  class of stale-total bugs.

## Limitations

- Single device, single user — no sync, no export.
- Water is counted in glasses, not millilitres; a glass means whatever your
  glass means.
- No history beyond today: past days live in the week chart and in the streak,
  not in a browsable list.
