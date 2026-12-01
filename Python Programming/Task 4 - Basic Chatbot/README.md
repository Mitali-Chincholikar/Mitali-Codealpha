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

`chatbot.py`. It asks your name first, then keeps replying until you say bye.
Everything is if-elif — there's no model and no dataset, which is exactly what
"rule-based" means here.

What it can currently answer:

| You say | It replies |
| --- | --- |
| hello / hi / hey | a random greeting |
| good morning / afternoon / evening | a greeting that matches the actual time |
| how are you | "I'm fine, thanks! How about you?" |
| i am fine / good / great | asks what you'd like to talk about |
| i'm sad / tired / bad | something sympathetic |
| what is your name / who are you | explains what it is |
| help / what can you do | lists what it understands |
| time / date | the real current time or date |
| thank you | "You're welcome!" |
| tell me a joke | one of two programming jokes |
| bye / goodbye / exit | says goodbye and stops |

Anything else gets a "sorry, I didn't understand that" reply rather than an
error.

## How to run it

```
cd "Python Programming/Task 4 - Basic Chatbot"
python3 chatbot.py
```

## What it looks like

```
==================================================
 BASIC CHATBOT
==================================================
Type 'bye' whenever you want to stop.

Before we start, what's your name? Mitali

Good morning! Nice to meet you, Mitali! How can I help?

You: hello
Bot: Hi! How can I help you today?

You: how are you?
Bot: Doing well, thank you for asking. And you?

You: what is your name
Bot: I'm a small rule-based chatbot, built for CodeAlpha Task 4.

You: what is the time
Bot: It's 08:35 AM right now.

You: bye
Bot: Goodbye! It was nice talking to you.
```

## How it works

All the thinking happens in `get_reply()`, which returns two things: the reply
text and whether the conversation should end. `main()` only handles the
input/output loop, which made it easy to test the replies on their own.

Before matching anything, the input is lowercased and the punctuation is
stripped out:

```python
for ch in "!?.,;:":
    text = text.replace(ch, "")

text = " ".join(text.split())
```

That way `Hello!`, `hello` and `hello   ` all reach the same branch, and I don't
need a separate rule for each one. The second line also squeezes repeated
spaces down to one.

For greetings and fallbacks I used `random.choice()` from a short list, so it
doesn't say the identical sentence every single time.

## What I learned

- Order matters. I put the goodbye check at the top because "bye" is a short
  word that could accidentally match a looser rule further down.
- `text in ("bye", "goodbye")` and `"how are you" in text` are different tests.
  The first is "is the message exactly this", the second is "does the message
  contain this". Mixing them up was my first bug — "hello there" wasn't being
  caught.
- Catching `EOFError` and `KeyboardInterrupt` means Ctrl+C exits politely
  instead of showing a traceback, which looks a lot more finished.
- A lookup dictionary of keywords would have been shorter, but the task asked
  for if-elif and honestly the chain is easier to read while you're adding
  rules one at a time.
