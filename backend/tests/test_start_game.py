import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_service import start_game, play_round

# Step 1: Start a new game
for difficulty in ["easy", "medium", "hard"]:
    result = start_game("Player1", difficulty)

    print("\nDifficulty:", difficulty)
    print("AI Opening Word:", result["opening_word"])
    print("Session:", result["session"])
