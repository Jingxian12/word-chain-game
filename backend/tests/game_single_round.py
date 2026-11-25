import sys
from pathlib import Path
from io import StringIO
from contextlib import redirect_stdout

sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session
from game_service import play_round

# Assume user type information
session = create_session("Player1", "easy")

print("Before Round:")
print(session)

# Capture internal print output
captured_output = StringIO()

with redirect_stdout(captured_output):
    result = play_round("quixotic", session)

print("\nRound Result:")
print("Success:", result["success"])
print("Message:", result["message"])
print("Player Score:", result["player_score"])

# Display captured AI generation output
print("\nAI Word Generation:")
print(captured_output.getvalue(), end="")
print("AI Word:", result["ai_word"])

print("\nUpdated ChainSession:")
print(result["session"])

assert result["success"] is True
assert result["player_score"] in (13, 18)
assert result["ai_word"] is not None
assert result["ai_word"].startswith("c")

assert session["current_round"] == 1
assert session["total_score"] == result["player_score"]
assert session["used_words"] == [
    "quixotic", result["ai_word"]
]
assert session["last_letter"] == result["ai_word"][-1]
assert session["game_status"] == "active"

print("\nSingle Round Integration Test - PASS")