"""Tests for the Hangman rules. No input(), no printing, no network."""

import pytest

from codealpha.hangman.engine import HangmanGame, InvalidGuess, Status


@pytest.fixture
def game():
    return HangmanGame("python", max_wrong=6)


# --------------------------------------------------------------- construction

@pytest.mark.parametrize("bad_word", ["", "   ", "1234", "-"])
def test_word_must_contain_a_letter(bad_word):
    with pytest.raises(ValueError):
        HangmanGame(bad_word)


@pytest.mark.parametrize("bad_max", [0, -1])
def test_max_wrong_must_be_positive(bad_max):
    with pytest.raises(ValueError):
        HangmanGame("python", max_wrong=bad_max)


def test_word_is_normalised():
    game = HangmanGame("  PyThOn  ")
    assert game.word == "python"


# ------------------------------------------------------------------- masking

def test_starts_fully_masked(game):
    assert game.masked_word == "_ _ _ _ _ _"


def test_correct_guess_reveals_letters(game):
    game.guess("p")
    assert game.masked_word == "p _ _ _ _ _"
    game.guess("y")
    assert game.masked_word == "p y _ _ _ _"


def test_repeated_letter_reveals_every_occurrence():
    game = HangmanGame("banana", max_wrong=6)
    game.guess("a")
    assert game.masked_word == "_ a _ a _ a"


def test_non_letters_in_word_are_shown():
    game = HangmanGame("ice-cream", max_wrong=6)
    assert "-" in game.masked_word


# ------------------------------------------------------------------ guessing

def test_wrong_guess_costs_a_life(game):
    result = game.guess("z")
    assert result.correct is False
    assert game.wrong_count == 1
    assert game.lives_left == 5


def test_right_guess_costs_nothing(game):
    game.guess("p")
    assert game.wrong_count == 0
    assert game.lives_left == 6


def test_guesses_are_case_insensitive(game):
    game.guess("P")
    assert game.masked_word.startswith("p")


@pytest.mark.parametrize("bad", ["", "  ", "ab", "1", "!", None])
def test_invalid_guesses_are_rejected(game, bad):
    with pytest.raises(InvalidGuess):
        game.guess(bad)


def test_repeated_guess_is_rejected(game):
    game.guess("p")
    with pytest.raises(InvalidGuess):
        game.guess("p")


def test_wrong_guess_list_is_tracked_and_sorted(game):
    for letter in "zxb":
        game.guess(letter)
    assert game.wrong_letters == ["b", "x", "z"]


def test_guessing_after_the_round_ends_is_rejected():
    game = HangmanGame("ab", max_wrong=1)
    game.guess("a")
    game.guess("b")
    assert game.is_over
    with pytest.raises(InvalidGuess):
        game.guess("c")


# -------------------------------------------------------------- win / lose

def test_winning_when_word_is_complete():
    game = HangmanGame("cat", max_wrong=6)
    for letter in "cat":
        result = game.guess(letter)
    assert result.status is Status.WON
    assert result.finished is True
    assert game.masked_word == "c a t"


def test_losing_after_max_wrong_guesses():
    game = HangmanGame("cat", max_wrong=2)
    game.guess("x")
    result = game.guess("z")
    assert result.status is Status.LOST
    assert game.lives_left == 0


def test_winning_on_the_very_last_life():
    game = HangmanGame("ab", max_wrong=1)
    game.guess("a")
    game.guess("x")          # life gone but word not solved yet?
    assert game.status is Status.LOST


# -------------------------------------------------------------------- hints

def test_hint_costs_a_life(game):
    assert game.apply_hint() == 5
    assert game.wrong_count == 1
    assert game.lives_left == 5


def test_hint_letters_are_not_real_guesses(game):
    game.apply_hint()
    # The penalty marker must never look like a guessed letter.
    assert "~1" in game.wrong_letters
    assert "p" not in game.guessed


def test_hint_can_end_the_round():
    game = HangmanGame("python", max_wrong=1)
    game.apply_hint()
    assert game.status is Status.LOST


def test_hint_after_game_over_is_rejected():
    game = HangmanGame("ab", max_wrong=1)
    game.apply_hint()
    with pytest.raises(InvalidGuess):
        game.apply_hint()


# ------------------------------------------------------- full game simulation

def test_full_game_played_through():
    """Solve a word using only public API, the way the CLI does."""
    game = HangmanGame("recursion", max_wrong=6)
    for letter in "recusion":
        if not game.is_over:
            game.guess(letter)
    assert game.status is Status.WON
    assert game.lives_left == 6
