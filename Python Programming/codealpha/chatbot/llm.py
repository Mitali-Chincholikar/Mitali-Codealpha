"""Optional Gemini backend for the chatbot.

Gemini's free tier needs an API key but no payment method. The key is read from
GEMINI_API_KEY (environment or a git-ignored .env) and is never written to the
repository or logged.

The rules in engine.py always work on their own - this is only used for
messages the rules couldn't match, and every failure path returns None so the
chat keeps working.
"""

import json
import urllib.error
import urllib.request

from .. import config

API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_MODEL = "gemini-2.0-flash"
DEFAULT_TIMEOUT = 20.0

SYSTEM_PROMPT = (
    "You are a concise, friendly assistant inside a student's Python "
    "internship chatbot demo. Answer in at most three short sentences. "
    "If you don't know, say so plainly."
)


class GeminiUnavailable(RuntimeError):
    """Raised when the client is used without a configured key."""


def _default_transport(url, payload, timeout):
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8", errors="ignore"))


class GeminiClient:
    def __init__(self, api_key=None, model=DEFAULT_MODEL, transport=None,
                 timeout=DEFAULT_TIMEOUT):
        self.api_key = api_key or config.get_env("GEMINI_API_KEY")
        self.model = model or DEFAULT_MODEL
        self.timeout = timeout
        self._transport = transport or _default_transport
        self.last_error = None

    @property
    def available(self):
        return bool(self.api_key)

    def reply(self, message, history=None):
        """Ask Gemini for a reply. Returns None on any failure."""
        if not self.available:
            self.last_error = "no GEMINI_API_KEY configured"
            return None

        parts = [SYSTEM_PROMPT, ""]
        for turn in (history or [])[-6:]:
            speaker = "User" if turn.speaker == "user" else "Assistant"
            parts.append("%s: %s" % (speaker, turn.text))
        parts.append("User: %s" % message)
        parts.append("Assistant:")

        payload = {
            "contents": [{"parts": [{"text": "\n".join(parts)}]}],
            "generationConfig": {"maxOutputTokens": 160, "temperature": 0.7},
        }
        url = "%s/%s:generateContent?key=%s" % (API_BASE, self.model, self.api_key)

        try:
            data = self._transport(url, payload, self.timeout)
        except urllib.error.HTTPError as exc:
            self.last_error = "HTTP %s" % exc.code
            return None
        except (urllib.error.URLError, OSError, ValueError) as exc:
            self.last_error = str(exc)
            return None

        text = self._extract(data)
        if text is None:
            self.last_error = "unexpected response shape"
        return text

    @staticmethod
    def _extract(data):
        try:
            candidates = data["candidates"]
            parts = candidates[0]["content"]["parts"]
            text = " ".join(p.get("text", "") for p in parts).strip()
        except (KeyError, IndexError, TypeError):
            return None
        return text or None
