import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session
from agent import handle_player_turn


session = create_session("Player1", "easy")

print("Before:")
print(session)

valid, message, score = handle_player_turn("quixotic", session)

print("\nResult:")
print("Valid:", valid)
print("Message:", message)
print("Score:", score)

print("\nAfter:")
print(session)