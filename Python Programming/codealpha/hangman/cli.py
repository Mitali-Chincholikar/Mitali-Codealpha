"""Command line front-end for the Hangman game.

All the decisions live in engine.py; this module only does input, output and
the round loop.
"""

import argparse
import sys

from ..ui import make_ui
from . import art, words
from .engine import HangmanGame, InvalidGuess, Status
from .hints import DefinitionClient
from .stats import Stats


def build_parser():
    parser = argparse.ArgumentParser(
        prog="hangman",
        description="Hangman - CodeAlpha Python Task 1.",
        epilog="Guess one letter at a time. Type 'hint' to spend a life on a "
               "clue, or 'quit' to stop.",
    )
    parser.add_argument(
        "-d", "--difficulty", default="mixed",
        choices=list(words.DIFFICULTIES) + ["mixed"],
        help="word difficulty (default: mixed)",
    )
    parser.add_argument(
        "-m", "--max-wrong", type=int, default=6,
        help="wrong guesses allowed before losing (default: 6)",
    )
    parser.add_argument(
        "--offline", action="store_true",
        help="never call the dictionary API; use bundled hints only",
    )
    parser.add_argument(
        "--no-color", action="store_true",
        help="plain text output, no colour or boxes",
    )
    parser.add_argument(
        "--stats", action="store_true", help="show your record and exit",
    )
    parser.add_argument(
        "--reset-stats", action="store_true", help="wipe your saved record",
    )
    parser.add_argument(
        "--no-save", action="store_true",
        help="play without reading or writing the stats file",
    )
    return parser


def show_stats(ui, stats):
    if not stats.games:
        ui.info("No games recorded yet. Play a round first.")
        return
    rows = [
        ("Games played", stats.games),
        ("Wins", stats.wins),
        ("Losses", stats.losses),
        ("Win rate", "%.0f%%" % stats.win_rate),
        ("Current streak", stats.current_streak),
        ("Best streak", stats.best_streak),
    ]
    for difficulty, entry in sorted(stats.per_difficulty.items()):
        rows.append(("%s record" % difficulty,
                     "%d/%d won" % (entry.get("wins", 0), entry.get("games", 0))))
    ui.table(["Stat", "Value"], rows, title="Hangman record")


def show_board(ui, game, word):
    ui.blank()
    ui.info(art.render(game.wrong_count, game.max_wrong))
    ui.blank()
    ui.table(
        ["Word", "Lives", "Category", "Misses"],
        [(
            game.masked_word,
            "%d/%d" % (game.lives_left, game.max_wrong),
            word.category,
            " ".join(l for l in game.wrong_letters if not l.startswith("~")) or "-",
        )],
    )


def get_hint_text(word, client, offline):
    """Online definition if we can get one, otherwise the bundled hint."""
    if not offline:
        definition = client.lookup(word.text)
        if definition:
            return definition
    return word.hint


def play_round(ui, args, definition_client):
    word = words.pick_word(args.difficulty)
    game = HangmanGame(word.text, max_wrong=args.max_wrong)
    hint_used = False

    while not game.is_over:
        show_board(ui, game, word)
        raw = ui.ask("Guess a letter (or 'hint' / 'quit')")
        if raw is None:          # EOF / Ctrl-C: treat as a clean quit
            return None, game, word
        command = raw.strip().lower()

        if command in ("quit", "exit", "q"):
            return None, game, word
        if command in ("hint", "?"):
            if hint_used:
                ui.warn("You've already used the hint for this word.")
                continue
            hint_used = True
            ui.info("Hint: " + get_hint_text(word, definition_client, args.offline))
            remaining = game.apply_hint()
            ui.warn("Using a hint costs a life. %d left." % remaining)
            continue

        try:
            result = game.guess(raw)
        except InvalidGuess as exc:
            ui.warn(str(exc))
            continue

        if result.correct:
            ui.success("'%s' is in the word." % result.letter)
        else:
            ui.error("No '%s'. %d %s left."
                     % (result.letter, game.lives_left,
                        "life" if game.lives_left == 1 else "lives"))

    show_board(ui, game, word)
    if game.status is Status.WON:
        ui.success("Solved it: '%s'" % word.text)
    else:
        ui.error("Out of lives. The word was '%s'." % word.text)
    return game.status, game, word


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.max_wrong < 1:
        parser.error("--max-wrong must be at least 1")

    ui = make_ui(use_rich=not args.no_color)
    stats = Stats() if args.no_save else Stats.load()

    if args.reset_stats:
        stats.reset()
        if not args.no_save:
            stats.save()
        ui.success("Record cleared.")
        return 0

    if args.stats:
        ui.title("HANGMAN", "Your record")
        show_stats(ui, stats)
        return 0

    ui.title("HANGMAN", "CodeAlpha Python Task 1 - %s difficulty" % args.difficulty)
    definition_client = DefinitionClient()

    played = won = 0

    while True:
        status, game, word = play_round(ui, args, definition_client)

        if status is None:
            ui.info("Stopped early. The word was '%s'." % word.text)
            break

        played += 1
        if status is Status.WON:
            won += 1

        if not args.no_save:
            stats.record(status is Status.WON, args.difficulty, game.wrong_count)
            try:
                stats.save()
            except OSError as exc:
                ui.warn("Couldn't save your stats: %s" % exc)

        again = ui.ask("Play again? (y/n)", default="y")
        if again is None or again.lower() not in ("y", "yes"):
            break

    if played:
        ui.blank()
        ui.info("This session: %d %s, %d won."
                % (played, "round" if played == 1 else "rounds", won))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
