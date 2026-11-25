# Test whether generate ai word correct or not based on the difficulty levels

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parent.parent))
from unittest.mock import patch, MagicMock
from ai_service import generate_ai_word, validate_ai_word
from game_logic import create_session

def test_ai_generation():
    difficulty_rules = {
        "easy": (4, 6),
        "medium": (6, 8),
        "hard": (8, 12)
    }

    for difficulty in difficulty_rules:
        print(f"\nTesting difficulty: {difficulty.upper()}")

        for i in range(3):
            # Create a new game session
            session = create_session("test_user", difficulty)

            # Set up the word chain
            session["used_words"] = ["apple"]
            session["last_letter"] = "e"

            try:
                # Generate AI word
                word = generate_ai_word(session)

                min_length, max_length = difficulty_rules[difficulty]

                # Validate AI word
                assert min_length <= len(word) <= max_length
                assert word.startswith("e")
                assert word not in session["used_words"]
                assert validate_ai_word(word, session)

                if difficulty == "hard":
                    assert not word.endswith("s")

                print(f"Test {i + 1}: {word} - PASS")

            except Exception as e:
                print(f"Test {i + 1}: FAIL - {e}")
                raise

def test_hard_mode_retry():
    print()
    print("=================================")
    print("Testing Hard Mode Retry Logic")
    print()

    session = create_session("test_user", "hard")
    session["used_words"] = ["apple"]
    session["last_letter"] = "e"

    # Simulate 5 invalid words followed by 1 valid word
    simulated_words = [
        "elephants",
        "equations",
        "emotions",
        "estimates",
        "engineers",
        "ephemeral"
    ]

    # Create simulated LLM responses
    mock_responses = [
        MagicMock(content=word)
        for word in simulated_words
    ]

    # Mock the entire LLM object
    with patch("ai_service.llm") as mock_llm:

        mock_llm.invoke.side_effect = mock_responses

        word = generate_ai_word(session)

        assert word == "ephemeral"
        assert mock_llm.invoke.call_count == 6
        assert validate_ai_word(word, session)
        assert not word.endswith("s")

        print(f"Generated word: {word}")
        print(f"Total attempts: {mock_llm.invoke.call_count}")
        print("Hard Mode Retry Logic - PASS")

if __name__ == "__main__":
    #test_ai_generation()
    test_hard_mode_retry()
