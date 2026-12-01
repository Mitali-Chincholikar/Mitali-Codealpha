"""Command line front-end for the chatbot."""

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

from ..ui import make_ui
from .engine import Chatbot, Reply
from .llm import GeminiClient
from .memory import Memory


def build_parser():
    parser = argparse.ArgumentParser(
        prog="chatbot",
        description="Basic (rule-based) chatbot - CodeAlpha Python Task 4.",
        epilog="The rules work offline. If GEMINI_API_KEY is set, messages the "
               "rules can't match are passed to Gemini's free tier.",
    )
    parser.add_argument("--name", help="tell the bot your name up front")
    parser.add_argument("--no-llm", action="store_true",
                        help="never call a language model, rules only")
    parser.add_argument("--explain", action="store_true",
                        help="show which rule matched and how confident it was")
    parser.add_argument("--model", default=None,
                        help="Gemini model name (default: gemini-2.0-flash)")
    parser.add_argument("--log", metavar="PATH",
                        help="save the conversation as JSON at the end")
    return parser


def greeting_text(memory):
    hour = datetime.now().hour
    part = "morning" if hour < 12 else ("afternoon" if hour < 17 else "evening")
    return "Good %s, %s!" % (part, memory.address)


def answer(chatbot, llm, text, allow_llm):
    """Rules first; ask the model only about things the rules missed."""
    reply = chatbot.reply(text)

    if reply.source == "fallback" and allow_llm and llm.available:
        model_text = llm.reply(text, chatbot.memory.turns)
        if model_text:
            return Reply(model_text, intent="llm", confidence=0.5, source="llm")

    return reply


def save_log(path, memory):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = memory.to_dict()
    payload["saved"] = datetime.now().isoformat(timespec="seconds")
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return path


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    ui = make_ui()
    ui.title("BASIC CHATBOT", "CodeAlpha Python Task 4")

    memory = Memory()
    if args.name:
        memory.user_name = args.name.strip().capitalize()

    chatbot = Chatbot(memory=memory)
    llm = GeminiClient(model=args.model) if args.model else GeminiClient()

    if not args.no_llm and not llm.available:
        ui.dim("No GEMINI_API_KEY found - running on rules alone. "
               "(Add one to .env to enable the model.)")

    if not memory.user_name:
        given = ui.ask("What should I call you?")
        if given is None:
            ui.info("No input, exiting.")
            return 0
        memory.capture_name("my name is " + given) if given else None

    ui.info(greeting_text(memory) + " Ask me anything, or type 'bye' to stop.")

    while True:
        raw = ui.ask("\nYou")
        if raw is None or raw.strip().lower() in ("", "exit", "quit"):
            if raw is None:
                ui.blank()
                ui.info("Goodbye!")
            break

        reply = answer(chatbot, llm, raw, allow_llm=not args.no_llm)

        ui.success(reply.text)
        if args.explain:
            ui.dim("      [intent=%s confidence=%.2f source=%s]"
                   % (reply.intent, reply.confidence, reply.source))

        if reply.finished:
            break

    if args.log:
        try:
            path = save_log(args.log, memory)
        except OSError as exc:
            ui.warn("Couldn't save the conversation: %s" % exc)
        else:
            ui.success("Conversation saved to %s" % path)

    ui.dim("%d messages exchanged." % memory.turn_count)
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
