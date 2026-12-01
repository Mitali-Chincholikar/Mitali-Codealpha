"""Launcher for Task 1 - Hangman Game.

Lets you run the game from inside this folder, the way the task description
suggests, without installing anything:

    python3 main.py
    python3 main.py --difficulty hard
    python3 main.py --stats
"""

import sys
from pathlib import Path

# Make the shared ``codealpha`` package importable when this file is run
# directly from the task folder.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from codealpha.hangman.cli import main  # noqa: E402  (path set up above)

if __name__ == "__main__":
    sys.exit(main())
