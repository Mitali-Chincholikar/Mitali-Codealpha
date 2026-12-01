"""Launcher for Task 3 - Task Automation.

    python3 main.py jpgs ~/Downloads --dry-run
    python3 main.py emails sample_data/sample_notes.txt
    python3 main.py titles https://example.com
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from codealpha.automation.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
