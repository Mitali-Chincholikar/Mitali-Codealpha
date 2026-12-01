"""Fetching web pages politely: retries, timeouts, robots.txt and a cache.

Scraping a page once is easy. Doing it repeatedly without hammering the site,
without hanging forever on a dead server, and without ignoring robots.txt is
the part that actually matters.
"""

import hashlib
import json
import time
import urllib.error
import urllib.parse
import urllib.request
import urllib.robotparser
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path

from .. import config

USER_AGENT = "CodeAlpha-intern/2.0 (+automation task; respectful scraper)"
DEFAULT_TIMEOUT = 8.0
DEFAULT_RETRIES = 3
MAX_PAGE_BYTES = 2_000_000        # don't download a 500MB file by accident


class FetchError(Exception):
    """Raised when a page could not be fetched for any reason."""


class RobotsDenied(FetchError):
    """Raised when robots.txt forbids fetching the URL."""


class TitleParser(HTMLParser):
    """Extract the first <title> from HTML, handling entities and spacing."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self._in_title = False
        self._done = False
        self._parts = []

    def handle_starttag(self, tag, attrs):
        if tag.lower() == "title" and not self._done:
            self._in_title = True

    def handle_endtag(self, tag):
        if tag.lower() == "title" and self._in_title:
            self._in_title = False
            self._done = True

    def handle_data(self, data):
        if self._in_title:
            self._parts.append(data)

    @property
    def title(self):
        text = " ".join("".join(self._parts).split())
        return text or None


def extract_title(html_text):
    """Return the page title, or None if there isn't one."""
    if not html_text:
        return None
    parser = TitleParser()
    try:
        parser.feed(html_text)
        parser.close()
    except Exception:
        # A malformed page shouldn't kill the run; keep whatever we got.
        pass
    return parser.title


@dataclass
class TitleResult:
    url: str
    title: str = None
    error: str = None
    from_cache: bool = False
    attempts: int = 0

    @property
    def ok(self):
        return self.title is not None


def _default_fetch(url, timeout):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        raw = response.read(MAX_PAGE_BYTES)
        charset = response.headers.get_content_charset() or "utf-8"
        return raw.decode(charset, errors="ignore")


class TitleClient:
    """Fetches page titles with retries, optional robots.txt and a disk cache."""

    def __init__(self, fetch=None, timeout=DEFAULT_TIMEOUT, retries=DEFAULT_RETRIES,
                 respect_robots=True, cache_path=None, cache_ttl=86400,
                 sleep=time.sleep, clock=time.time):
        self._fetch = fetch or _default_fetch
        self._timeout = timeout
        self._retries = max(1, retries)
        self._respect_robots = respect_robots
        self._sleep = sleep
        self._clock = clock
        self._cache_path = Path(cache_path or (Path(config.cache_dir()) / "page_titles.json"))
        self._cache_ttl = cache_ttl
        self._robots = {}

    # ------------------------------------------------------------------ public

    def title(self, url, use_cache=True):
        """Fetch the title of one URL. Never raises - failures land in .error."""
        try:
            url = self._normalise(url)
        except FetchError as exc:
            return TitleResult(url or "", error=str(exc))

        if use_cache:
            cached = self._cache_get(url)
            if cached is not None:
                return TitleResult(url, title=cached, from_cache=True)

        try:
            self._check_robots(url)
            html_text = self._fetch_with_retries(url)
        except RobotsDenied as exc:
            return TitleResult(url, error="blocked by robots.txt: %s" % exc)
        except FetchError as exc:
            return TitleResult(url, error=str(exc))

        title = extract_title(html_text)
        if title is None:
            return TitleResult(url, error="page has no <title>")

        self._cache_set(url, title)
        return TitleResult(url, title=title)

    def titles(self, urls, use_cache=True):
        return [self.title(url, use_cache=use_cache) for url in urls]

    # ------------------------------------------------------------------ internals

    @staticmethod
    def _normalise(url):
        url = (url or "").strip()
        if not url:
            raise FetchError("empty URL")
        if not url.startswith(("http://", "https://")):
            url = "https://" + url
        return url

    def _fetch_with_retries(self, url):
        last_error = None
        for attempt in range(1, self._retries + 1):
            try:
                return self._fetch(url, self._timeout)
            except urllib.error.HTTPError as exc:
                last_error = "HTTP %s" % exc.code
                if 400 <= exc.code < 500 and exc.code != 429:
                    break           # retrying a 404 just wastes time
            except (urllib.error.URLError, OSError) as exc:
                last_error = str(getattr(exc, "reason", exc))
            except ValueError as exc:
                last_error = str(exc)
                break

            if attempt < self._retries:
                self._sleep(0.5 * (2 ** (attempt - 1)))   # 0.5s, 1s, 2s...
        raise FetchError(last_error or "unknown error")

    def _check_robots(self, url):
        if not self._respect_robots:
            return
        parsed = urllib.parse.urlsplit(url)
        root = "%s://%s" % (parsed.scheme, parsed.netloc)
        if root not in self._robots:
            parser = urllib.robotparser.RobotFileParser()
            parser.set_url(root + "/robots.txt")
            try:
                parser.read()
            except Exception:
                parser.allow_all = True      # missing/broken robots.txt = allowed
            self._robots[root] = parser

        parser = self._robots[root]
        if not parser.can_fetch(USER_AGENT, url):
            raise RobotsDenied(url)

    # ------------------------------------------------------------------- cache

    def _read_cache(self):
        try:
            with open(self._cache_path, encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except (OSError, ValueError):
            return {}

    def _cache_get(self, url):
        entry = self._read_cache().get(self._key(url))
        if not entry:
            return None
        if self._clock() - entry.get("at", 0) > self._cache_ttl:
            return None
        return entry.get("title")

    def _cache_set(self, url, title):
        cache = self._read_cache()
        cache[self._key(url)] = {"title": title, "at": self._clock()}
        try:
            self._cache_path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self._cache_path.with_suffix(".tmp")
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(cache, f, indent=2)
            tmp.replace(self._cache_path)
        except OSError:
            pass

    @staticmethod
    def _key(url):
        return hashlib.sha256(url.encode("utf-8")).hexdigest()[:32]
