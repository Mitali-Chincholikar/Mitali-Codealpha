"""Tests for the chatbot: matching, arithmetic, memory and the LLM bridge."""

import json
import urllib.error

import pytest

from codealpha.chatbot import arithmetic
from codealpha.chatbot.engine import Chatbot, Reply, normalise
from codealpha.chatbot.intents import INTENTS
from codealpha.chatbot.llm import GeminiClient
from codealpha.chatbot.memory import Memory


# ----------------------------------------------------------------- normalise

@pytest.mark.parametrize("raw,expected", [
    ("Hello!", "hello"),
    ("  How   Are You?  ", "how are you"),
    ("I'm fine", "im fine"),
    ("bye!!!", "bye"),
    ("", ""),
])
def test_normalise(raw, expected):
    assert normalise(raw) == expected


# ------------------------------------------------------------------- matching

@pytest.fixture
def bot():
    return Chatbot()


@pytest.mark.parametrize("message,intent", [
    ("hello", "greeting"),
    ("Hi!", "greeting"),
    ("namaste", "greeting"),
    ("how are you?", "how_are_you"),
    ("what is your name", "identity"),
    ("help", "capabilities"),
    ("thanks", "thanks"),
    ("bye", "goodbye"),
])
def test_exact_intents(bot, message, intent):
    assert bot.reply(message).intent == intent


@pytest.mark.parametrize("message", [
    "hi there, how are you doing today?",
    "so how are you",
])
def test_containment_matching(bot, message):
    assert bot.reply(message).intent == "how_are_you"


@pytest.mark.parametrize("typo", ["helo", "helllo", "hiii"])
def test_fuzzy_matching(bot, typo):
    reply = bot.reply(typo)
    assert reply.intent == "greeting"
    assert 0.80 <= reply.confidence < 1.0


def test_goodbye_wins_over_everything():
    bot = Chatbot()
    reply = bot.reply("ok thanks, bye")
    assert reply.intent == "goodbye"
    assert reply.finished is True


def test_unknown_message_falls_back(bot):
    reply = bot.reply("explain the binomial theorem to me")
    assert reply.intent == "fallback"
    assert reply.source == "fallback"


def test_empty_message_is_handled(bot):
    reply = bot.reply("")
    assert reply.intent == "empty"


def test_replies_never_raise(bot):
    for message in ["\x00", "🙂", "a" * 500, "???", "   ", "SELECT * FROM x"]:
        assert isinstance(bot.reply(message), Reply)


def test_same_joke_is_not_repeated_immediately():
    bot = Chatbot()
    first = bot.reply("tell me a joke").text
    second = bot.reply("tell me a joke").text
    assert first != second


def test_greeting_uses_the_known_name():
    memory = Memory(user_name="Mitali")
    bot = Chatbot(memory=memory)
    assert "Mitali" in bot.reply("hello").text


# ------------------------------------------------------------------- time/date

def test_time_reply_looks_like_a_time(bot):
    text = bot.reply("what is the time").text
    assert ":" in text and ("AM" in text or "PM" in text)


def test_date_reply_contains_a_year(bot):
    assert "20" in bot.reply("what is the date").text


# ----------------------------------------------------------------- arithmetic

@pytest.mark.parametrize("expression,expected", [
    ("1 + 1", "2"),
    ("12 * (3 + 4)", "84"),
    ("10 / 4", "2.5"),
    ("2 ** 10", "1024"),
    ("7 % 3", "1"),
    ("-5 + 2", "-3"),
    ("0.1 + 0.2", "0.3"),
])
def test_calculate(expression, expected):
    assert arithmetic.calculate(expression) == expected


@pytest.mark.parametrize("expression", [
    "1 / 0",
    "2 ** 5000",
    "__import__('os').system('ls')",
    "9" * 200 + " + 1",
    "abc + 1",
])
def test_unsafe_or_invalid_expressions_are_rejected(expression):
    with pytest.raises(arithmetic.UnsafeExpression):
        arithmetic.calculate(expression)


@pytest.mark.parametrize("text", [
    "what is 2+2", "calculate 10*5", "7 - 3",
])
def test_looks_like_arithmetic_positive(text):
    assert arithmetic.looks_like_arithmetic(text) is True


@pytest.mark.parametrize("text", [
    "", "hello", "what is python", "2", "how are you",
])
def test_looks_like_arithmetic_negative(text):
    assert arithmetic.looks_like_arithmetic(text) is False


