# Task 1 — Hangman Game

Part of the CodeAlpha Python Programming internship.

## What the task asked for

> **Goal:** Create a simple text-based Hangman game where the player guesses a word one letter at a time.
>
> **Simplified Scope:**
> - Use a small list of 5 predefined words (no need to use a file or API).
> - Limit incorrect guesses to 6.
> - Basic console input/output — no graphics or audio.
>
> **Key Concepts Used:** `random`, while loop, if-else, strings, lists.

## What I built

A full console game — still no graphics, as required — with the game rules
completely separated from the terminal code so they can be tested on their own.

What's in it beyond the minimum:

- **24 words** in three difficulty levels, each with a category and a hint
- **Hints that cost a life.** Typing `hint` reveals a clue and takes one of
  your six lives with it, so using one is a real decision
- **Hints come from a free dictionary API** (dictionaryapi.dev, no key, no
  signup). If the network is down you still get the bundled offline hint, so
  the game never stalls waiting on an API
- **Persistent record** — games, wins, streak, best streak and a per-difficulty
  breakdown, saved to JSON with an atomic write so a crash can't corrupt it
- **Forgiving input** — typos, repeated letters and stray spaces don't cost
  lives, and `Ctrl+C`/end-of-input exits cleanly instead of throwing a traceback

## Files and what each one does

| File | Responsibility |
| --- | --- |
| `main.py` | Launcher so you can run it from this folder |
| `codealpha/hangman/engine.py` | The rules. No `input()`, no `print()` — pure, testable logic |
| `codealpha/hangman/words.py` | The word bank and difficulty filtering |
| `codealpha/hangman/art.py` | The gallows drawings, mapped from wrong-guess count |
| `codealpha/hangman/hints.py` | Dictionary API client with a disk cache and offline fallback |
| `codealpha/hangman/stats.py` | Score persistence (atomic JSON writes) |
| `codealpha/hangman/cli.py` | The round loop, prompts and rendering |

## How to run it

```bash
cd "Python Programming/Task 1 - Hangman Game"
python3 main.py                      # play
python3 main.py --difficulty hard    # easy | medium | hard | mixed
python3 main.py --stats              # see your record
python3 main.py --offline            # never call the API
python3 main.py --reset-stats        # wipe the record
```

No installation needed; the standard library is enough.

## What it looks like

```
+-------+
|       |
|   O   |
|  /|\  |
|       |
|       |
===========

Word           Lives  Category     Misses
-------------  -----  -----------  ------
p y t h o _    3/6    programming  a b z

Guess a letter (or 'hint' / 'quit'): n
OK  'n' is in the word.
```

## Decisions worth explaining

**The rules are a separate module.** The first version checked guesses inside
the `while` loop in `main()`. That made testing impossible without feeding a
fake stdin, so the loop got replaced with `HangmanGame.guess()`, which takes a
character and returns a result object. The CLI is now a thin shell around it —
which is why 59 tests can run in a fraction of a second with no input mocking.

**A hint costs a life.** The PDF didn't ask for hints. Giving them away free
would make the game trivial, so they're a trade-off instead: one life for one
clue. The engine records the penalty with a `~` marker so it can never be
confused with a guessed letter.

**The API can't break the game.** `DefinitionClient.lookup()` catches network,
HTTP, parsing and unexpected errors and returns `None` — the caller falls back
to the hint bundled with the word. A failed request is invisible to the player.

**Atomic stats writes.** `save()` writes to a temporary file, flushes, then
`os.replace()`s it over the real one. Killing the game mid-write leaves the old
file intact rather than a truncated one.

## Tests

59 tests in `tests/test_hangman_engine.py` and `tests/test_hangman_support.py`:

```bash
cd "Python Programming"
python3 -m pytest tests/test_hangman_engine.py tests/test_hangman_support.py -v
```

They cover every rule (win, loss, win on the last life, repeated guesses,
invalid input, non-letter characters inside a word), the hint penalty, the
stats round-trip including corrupt and missing files, the gallows mapping, and
the API client with a stubbed opener — success, cache hit, network failure,
missing word and over-long definitions.

## Known limitations

- Hints need `api.dictionaryapi.dev` to be reachable; offline you get the
  bundled hints, which are shorter.
- The word list is in code by design. Loading words from a file would be a
  two-line change, but the brief specifically said no files.
