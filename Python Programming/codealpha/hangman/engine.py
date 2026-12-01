"""Hangman rules.

Deliberately free of input(), print() and file access so the whole game can be
unit-tested by simply calling methods. The CLI layer handles all the I/O.
"""

from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    IN_PROGRESS = "in_progress"
    WON = "won"
    LOST = "lost"


class InvalidGuess(ValueError):
    """The caller passed something that can't be used as a guess."""


@dataclass(frozen=True)
class GuessResult:
    letter: str
    correct: bool
    status: Status
    wrong_count: int
    masked_word: str
    revealed: bool          # did this guess reveal at least one new letter
    finished: bool

    @property
    def remaining_lives(self):
        return max(0, self.wrong_count)


class HangmanGame:
    """One round of Hangman.

    >>> game = HangmanGame("cat", max_wrong=2)
    >>> game.guess("c").correct
    True
    >>> game.guess("z").status
    <Status.IN_PROGRESS: 'in_progress'>
    >>> game.guess("a").masked_word
    'c a _'
    """

    def __init__(self, word, max_wrong=6):
        word = str(word).strip().lower()
        if not word or not any(ch.isalpha() for ch in word):
            raise ValueError("word must contain at least one letter")
        if max_wrong < 1:
            raise ValueError("max_wrong must be at least 1")

        self.word = word
        self.max_wrong = max_wrong
        self.guessed = set()
        self.wrong_letters = []
        self.right_letters = []
        self._status = Status.IN_PROGRESS
        self.hints_used = 0

    # ------------------------------------------------------------------ state

    @property
    def status(self):
        return self._status

    @property
    def is_over(self):
        return self._status is not Status.IN_PROGRESS

    @property
    def wrong_count(self):
        return len(self.wrong_letters)

    @property
    def lives_left(self):
        return max(0, self.max_wrong - self.wrong_count)

    @property
    def masked_word(self):
        """The word with unknown letters replaced by underscores."""
        parts = []
        for ch in self.word:
            if not ch.isalpha():
                parts.append(ch)
            elif ch in self.guessed:
                parts.append(ch)
            else:
                parts.append("_")
        return " ".join(parts)

    @property
    def solved_letters(self):
        return self.word_letters & self.guessed

    @property
    def word_letters(self):
        return {ch for ch in self.word if ch.isalpha()}

    # ----------------------------------------------------------------- moves

    def validate_guess(self, raw):
        """Normalise a guess or raise InvalidGuess with a readable reason."""
        if raw is None:
            raise InvalidGuess("empty guess")
        letter = str(raw).strip().lower()
        if not letter:
            raise InvalidGuess("empty guess")
        if len(letter) != 1:
            raise InvalidGuess("one letter at a time, please")
        if not letter.isalpha():
            raise InvalidGuess("letters only, no numbers or symbols")
        if letter in self.guessed:
            raise InvalidGuess("already guessed '%s'" % letter)
        if self.is_over:
            raise InvalidGuess("the round is already over")
        return letter

    def guess(self, raw):
        """Apply a guess and return a GuessResult. Raises InvalidGuess."""
        letter = self.validate_guess(raw)

        self.guessed.add(letter)
        revealed = letter in self.word_letters

        if revealed:
            self.right_letters.append(letter)
            self.right_letters.sort()
        else:
            self.wrong_letters.append(letter)
            self.wrong_letters.sort()

        self._refresh_status()

        return GuessResult(
            letter=letter,
            correct=revealed,
            status=self._status,
            wrong_count=self.wrong_count,
            masked_word=self.masked_word,
            revealed=revealed,
            finished=self.is_over,
        )

    def apply_hint(self):
        """Spend one life to unlock a hint (costs a wrong guess)."""
        if self.is_over:
            raise InvalidGuess("the round is already over")
        self.hints_used += 1
        # '~' can never be guessed, so it only ever counts as a penalty.
        self.wrong_letters.append("~%d" % self.hints_used)
        self._refresh_status()
        return self.lives_left

    def _refresh_status(self):
        if self.word_letters and self.word_letters <= self.guessed:
            self._status = Status.WON
        elif self.wrong_count >= self.max_wrong:
            self._status = Status.LOST
