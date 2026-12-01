"""Hints from a free, no-key dictionary API.

Uses dictionaryapi.dev, which needs no registration. If the network is down,
rate limited, or the word is missing, every failure path returns None and the
caller falls back to the hint bundled with the word - so a hint is always
available and the game never blocks on an API.
"""

import json
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from .. import config

API_URL = "https://api.dictionaryapi.dev/api/v2/entries/en/%s"
CACHE_FILE = "hangman_definitions.json"
MAX_DEFINITION_CHARS = 160


def _default_opener(url, timeout):
    request = urllib.request.Request(
        url, headers={"User-Agent": "CodeAlpha-intern/2.0 (hangman hint client)"}
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8", errors="ignore"))


class DefinitionClient:
    """Looks up short definitions, caching results on disk."""

    def __init__(self, opener=None, cache_path=None, timeout=5.0):
        self._opener = opener or _default_opener
        self._timeout = timeout
        self._cache_path = Path(cache_path or (Path(config.cache_dir()) / CACHE_FILE))
        self._cache = self._load_cache()
        self.last_error = None

    # ------------------------------------------------------------------ cache

    def _load_cache(self):
        try:
            with open(self._cache_path, encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _save_cache(self):
        try:
            self._cache_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._cache_path.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(self._cache, f, indent=2)
            tmp.replace(self._cache_path)
        except OSError:
            pass  # caching is a bonus, never a hard requirement

    # ----------------------------------------------------------------- lookup

    def lookup(self, word):
        """Return a short definition for word, or None."""
        word = str(word).strip().lower()
        if not word:
            return None

        if word in self._cache:
            return self._cache[word]

        url = API_URL % urllib.parse.quote(word)

        try:
            payload = self._opener(url, self._timeout)
        except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError) as exc:
            self.last_error = str(exc)
            return None
        except Exception as exc:  # a broken transport must never crash the game
            self.last_error = str(exc)
            return None

        definition = self._extract(payload)
        if definition:
            self._cache[word] = definition
            self._save_cache()
        return definition

    @staticmethod
    def _extract(payload):
        """Pull the first usable definition out of the API response."""
        if not isinstance(payload, list) or not payload:
            return None
        for entry in payload:
            for meaning in entry.get("meanings", []) or []:
                for item in meaning.get("definitions", []) or []:
                    text = (item.get("definition") or "").strip()
                    if text:
                        if len(text) > MAX_DEFINITION_CHARS:
                            text = text[:MAX_DEFINITION_CHARS].rsplit(" ", 1)[0] + "..."
                        return text
        return None
