"""Tests for the word bank, gallows art, stats file and hint client."""

import json

import pytest

from codealpha.hangman import art, words
from codealpha.hangman.hints import DefinitionClient
from codealpha.hangman.stats import Stats


# ---------------------------------------------------------------- word bank

def test_bank_is_large_enough_to_not_repeat_immediately():
    assert len(words.WORDS) >= 5   # the PDF's minimum


def test_every_word_is_well_formed():
    for word in words.WORDS:
        assert word.text and word.text == word.text.lower().strip()
        assert word.hint, "%s has no hint" % word.text
        assert word.category
        assert word.difficulty in words.DIFFICULTIES


def test_word_texts_are_unique():
    texts = [w.text for w in words.WORDS]
    assert len(texts) == len(set(texts))


@pytest.mark.parametrize("level", words.DIFFICULTIES)
def test_pick_word_respects_difficulty(level):
    for _ in range(25):
        assert words.pick_word(level).difficulty == level


def test_mixed_can_return_any_difficulty():
    picked = {words.pick_word("mixed").difficulty for _ in range(200)}
    assert picked == set(words.DIFFICULTIES)


def test_unknown_difficulty_is_rejected():
    with pytest.raises(ValueError):
        words.pick_word("impossible")


def test_letters_property_ignores_non_alpha():
    word = words.Word("ice-cream", "food", "hint", words.EASY)
    assert word.letters == set("icecream")


# ------------------------------------------------------------------- art

def test_art_is_monotonic():
    stages = [art.stage_for(n, 6) for n in range(7)]
    assert stages == sorted(stages)
    assert stages[0] == 0
    assert stages[-1] == art.MAX_STAGE


def test_art_handles_fewer_lives():
    assert art.stage_for(0, 3) == 0
    assert art.stage_for(3, 3) == art.MAX_STAGE


def test_art_render_returns_string():
    assert "O" in art.render(1, 6)


# ------------------------------------------------------------------- stats

def test_stats_record_wins_and_streaks():
    stats = Stats()
    stats.record(True, "easy", 2)
    stats.record(True, "easy", 1)
    stats.record(False, "hard", 6)

    assert (stats.games, stats.wins, stats.losses) == (3, 2, 1)
    assert stats.best_streak == 2
    assert stats.current_streak == 0        # the loss reset it
    assert stats.total_wrong_guesses == 9


def test_win_rate_is_zero_with_no_games():
    assert Stats().win_rate == 0.0


def test_stats_round_trip(tmp_path):
    path = tmp_path / "stats.json"
    stats = Stats().record(True, "medium", 3)
    stats.save(path)

    loaded = Stats.load(path)
    assert loaded.games == 1
    assert loaded.wins == 1
    assert loaded.per_difficulty["medium"] == {"games": 1, "wins": 1}


def test_missing_file_gives_empty_stats(tmp_path):
    assert Stats.load(tmp_path / "nope.json").games == 0


def test_corrupt_file_gives_empty_stats(tmp_path):
    path = tmp_path / "broken.json"
    path.write_text("{not json", encoding="utf-8")
    assert Stats.load(path).games == 0


def test_unknown_keys_are_ignored(tmp_path):
    path = tmp_path / "stats.json"
    path.write_text(json.dumps({"games": 4, "unexpected": "junk"}), encoding="utf-8")
    loaded = Stats.load(path)
    assert loaded.games == 4
    assert not hasattr(loaded, "unexpected")


def test_save_leaves_no_temp_file(tmp_path):
    path = tmp_path / "stats.json"
    Stats().record(True).save(path)
    assert path.exists()
    assert not (tmp_path / "stats.json.tmp").exists()


def test_reset_clears_everything():
    stats = Stats().record(True).record(False)
    stats.reset()
    assert stats.games == 0 and stats.best_streak == 0


# ------------------------------------------------------------ hint client

PAYLOAD = [{
    "word": "python",
    "meanings": [{
        "partOfSpeech": "noun",
        "definitions": [{"definition": "A constricting snake of the family Pythonidae."}],
    }],
}]


def make_client(tmp_path, payload=PAYLOAD, calls=None):
    def opener(url, timeout):
        if calls is not None:
            calls.append(url)
        if isinstance(payload, Exception):
            raise payload
        return payload

    return DefinitionClient(opener=opener, cache_path=tmp_path / "cache.json")


def test_lookup_extracts_definition(tmp_path):
    client = make_client(tmp_path)
    assert client.lookup("python").startswith("A constricting snake")


def test_lookup_is_cached_after_first_call(tmp_path):
    calls = []
    client = make_client(tmp_path, calls=calls)
    client.lookup("python")
    client.lookup("python")
    assert len(calls) == 1


def test_cache_survives_a_new_client(tmp_path):
    calls = []
    cache = tmp_path / "cache.json"
    DefinitionClient(opener=lambda u, t: calls.append(u) or PAYLOAD,
                     cache_path=cache).lookup("python")

    def exploding(url, timeout):
        raise AssertionError("should have read from cache")

    fresh = DefinitionClient(opener=exploding, cache_path=cache)
    assert fresh.lookup("python").startswith("A constricting")


def test_network_failure_returns_none(tmp_path):
    client = make_client(tmp_path, payload=OSError("no internet"))
    assert client.lookup("python") is None
    assert client.last_error


def test_missing_word_returns_none(tmp_path):
    client = make_client(tmp_path, payload={"title": "No Definitions Found"})
    assert client.lookup("asdkjhasd") is None


def test_empty_payload_returns_none(tmp_path):
    assert make_client(tmp_path, payload=[]).lookup("x") is None


def test_long_definition_is_truncated(tmp_path):
    long_text = "word " * 100
    payload = [{"meanings": [{"definitions": [{"definition": long_text}]}]}]
    result = make_client(tmp_path, payload=payload).lookup("long")
    assert result.endswith("...")
    assert len(result) <= 164


def test_empty_word_returns_none(tmp_path):
    assert make_client(tmp_path).lookup("") is None
