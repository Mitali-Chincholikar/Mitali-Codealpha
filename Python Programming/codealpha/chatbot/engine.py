"""The chatbot's brain: matching, replies and fallbacks.

Matching happens in four passes, cheapest first:

1. arithmetic      - "what is 12 * 3"
2. exact phrase    - "how are you"
3. containment     - "hi there, how are you today"
4. fuzzy           - "how r u", typos, "helo"

Anything that survives all four gets a fallback reply. When a Gemini key is
configured the CLI hands those left-overs to the model; the rules always work
on their own.
"""

import random
import re
import string
from dataclasses import dataclass
from datetime import datetime
from difflib import SequenceMatcher

from . import arithmetic
from .intents import FALLBACKS, GREETING_WITH_NAME, INTENTS
from .memory import Memory

FUZZY_CUTOFF = 0.80
MIN_CONTAINMENT_LENGTH = 4

_PUNCTUATION = string.punctuation


def _appears_in(text, pattern):
    """True if pattern appears in text, respecting word boundaries.

    Short patterns ("bye", "hi") would otherwise be skipped by a naive length
    check - or worse, match inside unrelated words.
    """
    if len(pattern) >= MIN_CONTAINMENT_LENGTH:
        return pattern in text
    return re.search(r"\b%s\b" % re.escape(pattern), text) is not None


@dataclass
class Reply:
    text: str
    intent: str = "fallback"
    confidence: float = 0.0
    source: str = "rule"          # rule | arithmetic | fallback | llm
    finished: bool = False


def normalise(text):
    """Lowercase, strip punctuation and squeeze whitespace."""
    text = (text or "").lower()
    text = text.replace("'", "").replace("\u2019", "")
    text = "".join(ch if ch not in _PUNCTUATION else " " for ch in text)
    return " ".join(text.split())


class Chatbot:
    def __init__(self, intents=None, memory=None, rng=None):
        self.intents = tuple(intents or INTENTS)
        self.memory = memory or Memory()
        self.rng = rng or random.Random()
        self._pattern_index = self._build_index()

    # ------------------------------------------------------------------ setup

    def _build_index(self):
        index = {}
        for intent in self.intents:
            for pattern in intent.patterns:
                index.setdefault(normalise(pattern), []).append(intent)
        return index

    # ------------------------------------------------------------------ public

    def reply(self, text):
        """Answer one message. Always returns a Reply, never raises."""
        text = (text or "").strip()
        self.memory.remember_user(text)

        reply = self._compose_reply(text)
        self.memory.remember_bot(reply.text, reply.intent)
        return reply

    def fallback(self, text=None):
        """A polite 'I don't know' - used when the LLM isn't available."""
        return Reply(
            text=self._pick(FALLBACKS, "fallback"),
            intent="fallback",
            confidence=0.0,
            source="fallback",
        )

    # --------------------------------------------------------------- internals

    def _compose_reply(self, text):
        if not text:
            return Reply("Are you still there? Say 'help' to see what I can do.",
                         intent="empty", confidence=1.0)

        # 1. arithmetic
        if arithmetic.looks_like_arithmetic(text):
            try:
                value = arithmetic.calculate(text)
            except arithmetic.UnsafeExpression as exc:
                return Reply("I can't work that one out: %s." % exc,
                             intent="arithmetic", confidence=0.9, source="arithmetic")
            return Reply("%s = %s" % (arithmetic._strip_prefix(text), value),
                         intent="arithmetic", confidence=1.0, source="arithmetic")

        normalised = normalise(text)

        # 2-4. rules
        intent, confidence = self._match(normalised)

        # Learning a name is a side effect, not an intent of its own.
        introduced = self.memory.capture_name(text)

        if intent is None:
            if introduced:
                return Reply(
                    "Nice to meet you, %s! What would you like to talk about?"
                    % self.memory.user_name,
                    intent="introduction", confidence=1.0,
                )
            return self.fallback(text)

        return self._render(intent, confidence, introduced)

    def _render(self, intent, confidence, introduced=False):
        if intent.name == "time":
            return Reply(datetime.now().strftime("It's %I:%M %p right now."),
                         intent=intent.name, confidence=confidence)
        if intent.name == "date":
            return Reply(datetime.now().strftime("Today is %d %B %Y."),
                         intent=intent.name, confidence=confidence)

        if intent.name == "greeting" and self.memory.user_name and not introduced:
            text = self._pick(GREETING_WITH_NAME, intent.name) % self.memory.user_name
        else:
            text = self._pick(intent.responses, intent.name)

        return Reply(
            text=text,
            intent=intent.name,
            confidence=confidence,
            finished=intent.name == "goodbye",
        )

    def _pick(self, options, intent_name):
        """Choose a reply, preferring one that wasn't just used."""
        options = tuple(options)
        if len(options) == 1:
            return options[0]
        last = self.memory.last_response(intent_name)
        fresh = [o for o in options if o != last] or list(options)
        return self.rng.choice(fresh)

    def _match(self, normalised):
        """Return (intent, confidence) for a normalised message."""
        if not normalised:
            return None, 0.0

        # exact phrase
        exact = self._pattern_index.get(normalised)
        if exact:
            intent = max(exact, key=lambda i: i.priority)
            return intent, 1.0

        best_intent, best_score = None, 0.0

        # containment
        for pattern, intents in self._pattern_index.items():
            if not _appears_in(normalised, pattern):
                continue
            for intent in intents:
                if intent.exact_only:
                    continue
                score = 0.9 + min(len(pattern), 40) / 1000.0
                if self._better(intent, score, best_intent, best_score):
                    best_intent, best_score = intent, score

        if best_intent is not None:
            return best_intent, round(best_score, 3)

        # fuzzy
        for pattern, intents in self._pattern_index.items():
            ratio = SequenceMatcher(None, normalised, pattern).ratio()
            if ratio < FUZZY_CUTOFF:
                continue
            for intent in intents:
                if intent.exact_only:
                    continue
                if self._better(intent, ratio, best_intent, best_score):
                    best_intent, best_score = intent, ratio

        return (best_intent, round(best_score, 3)) if best_intent else (None, 0.0)

    @staticmethod
    def _better(intent, score, best_intent, best_score):
        if best_intent is None:
            return True
        if intent.priority != best_intent.priority:
            return intent.priority > best_intent.priority
        return score > best_score
