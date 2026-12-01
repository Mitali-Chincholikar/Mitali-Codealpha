"""Tests for the automation scripts: file moves, email extraction, fetching."""

import json
import urllib.error

import pytest

from codealpha.automation.cli import main
from codealpha.automation.emails import extract_emails, scan_file, write_emails
from codealpha.automation.fileops import (
    MoveResult,
    find_images,
    human_size,
    move_images,
    plan_moves,
)
from codealpha.automation.web import (
    RobotsDenied,
    TitleClient,
    TitleResult,
    extract_title,
)


# ------------------------------------------------------------------- file ops

@pytest.fixture
def photo_dir(tmp_path):
    (tmp_path / "a.jpg").write_bytes(b"x" * 10)
    (tmp_path / "b.JPG").write_bytes(b"x" * 20)
    (tmp_path / "c.jpeg").write_bytes(b"x")
    (tmp_path / "notes.txt").write_text("keep me")
    (tmp_path / "d.png").write_bytes(b"x")
    sub = tmp_path / "sub"
    sub.mkdir()
    (sub / "deep.jpg").write_bytes(b"x")
    return tmp_path


def test_find_images_is_case_insensitive(photo_dir):
    names = [p.name for p in find_images(photo_dir)]
    assert names == ["a.jpg", "b.JPG", "c.jpeg"]


def test_find_images_ignores_other_files(photo_dir):
    assert "notes.txt" not in [p.name for p in find_images(photo_dir)]
    assert "d.png" not in [p.name for p in find_images(photo_dir)]


def test_find_images_recursive(photo_dir):
    names = [p.name for p in find_images(photo_dir, recursive=True)]
    assert "deep.jpg" in names


def test_find_images_rejects_missing_folder(tmp_path):
    with pytest.raises(NotADirectoryError):
        find_images(tmp_path / "nope")


def test_plan_moves_resolves_disk_collisions(photo_dir):
    dest = photo_dir / "out"
    dest.mkdir()
    (dest / "a.jpg").write_bytes(b"existing")

    src = photo_dir / "a.jpg"
    plan = plan_moves([src], dest)
    assert plan[0][1].name == "a_1.jpg"


def test_plan_moves_resolves_collisions_within_one_run(photo_dir):
    other = photo_dir / "other"
    other.mkdir()
    (other / "a.jpg").write_bytes(b"duplicate name")
    dest = photo_dir / "out"

    plan = plan_moves([photo_dir / "a.jpg", other / "a.jpg"], dest)
    destinations = [str(dst) for _, dst in plan]
    assert len(set(destinations)) == 2          # no two files share a target


def test_move_images_moves_everything(photo_dir):
    result = move_images(photo_dir)
    assert result.moved_count == 3
    assert (photo_dir / "jpgs_only" / "a.jpg").exists()
    assert not (photo_dir / "a.jpg").exists()


def test_move_images_leaves_originals_in_a_dry_run(photo_dir):
    result = move_images(photo_dir, dry_run=True)
    assert result.dry_run is True
    assert result.moved_count == 3
    assert (photo_dir / "a.jpg").exists()
    assert not (photo_dir / "jpgs_only").exists()


def test_move_images_is_idempotent(photo_dir):
    move_images(photo_dir)
    second = move_images(photo_dir)
    assert second.moved_count == 0


def test_move_images_handles_empty_folder(tmp_path):
    result = move_images(tmp_path)
    assert result.moved_count == 0
    assert result.skipped_count == 0


def test_move_result_counts():
    result = MoveResult()
    result.moved.append(("a", "b"))
    result.skipped.append(("c", "reason"))
    assert (result.moved_count, result.skipped_count) == (1, 1)


@pytest.mark.parametrize("size,expected", [
    (512, "512 B"), (2048, "2.0 KB"), (5 * 1024 * 1024, "5.0 MB"),
])
def test_human_size(size, expected):
    assert human_size(size) == expected


# --------------------------------------------------------------------- emails

def test_extracts_simple_addresses():
    text = "mail a@b.com or c.d@example.org today"
    assert extract_emails(text) == ["a@b.com", "c.d@example.org"]


def test_deduplicates_and_lowercases():
    text = "A@B.com a@b.com A@B.COM"
    assert extract_emails(text) == ["a@b.com"]


def test_strips_trailing_punctuation():
    assert extract_emails("write to me@site.com.") == ["me@site.com"]


def test_plus_and_underscore_local_parts():
    assert extract_emails("first_last+tag@sub.domain.co.in") == \
        ["first_last+tag@sub.domain.co.in"]


