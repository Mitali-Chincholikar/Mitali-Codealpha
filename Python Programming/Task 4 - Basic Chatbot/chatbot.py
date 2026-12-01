"""
Basic Chatbot - CodeAlpha Python Task 4

A rule-based chatbot: it looks at what you typed, checks for keywords and
picks a reply. No machine learning here, just if-elif like the task asked for.

Run it:
    python chatbot.py
"""

import random
from datetime import datetime


def time_greeting():
    # A small touch so the first message isn't always the same.
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning!"
    elif hour < 17:
        return "Good afternoon!"
    return "Good evening!"


def get_reply(user_input):
    """Work out a reply from the text the user typed."""
    text = user_input.lower().strip()

    # Removing punctuation means "hello!" and "hello" behave the same.
    for ch in "!?.,;:":
        text = text.replace(ch, "")
    text = " ".join(text.split())

    # --- goodbyes first, so they're checked before anything else ---
    if text in ("bye", "goodbye", "exit", "quit", "see you", "bye bye"):
        return "Goodbye! It was nice talking to you.", True

    # --- greetings ---
    if text in ("hello", "hi", "hey", "hii", "hola"):
        return random.choice([
            "Hi! How can I help you today?",
            "Hello there! What's on your mind?",
            "Hey! Good to see you.",
        ]), False

    if text.startswith(("good morning", "good afternoon", "good evening")):
        return time_greeting() + " How are you doing?", False

    # --- how are you ---
    if "how are you" in text or "how r u" in text or "how do you do" in text:
        return random.choice([
            "I'm fine, thanks! How about you?",
            "Doing well, thank you for asking. And you?",
        ]), False

    if text in ("i am fine", "i'm fine", "fine", "good", "great", "not bad"):
        return "Glad to hear it. Anything you'd like to talk about?", False

    if text in ("sad", "i am sad", "i'm sad", "tired", "bad"):
        return "Sorry to hear that. Hope your day gets better.", False

    # --- who/what are you ---
    if "your name" in text or "who are you" in text:
        return "I'm a small rule-based chatbot, built for CodeAlpha Task 4.", False

    if "what can you do" in text or text == "help":
        return ("I can chat a little: try saying hello, asking how I am, "
                "asking my name, or saying bye."), False

    if "time" in text:
        return "It's %s right now." % datetime.now().strftime("%I:%M %p"), False

    if "date" in text or "today" in text:
        return "Today is %s." % datetime.now().strftime("%d %B %Y"), False

    # --- thanks ---
    if "thank" in text:
        return "You're welcome!", False

    if "joke" in text:
        return random.choice([
            "Why do programmers prefer dark mode? Because light attracts bugs.",
            "I told my computer I needed a break. Now it won't stop sending me KitKat ads.",
        ]), False

    # --- nothing matched ---
    return random.choice([
        "Sorry, I didn't understand that. Could you say it differently?",
        "I'm still learning, so I don't have an answer for that yet.",
        "Hmm, I don't know that one. Try 'help' to see what I can do.",
    ]), False


def main():
    print("=" * 50)
    print(" BASIC CHATBOT")
    print("=" * 50)
    print("Type 'bye' whenever you want to stop.\n")

    name = input("Before we start, what's your name? ").strip()
    print("\n%s Nice to meet you, %s! How can I help?"
          % (time_greeting(), name if name else "friend"))

    while True:
        try:
            user_input = input("\nYou: ")
        except (EOFError, KeyboardInterrupt):
            # Ctrl+C / Ctrl+D shouldn't dump a traceback at the user.
            print("\nBot: Bye! Take care.")
            break

        if not user_input.strip():
            print("Bot: Are you still there?")
            continue

        reply, should_stop = get_reply(user_input)
        print("Bot: " + reply)

        if should_stop:
            break


if __name__ == "__main__":
    main()
