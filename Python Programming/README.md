# Python Programming

Tasks from **`Python Programming Tasks & Instructions — CodeAlpha M1.pdf`**.

CodeAlpha asks for **any 2 or 3 of the 4 tasks** for the certificate. All four
are complete here.

| # | Task | Entry point | Tests | Status |
| --- | --- | --- | --- | --- |
| 1 | [Hangman Game](Task%201%20-%20Hangman%20Game/README.md) | `Task 1 - Hangman Game/main.py` | 59 | Done |
| 2 | [Stock Portfolio Tracker](Task%202%20-%20Stock%20Portfolio%20Tracker/README.md) | `Task 2 - Stock Portfolio Tracker/main.py` | 55 | Done |
| 3 | [Task Automation](Task%203%20-%20Task%20Automation%20with%20Python%20Scripts/README.md) | `Task 3 - .../main.py` | 54 | Done |
| 4 | [Basic Chatbot](Task%204%20-%20Basic%20Chatbot/README.md) | `Task 4 - Basic Chatbot/main.py` | 64 | Done |

**232 tests, all passing.** Why they exist, what they cover and what they
don't: [`TESTING.md`](TESTING.md). CI runs them on every push (`.github/workflows/tests.yml`).

## How this is organised

Each task folder is the way you'd normally run it, and each one is a thin
launcher into a shared package:

```
Python Programming/
├── codealpha/                  # the actual implementation
│   ├── ui.py                   # one output layer for all four tasks
│   ├── config.py               # paths, cache dirs, .env loading
│   ├── hangman/                # Task 1
│   ├── portfolio/              # Task 2
│   ├── automation/             # Task 3
│   └── chatbot/                # Task 4
├── tests/                      # 232 tests
├── Task 1 - Hangman Game/
│   ├── main.py                 # launcher
│   └── README.md               # task requirements + write-up
├── Task 2 - Stock Portfolio Tracker/
├── Task 3 - Task Automation with Python Scripts/
├── Task 4 - Basic Chatbot/
├── requirements.txt            # optional extras only
├── requirements-dev.txt        # + pytest
├── pyproject.toml
└── .env.example                # optional Gemini key
```

Splitting the code out of the task folders means the four tasks share one
output layer and one config loader instead of copy-pasting them four times.
Each folder still runs on its own with `python3 main.py`.

## Requirements

- **Python 3.8+** — written to run on 3.8, exercised by CI on 3.10, 3.12 and 3.13
- **Nothing else.** Every task runs on the standard library.
- Optional: `pip install -r requirements.txt` for `rich` (nicer tables and
  colour — detected automatically, plain text without it)

## Running

```bash
cd "Python Programming"

# Task 1
python3 "Task 1 - Hangman Game/main.py" --difficulty hard

# Task 2
python3 "Task 2 - Stock Portfolio Tracker/main.py" --offline --demo

# Task 3
python3 "Task 3 - Task Automation with Python Scripts/main.py" emails \
        "Task 3 - Task Automation with Python Scripts/sample_data/sample_notes.txt"

# Task 4
python3 "Task 4 - Basic Chatbot/main.py" --explain
```

Or from inside any task folder:

```bash
cd "Task 4 - Basic Chatbot"
python3 main.py
```

## Tests

```bash
cd "Python Programming"
pip install -r requirements-dev.txt
python3 -m pytest              # 232 passed
python3 -m pytest tests/test_portfolio.py -v
```

See [`TESTING.md`](TESTING.md) for what each file covers, the bugs the suite
caught, and the deliberate-bug experiments that prove it can fail.

## APIs used (all free, none need a payment method)

| Task | Service | Key needed? |
| --- | --- | --- |
| 1 | [dictionaryapi.dev](https://dictionaryapi.dev) — word definitions for hints | No |
| 2 | [stooq.com](https://stooq.com) — share prices | No |
| 2 | [frankfurter.app](https://frankfurter.app) — exchange rates | No |
| 4 | [Gemini](https://aistudio.google.com/apikey) — optional answer fallback | **Yes, optional** |

Only the chatbot's key is needed, and only if you want the model fallback —
`.env` is git-ignored. Every API failure degrades to offline behaviour instead
of crashing, so all four tasks work on a machine with no internet at all.

## Design decisions across the four tasks

- **Logic separated from I/O.** Every task's rules live in a module that never
  calls `input()` or `print()`, which is why there are 232 tests and not four
  "it works on my machine" demos.
- **Money in `Decimal`**, never floats.
- **Optional dependencies are truly optional** — no `rich`, no API key, and no
  network still runs everything.
- **Failures are handled, not hidden** — expired prices, dead links, blocked
  robots.txt and missing keys all produce a clear message and a sensible
  fallback.
