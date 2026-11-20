import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session
from game_service import play_round

# Assume user type information
session = create_session("Player1", "easy")

print("Before Round:")
print(session)

result = play_round("quixotic", session)

print("\nRound Result:")
print("Success:", result["success"])
print("Message:", result["message"])
print("Player Score:", result["player_score"])
print("AI Word:", result["ai_word"])

print("\nUpdated ChainSession:")
print(result["session"])