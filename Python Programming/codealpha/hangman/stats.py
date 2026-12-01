"""Persistent play statistics.

Scores are written to a JSON file with an atomic replace, so a crash mid-write
can never leave a half-written file behind. Anything unreadable is treated as
"no stats yet" rather than crashing the game.
"""

import json
import os
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .. import config

STATS_FILENAME = "hangman_stats.json"


def default_path():
    return Path(config.data_dir()) / STATS_FILENAME


@dataclass
class Stats:
    games: int = 0
    wins: int = 0
    losses: int = 0
    current_streak: int = 0
    best_streak: int = 0
    total_wrong_guesses: int = 0
    per_difficulty: dict = field(default_factory=dict)

    @property
    def win_rate(self):
        return (self.wins / self.games * 100.0) if self.games else 0.0

    def record(self, won, difficulty="mixed", wrong_guesses=0):
        self.games += 1
        self.total_wrong_guesses += max(0, int(wrong_guesses))

        if won:
            self.wins += 1
            self.current_streak += 1
            self.best_streak = max(self.best_streak, self.current_streak)
        else:
            self.losses += 1
            self.current_streak = 0

        entry = self.per_difficulty.setdefault(
            difficulty, {"games": 0, "wins": 0}
        )
        entry["games"] += 1
        if won:
            entry["wins"] += 1

        return self

    def reset(self):
        self.games = 0
        self.wins = 0
        self.losses = 0
        self.current_streak = 0
        self.best_streak = 0
        self.total_wrong_guesses = 0
        self.per_difficulty = {}
        return self

    # ------------------------------------------------------------ persistence

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        known = {f for f in cls().to_dict()}
        clean = {k: v for k, v in (data or {}).items() if k in known}
        stats = cls()
        for key, value in clean.items():
            setattr(stats, key, value)
        return stats

    @classmethod
    def load(cls, path=None):
        path = Path(path or default_path())
        try:
            with open(path, encoding="utf-8") as f:
                return cls.from_dict(json.load(f))
        except (OSError, ValueError):
            return cls()

    def save(self, path=None):
        path = Path(path or default_path())
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(path.suffix + ".tmp")
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.to_dict(), f, indent=2)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
        return path
