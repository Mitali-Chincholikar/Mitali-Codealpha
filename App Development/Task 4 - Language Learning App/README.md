# Task 4 — Language Learning App

**Domain:** App Development  
**Source:** `App Development Tasks & Instructions — CodeAlpha M1.pdf`

## Task Details

Build an interactive language learning app:
- The app should help users learn new words, phrases, or sentences in a selected language.
- Include daily lessons or flashcards with translations and pronunciations.
- Users can take quizzes or practice tests to check their learning progress.
- The app should have a clean and intuitive UI, with categories like vocabulary, grammar etc.
- Learning data can be stored locally or synced using a backend like Firebase.

**Built in:** `App Development/app/src/features/language` · **Route:** `#/language` · **Tests:** 43

## What it does

- **Three languages** — Spanish, Hindi and French, twelve entries each across
  two categories: eight **vocabulary** words and four **phrases**. Hindi is
  rendered in Devanagari with a romanised hint, not transliterated away.
- **Practice mode** — one card at a time: the term and a phonetic hint
  (`OH-lah`), a **Pronounce** button, then **Show meaning** reveals the
  translation and an example sentence before you grade yourself —
  *Again / Got it / Easy*.
- **Quiz mode** — six multiple-choice questions with four options each, drawn
  from the same list. The right answer is highlighted green, a wrong pick turns
  red and names the correct meaning, and the final screen shows your score with
  a line telling you what happens next.
- **Categories** — *Everything / Vocabulary / Phrases*; practice and quiz both
  respect the filter.
- **Progress** — a bar and a `seen / learned` counter per language, plus a count
  of words due for review.
- **Look up a word** — anything you type in English is translated through
  MyMemory, whose free endpoint needs no key.

## Beyond the brief

- **Quizzes feed the schedule.** Most language apps treat the quiz as a
  separate mini-game. Here a quiz answer is graded into the *same* SM-2
  scheduler the practice loop and the flashcard app use: a correct answer gets
  the normal review step, a miss comes back in ten minutes. Your score and your
  future reviews are one system, not two.
- **Distractors are real.** `buildQuiz` picks wrong answers from the same
  language, never repeating a translation, then shuffles — so a question can't
  be answered by spotting the odd one out. Generation is seeded in tests, so a
  failure reproduces.
- **Categories have content behind them.** A "Grammar" tab with three entries
  would be decoration; phrases are the useful second category for a beginner
  (asking prices, directions, the bill), so that's what's there.
- **Pronunciation that degrades honestly.** `speak()` reports whether the
  browser actually started an utterance; if speech synthesis is missing, the
  screen says so instead of doing nothing.
- **Translation is never load-bearing.** Lookup needs the network; the lessons
  don't. Offline, the lookup field explains itself and the drills keep working.

## Files

| File | Responsibility |
| --- | --- |
| `logic.ts` | languages, words and phrases, category filter, next-card choice, stats, translation URL + response parsing |
| `quiz.ts` | quiz generation, scoring, folding results into the scheduler |
| `LanguageApp.tsx` | language switch, mode and category controls, practice card, quiz flow, lookup |
| `logic.test.ts` | 19 tests — content integrity, categories, ordering, stats, translation parsing |
| `quiz.test.ts` | 14 tests — generation, options, dedupe, determinism, scoring, scheduling |
| `LanguageApp.test.tsx` | 10 tests — practice, grading, quiz run, wrong answer, language switch, speech, lookup |

## Tests

```bash
cd "App Development/app"
npx vitest run src/features/language
```

43 passing. The quiz component test plays a full six-question round by reading
the term on screen, looking up its translation in the deck, clicking it, and
asserting the score screen says `100% — 6 of 6` — then that the progress bar
moved, because a quiz that doesn't change your schedule is a toy.

## Decisions

- **Twelve entries per language, hand-checked.** A thousand scraped words with
  machine phonetics would look impressive and teach the wrong pronunciation.
  Every entry here has a phonetic hint and an example sentence written by hand,
  which is also why the count is small enough to read in a sitting.
- **Practice and quiz split by mode, not by screen.** Two tabs on one page keep
  the progress bar and the language switch in the same place; separate routes
  would make switching feel like navigating away.
- **MyMemory over Google Translate.** Google's API requires a key and billing;
  MyMemory's `get` endpoint is free and keyless, with the trade-off of a
  rate limit and odd warning strings in the payload — hence `parseTranslation`
  rejecting anything containing `MYMEMORY`.
- **localStorage, not Firebase.** Same reasoning as the fitness app: no
  backend exists, and the schedule is a small JSON map.

## Limitations

- Content is a starter deck, not a course: no lessons, no grammar explanations.
- MyMemory free tier is rate-limited and its quality varies; it's a lookup
  aid, not a translation engine.
- Speech depends on the voices installed on your OS; Hindi voices are missing on
  some Linux installs, and the app will say so rather than pretend.
- Progress is per browser — clearing site data resets it.
