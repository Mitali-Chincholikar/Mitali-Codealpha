"""The word bank.

The PDF asked for five predefined words with no file and no API. That's the
floor, not the ceiling: this is still a plain in-code list (nothing to load,
nothing to fail at runtime) but it's big enough that repeat plays don't repeat
words, and each word carries a category and an offline hint so a hint is
always available even with no internet.
"""

import random
from dataclasses import dataclass

EASY = "easy"
MEDIUM = "medium"
HARD = "hard"
DIFFICULTIES = (EASY, MEDIUM, HARD)


@dataclass(frozen=True)
class Word:
    text: str
    category: str
    hint: str
    difficulty: str

    @property
    def letters(self):
        return {ch for ch in self.text if ch.isalpha()}


WORDS = (
    # easy - short, common words
    Word("python", "programming", "A snake, and the language this is written in.", EASY),
    Word("laptop", "hardware", "You're probably looking at one right now.", EASY),
    Word("monsoon", "weather", "June to September in India.", EASY),
    Word("cricket", "sport", "Eleven players, one bat.", EASY),
    Word("coffee", "food", "Most developers run on it.", EASY),
    Word("garden", "nature", "Where you grow things.", EASY),
    Word("winter", "weather", "The cold season.", EASY),
    Word("rocket", "space", "Goes up very fast.", EASY),

    # medium
    Word("keyboard", "hardware", "You type on it.", MEDIUM),
    Word("algorithm", "programming", "A set of steps that solves a problem.", MEDIUM),
    Word("variable", "programming", "A name that holds a value.", MEDIUM),
    Word("umbrella", "objects", "Useful when the monsoon starts.", MEDIUM),
    Word("festival", "culture", "Diwali is one.", MEDIUM),
    Word("hospital", "places", "Where doctors work.", MEDIUM),
    Word("triangle", "maths", "Three sides, 180 degrees.", MEDIUM),
    Word("sandwich", "food", "Two slices with something between.", MEDIUM),

    # hard
    Word("recursion", "programming", "A function that calls itself.", HARD),
    Word("inheritance", "programming", "How child classes reuse a parent.", HARD),
    Word("asynchronous", "programming", "Not happening at the same time.", HARD),
    Word("cryptography", "security", "The maths behind secret messages.", HARD),
    Word("architecture", "engineering", "How the parts of a system fit together.", HARD),
    Word("juggernaut", "vocabulary", "A huge, unstoppable force.", HARD),
    Word("quarantine", "health", "Isolation to stop something spreading.", HARD),
    Word("silhouette", "art", "A dark shape against a bright background.", HARD),
)

_BY_DIFFICULTY = {
    level: tuple(w for w in WORDS if w.difficulty == level) for level in DIFFICULTIES
}


def words_for(difficulty):
    """All words at a difficulty, or the whole bank for 'mixed'."""
    if difficulty == "mixed":
        return WORDS
    if difficulty not in _BY_DIFFICULTY:
        raise ValueError("unknown difficulty %r (expected one of %s or 'mixed')"
                         % (difficulty, ", ".join(DIFFICULTIES)))
    return _BY_DIFFICULTY[difficulty]


def pick_word(difficulty="mixed", rng=None):
    """Choose a word at random for the given difficulty."""
    rng = rng or random
    return rng.choice(words_for(difficulty))
