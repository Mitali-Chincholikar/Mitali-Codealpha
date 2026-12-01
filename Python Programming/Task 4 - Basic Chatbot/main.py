"""Launcher for Task 4 - Basic Chatbot.

    python3 main.py
    python3 main.py --name Mitali --explain
    python3 main.py --no-llm          # rules only, no API calls
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from codealpha.chatbot.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
