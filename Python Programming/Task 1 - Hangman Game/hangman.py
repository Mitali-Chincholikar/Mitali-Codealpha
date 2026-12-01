"""
Hangman - CodeAlpha Python Task 1

The player guesses one letter at a time. Six wrong guesses and it's over.
Nothing fancy on purpose: just random, a while loop and some strings.
"""

import random

# The task said 5 predefined words, no file and no API.
WORDS = ["python", "hangman", "laptop", "monsoon", "cricket"]

MAX_WRONG = 6

# Simple stick figures, drawn as the wrong guesses pile up.
STAGES = [
    """
       -----
       |   |
           |
           |
           |
           |
    =========
    """,
    """
       -----
       |   |
       O   |
           |
           |
           |
    =========
    """,
    """
       -----
       |   |
       O   |
       |   |
           |
           |
    =========
    """,
    """
       -----
       |   |
       O   |
      /|   |
           |
           |
    =========
    """,
    """
       -----
       |   |
       O   |
      /|\\  |
           |
           |
    =========
    """,
    """
       -----
       |   |
       O   |
      /|\\  |
      /    |
           |
    =========
    """,
    """
       -----
       |   |
       O   |
      /|\\  |
      / \\  |
           |
    =========
    """,
]


def show_word(word, guessed):
    # Show the letters we know, and a dash for the ones we don't.
    shown = " ".join(letter if letter in guessed else "_" for letter in word)
    return shown


def play_once():
    word = random.choice(WORDS)
    guessed = set()
    wrong = 0

    print("\nI picked a word. %d letters, %d wrong guesses allowed."
          % (len(word), MAX_WRONG))

    while wrong < MAX_WRONG:
        print(STAGES[wrong])
        print("Word: ", show_word(word, guessed))
        if guessed:
            print("Letters used: ", " ".join(sorted(guessed)))

        # Did they finish it?
        if set(word) <= guessed:
            print("\nYou got it! The word was '%s'." % word)
            return True

        guess = input("Guess a letter: ").strip().lower()

        # Small checks so a typo doesn't cost a life.
        if len(guess) != 1 or not guess.isalpha():
            print("Just one letter please.")
            continue
        if guess in guessed:
            print("You already tried '%s'." % guess)
            continue

        guessed.add(guess)

        if guess in word:
            print("Yes, '%s' is in the word." % guess)
        else:
            wrong += 1
            print("Nope. %d wrong guess%s so far."
                  % (wrong, "" if wrong == 1 else "es"))

    print(STAGES[MAX_WRONG])
    print("\nOut of guesses. The word was '%s'." % word)
    return False


def main():
    print("=" * 40)
    print(" HANGMAN ")
    print("=" * 40)

    wins = 0
    played = 0

    while True:
        played += 1
        if play_once():
            wins += 1

        again = input("\nPlay again? (y/n): ").strip().lower()
        if again not in ("y", "yes"):
            break

    print("\nYou won %d out of %d round%s. Thanks for playing!"
          % (wins, played, "" if played == 1 else "s"))


if __name__ == "__main__":
    main()