@pytest.mark.parametrize("text", ["", "no addresses here", "@nope.com", "a@b"])
def test_no_false_positives(text):
    assert extract_emails(text) == []


def test_rejects_filename_lookalikes():
    assert extract_emails("logo@2x.png") == []


def test_rejects_double_dots():
    assert extract_emails("bad..address@example.com") == []


def test_scan_file_reads_utf8(tmp_path):
    path = tmp_path / "notes.txt"
    path.write_text("hello x@y.com", encoding="utf-8")
    assert scan_file(path) == ["x@y.com"]


def test_scan_file_survives_latin1(tmp_path):
    path = tmp_path / "odd.txt"
    path.write_bytes("caf\u00e9 x@y.com".encode("latin-1"))
    assert scan_file(path) == ["x@y.com"]


def test_write_emails_one_per_line(tmp_path):
    out = write_emails(tmp_path / "o.txt", ["a@b.com", "c@d.com"])
    assert out.read_text() == "a@b.com\nc@d.com\n"


def test_write_emails_empty_list(tmp_path):
    out = write_emails(tmp_path / "o.txt", [])
    assert out.read_text() == ""


# ------------------------------------------------------------------------ web

@pytest.mark.parametrize("html_text,expected", [
    ("<html><title>Hello</title></html>", "Hello"),
    ("<title>\n  spaced   out\n</title>", "spaced out"),
    ("<title>Tom &amp; Jerry</title>", "Tom & Jerry"),
    ("<TITLE>Upper</TITLE>", "Upper"),
    ("<html><body>none</body></html>", None),
    ("", None),
    ("<title></title>", None),
])
def test_extract_title(html_text, expected):
    assert extract_title(html_text) == expected


def make_client(**kwargs):
    kwargs.setdefault("respect_robots", False)
    kwargs.setdefault("sleep", lambda s: None)
    kwargs.setdefault("cache_path", None)
    return TitleClient(**kwargs)


def test_title_is_fetched(tmp_path):
    client = make_client(fetch=lambda url, t: "<title>Example</title>",
                         cache_path=tmp_path / "c.json")
    result = client.title("https://example.com")
    assert result.ok
    assert result.title == "Example"
    assert result.from_cache is False


def test_url_without_scheme_is_upgraded(tmp_path):
    seen = {}

    def fetch(url, timeout):
        seen["url"] = url
        return "<title>ok</title>"

    make_client(fetch=fetch, cache_path=tmp_path / "c.json").title("example.com")
    assert seen["url"].startswith("https://")


def test_second_fetch_comes_from_cache(tmp_path):
    calls = []

    def fetch(url, timeout):
        calls.append(url)
        return "<title>Cached</title>"

    client = make_client(fetch=fetch, cache_path=tmp_path / "c.json")
    client.title("https://example.com")
    second = client.title("https://example.com")
    assert len(calls) == 1
    assert second.from_cache is True


def test_retries_then_succeeds(tmp_path):
    attempts = {"n": 0}

    def flaky(url, timeout):
        attempts["n"] += 1
        if attempts["n"] < 3:
            raise OSError("temporary failure")
        return "<title>Third time lucky</title>"

    result = make_client(fetch=flaky, cache_path=tmp_path / "c.json").title("https://x.com")
    assert result.title == "Third time lucky"
    assert attempts["n"] == 3


def test_gives_up_after_retries(tmp_path):
    attempts = {"n": 0}

    def always_fails(url, timeout):
        attempts["n"] += 1
        raise OSError("down")

    result = make_client(fetch=always_fails, retries=3,
                         cache_path=tmp_path / "c.json").title("https://x.com")
    assert result.ok is False
    assert "down" in result.error
    assert attempts["n"] == 3


def test_client_errors_are_not_retried(tmp_path):
    attempts = {"n": 0}

    def not_found(url, timeout):
        attempts["n"] += 1
        raise urllib.error.HTTPError(url, 404, "Not Found", {}, None)

    result = make_client(fetch=not_found, cache_path=tmp_path / "c.json").title("https://x.com")
    assert attempts["n"] == 1        # no point retrying a 404
    assert "404" in result.error


def test_backoff_between_attempts(tmp_path):
    waits = []

    def fails(url, timeout):
        raise OSError("down")

    make_client(fetch=fails, retries=3, sleep=waits.append,
                cache_path=tmp_path / "c.json").title("https://x.com")
    assert waits == [0.5, 1.0]       # exponential, and not after the last try


