"""The gallows drawings.

Kept apart from the game rules so the art can change without touching logic,
and so tests don't depend on how many lines of ASCII there are.
"""

GALLOWS = (
    (
        "  +---+",
        "  |   |",
        "      |",
        "      |",
        "      |",
        "      |",
        "=========",
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        "      |",
        "      |",
        "      |",
        "=========",
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        "  |   |",
        "      |",
        "      |",
        "=========",
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        " /|   |",
        "      |",
        "      |",
        "=========",
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        " /|\\  |",
        "      |",
        "      |",
        "=========",
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        " /|\\  |",
        " /    |",
        "      |",
        "=========",
    ),
    (
        "  +---+",
        "  |   |",
        "  O   |",
        " /|\\  |",
        " / \\  |",
        "      |",
        "=========",
    ),
)

MAX_STAGE = len(GALLOWS) - 1


def stage_for(wrong_count, max_wrong=6):
    """Map wrong guesses onto a drawing index.

    The number of stages never changes with max_wrong; a 9-life game just
    spends longer on the earlier frames.
    """
    if max_wrong <= 0:
        return 0
    if wrong_count >= max_wrong:
        return MAX_STAGE
    # Scale proportionally so fewer/more lives still uses the full range.
    return min(MAX_STAGE, int(round(wrong_count / max_wrong * MAX_STAGE)))


def render(wrong_count, max_wrong=6):
    """Return the drawing as a single string ready to print."""
    return "\n".join(GALLOWS[stage_for(wrong_count, max_wrong)])
