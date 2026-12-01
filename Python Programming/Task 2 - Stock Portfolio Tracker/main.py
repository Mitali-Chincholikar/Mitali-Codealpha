"""Launcher for Task 2 - Stock Portfolio Tracker.

    python3 main.py                      # interactive, live prices when possible
    python3 main.py --offline --demo     # no network, sample holdings
    python3 main.py --add "AAPL 10" --export holdings.csv
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from codealpha.portfolio.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