def test_engine_answers_arithmetic(bot):
    reply = bot.reply("what is 12 * (3 + 4)")
    assert reply.source == "arithmetic"
    assert reply.text.endswith("= 84")
    assert reply.intent == "arithmetic"


def test_engine_rejects_code_as_arithmetic(bot):
    reply = bot.reply("what is 2 / 0")
    assert reply.source in ("arithmetic", "fallback")
    assert "can't" in reply.text.lower() or "understand" in reply.text.lower()


# --------------------------------------------------------------------- memory

def test_capture_name_patterns():
    for text, expected in [
        ("my name is rahul", "Rahul"),
        ("call me priya", "Priya"),
        ("I'm sneha", "Sneha"),
    ]:
        memory = Memory()
        assert memory.capture_name(text) == expected


@pytest.mark.parametrize("text", ["i am fine", "i'm good", "hello there"])
def test_moods_are_not_names(text):
    memory = Memory()
    assert memory.capture_name(text) is None
    assert memory.user_name is None


def test_introduction_intent():
    bot = Chatbot()
    reply = bot.reply("my name is Mitali")
    assert reply.intent == "introduction"
    assert "Mitali" in reply.text


def test_transcript_and_count():
    bot = Chatbot()
    bot.reply("hello")
    bot.reply("bye")
    transcript = bot.memory.transcript()
    assert "You: hello" in transcript
    assert "Bot:" in transcript
    assert bot.memory.turn_count == 4          # two user + two bot turns


def test_memory_to_dict_is_json_serialisable():
    bot = Chatbot()
    bot.reply("hello")
    assert json.loads(json.dumps(bot.memory.to_dict()))["turns"]


# ------------------------------------------------------------------------ LLM

PAYLOAD = {"candidates": [{"content": {"parts": [{"text": "Model answer"}]}}]}


def test_llm_without_key_is_unavailable(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    client = GeminiClient(api_key=None)
    assert client.available is False
    assert client.reply("hi") is None
    assert "GEMINI_API_KEY" in client.last_error


def test_llm_returns_text_with_key():
    client = GeminiClient(api_key="fake-key",
                          transport=lambda url, payload, timeout: PAYLOAD)
    assert client.available is True
    assert client.reply("hi") == "Model answer"


def test_llm_handles_http_error():
    def boom(url, payload, timeout):
        raise urllib.error.HTTPError(url, 429, "Too Many Requests", {}, None)

    client = GeminiClient(api_key="k", transport=boom)
    assert client.reply("hi") is None
    assert "429" in client.last_error


def test_llm_handles_malformed_payload():
    client = GeminiClient(api_key="k",
                          transport=lambda u, p, t: {"unexpected": True})
    assert client.reply("hi") is None
    assert client.last_error


def test_llm_sends_the_api_key_in_the_url():
    seen = {}

    def capture(url, payload, timeout):
        seen["url"] = url
        seen["payload"] = payload
        return PAYLOAD

    GeminiClient(api_key="secret-key", transport=capture).reply("hi")
    assert "secret-key" in seen["url"]
    assert "contents" in seen["payload"]


def test_llm_extract_tolerates_missing_parts():
    assert GeminiClient._extract({"candidates": []}) is None
    assert GeminiClient._extract({}) is None
    assert GeminiClient._extract(None) is None


# ------------------------------------------------------------------------ CLI

def test_cli_session_with_scripted_input(monkeypatch, tmp_path, capsys):
    from codealpha.chatbot import cli

    answers = iter(["hello", "what is 2+2", "bye"])
    monkeypatch.setattr("builtins.input", lambda *a: next(answers, ""))

    log = tmp_path / "chat.json"
    code = cli.main(["--name", "Mitali", "--no-llm", "--log", str(log)])

    assert code == 0
    assert log.exists()
    saved = json.loads(log.read_text())
    assert saved["user_name"] == "Mitali"


def test_cli_exits_cleanly_at_end_of_input(monkeypatch, capsys):
    from codealpha.chatbot import cli

    monkeypatch.setattr("builtins.input", lambda *a: "")
    assert cli.main(["--no-llm"]) == 0


def test_intents_are_well_formed():
    names = [intent.name for intent in INTENTS]
    assert len(names) == len(set(names)), "intent names must be unique"
    for intent in INTENTS:
        assert intent.patterns and intent.responses
        assert all(p == p.lower() for p in intent.patterns)
