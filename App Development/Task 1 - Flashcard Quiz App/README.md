# Task 1 — Flashcard Quiz App

**Domain:** App Development  
**Source:** `App Development Tasks & Instructions — CodeAlpha M1.pdf`

## Task Details

Create a flashcard quiz app for studying. Users can:
- Each flashcard will have a question on the front and answer on the back, with a "Show Answer" button.
- Users can navigate between cards using "Next" and "Previous" buttons.
- Users should be able to add, edit, and delete flashcards for customization.
- The app should have a simple and clean user interface for easy usage.

**Built in:** `App Development/app/src/features/flashcards` · **Route:** `#/flashcards` · **Tests:** 26

## What it does

- **Deck management** — add a card with a question and an answer, edit any card
  in place, delete one. Duplicate questions are rejected with an inline hint
  instead of a silent no-op, and both fields are trimmed before saving.
- **Study mode** — a card shows its question; *Show answer* (or the space bar)
  flips it with a real 3D transform; then you grade yourself:
  **Again / Good / Easy** (keys `1` `2` `3`). *Next* and *Previous* (arrow keys)
  move through the deck.
- **Progress that means something** — a session bar shows how many cards you've
  graded, and a "due today" counter tells you what's waiting for you tomorrow.

## Beyond the brief

The task asks for a deck you can click through. A deck you click through is a
document, not a study tool: you'd see the same card in the same order every
time, whether or not you actually knew it. So the scheduler is real —

- **Spaced repetition (SM-2 flavour)** lives in `shared/srs.ts`. Every card
  carries an ease factor (2.5 to start, clamped to 1.3–2.8), an interval in
  days, and a due date. *Again* drops the interval to ten minutes, *Good*
  multiplies it by the ease factor, *Easy* adds a bonus multiplier and nudges
  ease up. Intervals cap at 180 days so an abandoned deck doesn't disappear for
  a year.
- The same scheduler drives the **Language Learning** task, which is why it sits
  in `shared/` rather than inside this folder.
- Deck and scheduling state persist in versioned localStorage, so closing the
  tab is safe — and a corrupt value falls back to the sample deck instead of
  crashing the app.

## Files

| File | Responsibility |
| --- | --- |
| `logic.ts` | card validation, deck mutations, study order, session stats |
| `FlashcardsApp.tsx` | deck list, editor, study view, keyboard handling |
| `logic.test.ts` | 19 tests — validation, duplicates, ordering, stats |
| `FlashcardsApp.test.tsx` | 7 tests — add → study → grade → edit → delete, through the UI |

## Tests

```bash
cd "App Development/app"
npx vitest run src/features/flashcards
```

26 passing. The component tests drive the real DOM: they type into the form,
click *Show answer*, press a grading button, then assert that the card's due
date moved into the future — the check is on the stored data, not just on
pixels changing colour.

## Decisions

- **Edits don't reset scheduling.** Fixing a typo in a card you've already
  learned shouldn't send it back to day zero — but a changed *question* does
  reset it, because at that point it's arguably a different card.
- **One card per study step.** No cramming the whole deck onto one screen: the
  flip animation and the grade buttons need focus, and keyboard shortcuts are
  only unambiguous when a single card is active.
- **Local-only.** No account, no sync. This is personal study material and
  nothing here justifies a backend.

## Limitations

- No import/export yet (CSV or Anki `.apkg` would be the natural next step).
- Cards are text only — no images or audio.
