"""Conversation memory.

Gives the bot a little continuity: it remembers your name, avoids repeating
the same joke twice in a row, and can hand back a transcript at the end.
"""

import re
from dataclasses import dataclass, field

NAME_PATTERNS = (
    re.compile(r"\bmy name is\s+([A-Za-z][A-Za-z'\-]{1,24})", re.IGNORECASE),
    re.compile(r"\bcall me\s+([A-Za-z][A-Za-z'\-]{1,24})", re.IGNORECASE),
    re.compile(r"\bi am\s+([A-Za-z][A-Za-z'\-]{1,24})\b", re.IGNORECASE),
    re.compile(r"\bi'm\s+([A-Za-z][A-Za-z'\-]{1,24})\b", re.IGNORECASE),
)

# "I am fine" is a mood, not a name.
NOT_NAMES = {
    "fine", "good", "great", "ok", "okay", "sad", "tired", "bad", "happy",
    "bored", "busy", "stressed", "upset", "here", "back", "sorry", "not",
    "very", "so", "really", "just", "a", "an", "the", "doing", "feeling",
}


@dataclass
class Turn:
    speaker: str        # "user" or "bot"
    text: str
    intent: str = ""


@dataclass
class Memory:
    user_name: str = None
    turns: list = field(default_factory=list)
    facts: dict = field(default_factory=dict)
    _last_response: dict = field(default_factory=dict)

    # ------------------------------------------------------------------ names

    def capture_name(self, text):
        """Return a name if the user introduced themselves, else None."""
        for pattern in NAME_PATTERNS:
            match = pattern.search(text or "")
            if not match:
                continue
            candidate = match.group(1).strip().strip(".!?,")
            if candidate.lower() in NOT_NAMES:
                continue
            if len(candidate) < 2:
                continue
            self.user_name = candidate.capitalize()
            return self.user_name
        return None

    @property
    def address(self):
        """How to address the user, safely."""
        return self.user_name or "friend"

    # ------------------------------------------------------------------ turns

    def add(self, speaker, text, intent=""):
        self.turns.append(Turn(speaker, text, intent))
        return self.turns[-1]

    def remember_user(self, text):
        return self.add("user", text)

    def remember_bot(self, text, intent=""):
        self._last_response[intent] = text
        return self.add("bot", text, intent)

    def last_response(self, intent):
        return self._last_response.get(intent)

    @property
    def turn_count(self):
        return len(self.turns)

    def transcript(self):
        """Readable conversation log."""
        lines = []
        for turn in self.turns:
            who = (self.user_name or "You") if turn.speaker == "user" else "Bot"
            lines.append("%s: %s" % (who, turn.text))
        return "\n".join(lines)

    def to_dict(self):
        return {
            "user_name": self.user_name,
            "turns": [{"speaker": t.speaker, "text": t.text, "intent": t.intent}
                      for t in self.turns],
            "facts": self.facts,
        }