def test_page_without_title_reports_error(tmp_path):
    client = make_client(fetch=lambda u, t: "<html>no title</html>",
                         cache_path=tmp_path / "c.json")
    result = client.title("https://x.com")
    assert result.ok is False
    assert "title" in result.error


def test_robots_denial_is_reported(tmp_path):
    client = make_client(fetch=lambda u, t: "<title>x</title>",
                         cache_path=tmp_path / "c.json")
    client._check_robots = lambda url: (_ for _ in ()).throw(RobotsDenied(url))

    result = client.title("https://x.com")
    assert result.ok is False
    assert "robots" in result.error.lower()


def test_empty_url_returns_error_result(tmp_path):
    result = make_client(cache_path=tmp_path / "c.json").title("")
    assert result.ok is False
    assert result.error


def test_titles_batch(tmp_path):
    def fetch(url, timeout):
        return "<title>%s</title>" % url.rsplit("/", 1)[-1]

    client = make_client(fetch=fetch, cache_path=tmp_path / "c.json")
    results = client.titles(["https://a.com/one", "https://a.com/two"])
    assert [r.title for r in results] == ["one", "two"]


def test_title_result_ok_property():
    assert TitleResult("u", title="t").ok
    assert not TitleResult("u", error="e").ok


# ------------------------------------------------------------------------ CLI

def test_cli_jpgs_moves_files(photo_dir, capsys):
    assert main(["jpgs", str(photo_dir)]) == 0
    assert (photo_dir / "jpgs_only" / "a.jpg").exists()


def test_cli_jpgs_missing_folder(capsys):
    assert main(["jpgs", "/definitely/not/here"]) == 2


def test_cli_emails_writes_output(tmp_path, capsys):
    src = tmp_path / "in.txt"
    src.write_text("contact me at me@here.com", encoding="utf-8")

    assert main(["emails", str(src)]) == 0
    assert (tmp_path / "emails_found.txt").read_text().strip() == "me@here.com"


def test_cli_emails_json(tmp_path, capsys):
    src = tmp_path / "in.txt"
    src.write_text("a@b.com", encoding="utf-8")
    assert main(["emails", str(src), "--json"]) == 0
    assert (tmp_path / "emails_found.json").exists()


def test_cli_emails_missing_file(capsys):
    assert main(["emails", "/nope/missing.txt"]) == 2


def test_cli_titles_reports_total_failure(tmp_path, capsys, monkeypatch):
    """Every fetch failing must exit 1 with a message, not raise.

    The client is stubbed rather than pointing at a real site: asserting
    "this fails because there's no network" made the test depend on the
    machine it ran on - which is exactly how it broke in CI the first time.
    """
    class AlwaysFails:
        def __init__(self, **kwargs):
            pass

        def titles(self, urls, use_cache=True):
            return [TitleResult(u, error="simulated network failure") for u in urls]

    monkeypatch.setattr("codealpha.automation.cli.TitleClient", AlwaysFails)

    code = main(["titles", "https://example.com", "-o", str(tmp_path / "t.txt")])
    assert code == 1
    assert not (tmp_path / "t.txt").exists()


def test_cli_titles_saves_results(tmp_path, capsys, monkeypatch):
    """The success path, also without touching the network."""
    class AlwaysWorks:
        def __init__(self, **kwargs):
            pass

        def titles(self, urls, use_cache=True):
            return [TitleResult(u, title="Title for " + u) for u in urls]

    monkeypatch.setattr("codealpha.automation.cli.TitleClient", AlwaysWorks)

    out = tmp_path / "titles.txt"
    code = main(["titles", "https://a.test", "https://b.test", "-o", str(out)])

    assert code == 0
    saved = out.read_text()
    assert "Title for https://a.test" in saved
    assert "Title for https://b.test" in saved


def test_cli_titles_json_output(tmp_path, capsys, monkeypatch):
    class AlwaysWorks:
        def __init__(self, **kwargs):
            pass

        def titles(self, urls, use_cache=True):
            return [TitleResult(u, title="T") for u in urls]

    monkeypatch.setattr("codealpha.automation.cli.TitleClient", AlwaysWorks)

    out = tmp_path / "titles.json"
    assert main(["titles", "https://a.test", "-o", str(out), "--json"]) == 0
    payload = json.loads(out.read_text())
    assert payload[0]["url"] == "https://a.test"


def test_cli_no_command_prints_help(capsys):
    assert main([]) == 0
