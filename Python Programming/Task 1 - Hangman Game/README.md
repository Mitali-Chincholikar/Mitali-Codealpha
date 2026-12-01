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

One file, `hangman.py`. The game picks a word at random from a list of five,
shows it as dashes, and you guess one letter at a time. Every wrong guess adds
another part to the stick figure. Six wrong guesses and the round is over.

A few small things I added after getting the basic version working:

- It doesn't punish you for a typo. If you type `zz` or `4` instead of a
  letter, it asks again without taking a life off. That felt like the fair
  thing to do.
- Guessing the same letter twice is ignored instead of counted wrong.
- You can play as many rounds as you like, and it keeps score until you quit.

## How to run it

```
cd "Python Programming/Task 1 - Hangman Game"
python3 hangman.py
```

No extra packages, just the standard library.

## What it looks like

```
========================================
 HANGMAN
========================================

I picked a word. 6 letters, 6 wrong guesses allowed.

       -----
       |   |
       O   |
      /|\  |
           |
           |
    =========

Word:  p y t h o _ _ ...
Letters used:  a e h o p t y
Guess a letter: n

You got it! The word was 'python'.

Play again? (y/n): n

You won 1 out of 1 round. Thanks for playing!
```

## How it works

The whole game is one loop. On each turn it prints the current drawing, shows
the letters found so far, checks whether the word is finished, then reads a
guess and updates things. The `while wrong < MAX_WRONG` condition is what ends
the round.

Showing the word happens in `show_word()`, which goes through each letter and
keeps it if it's in the guessed set, otherwise prints a dash:

```python
shown = " ".join(letter if letter in guessed else "_" for letter in word)
```

I used a `set` for the guessed letters because it automatically stops
duplicates and `in` checks are quick.

## What I learned

- Checking `set(word) <= guessed` is a neat way to ask "have they found every
  letter yet" without writing a loop.
- Validating input early saves a lot of confusing behaviour later. My first
  version counted a mistyped guess as a wrong answer, which made the game feel
  unfair to play.
- The stick figure is just a list of strings and an index, `STAGES[wrong]`.
  Something that looks complicated on screen can be very little code.
