# Testing

232 tests, no network required, whole suite runs in about half a second.

```bash
cd "Python Programming"
pip install -r requirements-dev.txt
python3 -m pytest            # 232 passed
python3 -m pytest -v         # one line per test
```

## Why this project has tests

Not to look professional. Four concrete reasons:

**1. The logic is invisible until it's called.** Hangman's win condition is
`set(word) <= guessed`. Portfolio totals depend on currency conversion. Those
lines can be wrong in ways that only show up on the fifth hand-typed game. A
test calls them directly, so the bug surfaces now instead of in the demo video.

**2. Manual testing misses the boring cases.** Nobody types `""`, `"  "`,
`"1"`, `None`, a 500-character message or a zero-share holding by hand. Those
are exactly the inputs that crash a script in front of an evaluator. Here they
are `@pytest.mark.parametrize` one-liners.

**3. Tests let me refactor without fear.** The v1 Hangman checked guesses
inside its `while` loop. Moving that into a pure `HangmanGame` class only felt
safe because the same tests kept passing afterwards.

**4. Failure behaviour is a feature.** The automation task has to cope with a
dead site, a 404, a robots.txt block and a malformed CSV. Those paths are
almost impossible to trigger on demand — they're trivial with a stubbed
transport.

## What is covered, file by file

| File | Tests | Focus |
| --- | --- | --- |
| `test_hangman_engine.py` | 31 | Every rule: win, loss, win on the last life, repeated/invalid guesses, non-letter characters, hint cost |
| `test_hangman_support.py` | 28 | Word bank integrity, gallows mapping, stats round-trip (incl. corrupt file), dictionary client success/cache/failure |
| `test_portfolio.py` | 55 | Money formatting (lakh grouping, rounding), valuation maths, FX, unpriced handling, Stooq parsing, cache TTL, all 3 exports, CLI |
| `test_automation.py` | 54 | Real temp folders: collisions, dry-run, idempotency, encodings; stubbed HTTP: retries, backoff, 404, robots, cache |
| `test_chatbot.py` | 64 | Normalisation, all four matching passes, priority conflicts, name capture, safe arithmetic, LLM client, CLI |

## Proof the tests actually bite

A green suite proves nothing if the tests are too weak to fail. So I broke the
code on purpose and re-ran it. Every mutation was caught:

| Deliberate bug | Result |
| --- | --- |
| Hangman loses a life one guess too late (`>=` → `>`) | **4 failed**, 27 passed |
| Money rounds down instead of half-up | **1 failed**, 54 passed |
| Goodbye intent drops from priority 20 to 1 | **1 failed**, 63 passed |
| Email regex loses the sentence-ending fix | **1 failed**, 53 passed |

All four were then restored and the suite returned to 232 passed. This is a
small version of mutation testing — if you ever change the rules and the tests
stay green, that's the moment to look closer.

## Bugs this suite caught during development

Real defects, not hypothetical ones:

1. **EOF infinite loop** — end of input re-prompted forever instead of exiting
2. **`format_money` crash** — string unpacked into three variables
3. **Trailing full stop** — `me@site.com.` matched nothing at all
4. **UTF-16 guess** — the encoding fallback silently mangled Latin-1 files
5. **`bye` ignored** — 3-letter patterns were skipped, so "ok thanks, bye" answered "thanks"
6. **Float noise** — `0.1 + 0.2` was displayed as `0.30000000000000004`
7. **A test that only passed on my machine** — one case asserted "fetching
   fails", which was true here (no internet) and false on GitHub Actions
   (internet). It passed locally and failed in CI. Fixed by stubbing the
   client instead of relying on the absence of a network — a test must not
   depend on where it runs.

## What is *not* tested, honestly

- **Live API calls.** My development machine only had GitHub and PyPI
  reachable, so Stooq, Frankfurter, dictionaryapi.dev and Gemini were never
  contacted for real. The
  response *parsing* and every failure path are tested with injected
  transports; the live round-trip needs one manual run on your own machine.
- **Rendering.** Tests assert content, not colours or table widths. With
  `rich` absent the plain fallback is exercised, not the styled output.
- **Interactive typing.** The `input()` loop is tested with scripted input, not
  a real terminal.
- **Platform differences.** Windows path separators and terminal encodings
  aren't covered; CI runs on Ubuntu only.
- **Real network conditions** — timeouts, captive portals, slow DNS. Those are
  simulated with stubs, not reproduced.

## Continuous integration

`.github/workflows/tests.yml` runs this suite on every push, against Python
3.10, 3.12 and 3.13, and then checks that all four entry points start up.
(3.8 was removed from the matrix: it is end-of-life, and GitHub's current
runner image no longer ships it - the job failed to even set up Python.) The
result appears under the **Actions** tab of the repository — that's the
quickest way to confirm the project is healthy without running anything
locally.
