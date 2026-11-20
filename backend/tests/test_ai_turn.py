import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session
from agent import handle_ai_turn

session = create_session("Player1", "easy")

# Simulate a completed player turn (TESTING)
session["used_words"] = ["quixotic"]
session["last_letter"] = "c"
session["current_round"] = 1

print("Before AI Turn:")
print(session)

ai_word = handle_ai_turn(session)

print("\nAI Word:", ai_word)

print("\nAfter AI Turn:")
print(session)