"""What the chatbot understands and how it answers.

Keeping the rules in data instead of a giant if-elif chain means adding a new
topic is a one-line change, and the whole set can be inspected and tested.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Intent:
    name: str
    patterns: tuple          # normalised phrases to match against
    responses: tuple         # candidate replies
    priority: int = 0        # higher wins when several intents match
    exact_only: bool = False  # whole message must equal a pattern


INTENTS = (
    Intent(
        name="greeting",
        patterns=("hello", "hi", "hey", "hii", "hola", "namaste", "yo",
                  "good morning", "good afternoon", "good evening"),
        responses=(
            "Hi! How can I help you today?" ,
            "Hello there! What's on your mind?",
            "Hey! Good to see you.",
        ),
        priority=5,
    ),
    Intent(
        name="how_are_you",
        patterns=("how are you", "how are you doing", "how do you do",
                  "how is it going", "how are things", "whats up", "how r u"),
        responses=(
            "I'm fine, thanks! How about you?",
            "Doing well, thank you for asking. And you?",
        ),
        priority=6,
    ),
    Intent(
        name="identity",
        patterns=("what is your name", "who are you", "what are you",
                  "your name"),
        responses=(
            "I'm a rule-based chatbot built for CodeAlpha Task 4. "
            "No neural network, just careful matching.",
        ),
        priority=8,
    ),
    Intent(
        name="capabilities",
        patterns=("help", "what can you do", "what do you do",
                  "your features", "commands"),
        responses=(
            "I can chat about a few things, tell you the time or date, do "
            "simple arithmetic, and say a joke. Try 'help' any time.",
        ),
        priority=9,
    ),
    Intent(
        name="time",
        patterns=("what is the time", "what time is it", "time", "current time"),
        responses=("__TIME__",),
        priority=4,
        exact_only=False,
    ),
    Intent(
        name="date",
        patterns=("what is the date", "whats the date", "date", "today",
                  "what day is it"),
        responses=("__DATE__",),
        priority=4,
    ),
    Intent(
        name="thanks",
        patterns=("thanks", "thank you", "thankyou", "thx", "appreciate it"),
        responses=("You're welcome!", "Happy to help.", "Any time!"),
        priority=7,
    ),
    Intent(
        name="mood_good",
        patterns=("i am fine", "im fine", "fine", "good", "great", "not bad",
                  "i am good", "doing well"),
        responses=(
            "Glad to hear it. Anything you'd like to talk about?",
            "Good to know! What else is on your mind?",
        ),
        priority=3,
        exact_only=True,
    ),
    Intent(
        name="mood_bad",
        patterns=("i am sad", "im sad", "sad", "tired", "bad", "not good",
                  "stressed", "upset"),
        responses=(
            "Sorry to hear that. Hope your day gets better.",
            "That sounds rough. Take a short break if you can.",
        ),
        priority=3,
        exact_only=True,
    ),
    Intent(
        name="joke",
        patterns=("tell me a joke", "joke", "something funny", "make me laugh"),
        responses=(
            "Why do programmers prefer dark mode? Because light attracts bugs.",
            "A SQL query walks into a bar, walks up to two tables and asks: "
            "may I join you?",
            "There are only two hard things in computing: cache invalidation, "
            "naming things, and off-by-one errors.",
        ),
        priority=4,
    ),
    Intent(
        name="goodbye",
        patterns=("bye", "goodbye", "exit", "quit", "see you", "bye bye",
                  "see ya", "good night"),
        responses=(
            "Goodbye! It was nice talking to you.",
            "Bye! Take care.",
            "See you later!",
        ),
        priority=20,          # must beat everything else
    ),
)

# Used when nothing matches.
FALLBACKS = (
    "Sorry, I didn't understand that. Could you say it differently?",
    "I'm still learning, so I don't have an answer for that yet.",
    "Hmm, I don't know that one. Try 'help' to see what I can do.",
)

# Extra replies once the bot knows your name.
GREETING_WITH_NAME = (
    "Hi %s! Good to see you again.",
    "Hello %s! What can I do for you?",
)

PLACEHOLDERS = {
    "__TIME__": "time",
    "__DATE__": "date",
}


def all_patterns():
    """(pattern, intent) pairs, longest patterns first for greedy matching."""
    pairs = [(p, intent) for intent in INTENTS for p in intent.patterns]
    return sorted(pairs, key=lambda pair: len(pair[0]), reverse=True)
