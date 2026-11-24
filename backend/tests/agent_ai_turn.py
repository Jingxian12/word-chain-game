import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session
from agent import handle_ai_turn
from ai_service import validate_ai_word


def test_ai_turn():
    session = create_session("Player1", "easy")

    # Simulate a completed player turn
    session["used_words"] = ["quixotic"]
    session["last_letter"] = "c"
    session["current_round"] = 1

    # Store the original session values
    previous_words = session["used_words"].copy()
    previous_session = {
        **session,
        "used_words": previous_words
    }

    print("Before AI Turn:")
    print(session)

    # Execute AI turn through the agent
    ai_word = handle_ai_turn(session)

    # Validate the generated word
    assert validate_ai_word(ai_word, previous_session)
    assert ai_word.startswith("c")

    # Verify session updates
    assert session["used_words"] == previous_words + [ai_word]
    assert session["last_letter"] == ai_word[-1]

    # AI turn should not change player score or round
    assert session["current_round"] == 1
    assert session["total_score"] == 0
    assert session["cascade_streak"] == 0
    assert session["game_status"] == "active"

    print("\nAI Word:", ai_word)

    print("\nAfter AI Turn:")
    print(session)

    print("\nAI Turn Test - PASS")


if __name__ == "__main__":
    test_ai_turn()