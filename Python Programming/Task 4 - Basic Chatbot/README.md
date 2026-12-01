# Task 4 — Basic Chatbot

Part of the CodeAlpha Python Programming internship.

## What the task asked for

> **Goal:** Build a simple rule-based chatbot.
>
> **Scope:**
> - Input from user like: "hello", "how are you", "bye".
> - Predefined replies like: "Hi!", "I'm fine, thanks!", "Goodbye!".
>
> **Key Concepts Used:** if-elif, functions, loops, input/output.

## What I built

The rules are still if-elif and still data-driven — no model is required for
anything to work — but the matching is layered so it doesn't fall over the
moment someone types something unexpected.

Four matching passes, cheapest first:

1. **Arithmetic** — `what is 12 * (3 + 4)` → `12 * (3 + 4) = 84`
2. **Exact phrase** — `how are you`
3. **Containment** — `hi there, how are you doing today?`
4. **Fuzzy** — `helo`, `hiii`, `how r u` (cutoff 0.80)
5. Anything left over gets a fallback, or is handed to Gemini if a key is set

Beyond the minimum:

- **Learns your name** from "my name is…", "call me…", "I'm…" — and knows
  "I'm fine" is a mood, not a name
- **Won't repeat itself** — asking for two jokes gives two different jokes
- **Safe arithmetic** — parsed with `ast`, only numbers and `+ - * / % **`,
  with an exponent cap and a division-by-zero guard. `eval()` would have been
  one line and a security hole
- **Optional Gemini fallback** on the free tier (key from `.env`, never
  committed). Rules answer first; the model only sees what the rules missed
- **`--explain`** prints the matched intent, confidence and source, which makes
  the matching behaviour visible instead of magic
- **`--log`** saves the conversation as JSON, and `Ctrl+D`/end-of-input exits
  cleanly

## Files and what each one does

| File | Responsibility |
| --- | --- |
| `main.py` | Launcher for this folder |
| `codealpha/chatbot/intents.py` | The rules as data: patterns, replies, priorities |
| `codealpha/chatbot/engine.py` | Normalising, matching, choosing a reply |
| `codealpha/chatbot/arithmetic.py` | Safe expression evaluation |
| `codealpha/chatbot/memory.py` | Name capture, turns, avoiding repeats, transcript |
| `codealpha/chatbot/llm.py` | Gemini client — optional, fails silently to rules |
| `codealpha/chatbot/cli.py` | The conversation loop |

## How to run it

```bash
cd "Python Programming/Task 4 - Basic Chatbot"

python3 main.py                     # rules only unless a key is configured
python3 main.py --explain           # show intent + confidence
python3 main.py --name Mitali
python3 main.py --no-llm            # guaranteed no network calls
python3 main.py --log chat.json     # save the transcript
```

### Enabling the Gemini fallback (optional)

```bash
cp ../.env.example ../.env       # then paste your key after GEMINI_API_KEY=
```

Free tier, no card required: <https://aistudio.google.com/apikey>. Without the
key the chatbot is fully functional on rules alone — the key only adds answers
to questions the rules don't cover.

## What it looks like

```
You: helo
OK  Hi! How can I help you today?
      [intent=greeting confidence=0.89 source=rule]

You: what is 12 * (3 + 4)
OK  12 * (3 + 4) = 84
      [intent=arithmetic confidence=1.00 source=arithmetic]

You: ok thanks, bye
OK  Bye! Take care.
      [intent=goodbye confidence=0.90 source=rule]
```

## Decisions worth explaining

**Rules as data, not a wall of if-elif.** The PDF suggests if-elif. A 300-line
chain is where that normally ends up, and you can't test, inspect or extend it
without reading everything. Each intent is a `@dataclass` with patterns,
responses and a priority, so adding a topic is one entry and the matcher stays
the same size.

**Priorities solve a real conflict.** "ok thanks, bye" matches both `thanks`
and `goodbye`. Goodbye is priority 20, so it wins and the conversation actually
ends. Without priorities, a reply to "thanks" would loop forever.

**Word boundaries for short patterns.** `bye` is three letters; a naive
substring test either skips it (my first bug — "ok thanks, bye" answered as
"thanks") or matches it inside "nearby". Short patterns are matched as whole
words instead.

**No `eval()`.** `eval("__import__('os').system('rm -rf /')")` is a valid
expression. The `ast` walker only accepts numeric constants and arithmetic
operators, so a hostile message gets "I can't work that one out" instead.

**The LLM is a fallback, not the product.** The chatbot must work with no key,
no internet and no quota — that's the point of "rule-based". Gemini is only
consulted when the rules have nothing to say, and any failure returns `None`
silently.

## Tests

64 tests in `tests/test_chatbot.py`:

```bash
cd "Python Programming"
python3 -m pytest tests/test_chatbot.py -v
```

They cover normalisation, exact/containment/fuzzy matching, priority conflicts,
name capture and mood rejection, arithmetic (including rejected imports,
division by zero, huge exponents and float-noise formatting), memory and
transcripts, the LLM client against a stubbed transport (success, HTTP 429,
malformed payload, missing key), and the CLI with scripted input.

## Known limitations

- Fuzzy matching uses `difflib`, not embeddings. It handles typos well and
  paraphrases not at all — that's what the Gemini fallback is for.
- The rule set is English only.
- Conversation memory lasts for the session; only `--log` writes it to disk.
