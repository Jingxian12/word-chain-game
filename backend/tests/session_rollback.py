import sys
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch

sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session, process_player_turn
from game_service import play_round


def test_session_rollback():
    session = create_session("test_user", "easy")

    # Simulate an ongoing game
    session["current_round"] = 3
    session["total_score"] = 45
    session["cascade_streak"] = 2
    session["used_words"] = [
        "apple", "eagle", "earth", "house",
        "elephant", "tiger", "rabbit"
    ]
    session["last_letter"] = "t"

    # Save the original session for comparison
    original_session = deepcopy(session)

    print("Before Round:")
    print(session)

    # Simulate a successful creative player turn
    def mock_player_turn(word, session):
        return process_player_turn(word, True, session)

    # Simulate AI generation failure
    with patch(
        "game_service.handle_player_turn",
        side_effect=mock_player_turn
    ) as mock_player, patch(
        "game_service.handle_ai_turn",
        side_effect=RuntimeError(
            "Failed to generate a valid AI word."
        )
    ) as mock_ai, patch(
        "game_service.finish_game"
    ) as mock_finish:

        try:
            play_round("taradiddle", session)

        except RuntimeError as err:
            print("\nSimulated Error:")
            print(err)

        else:
            raise AssertionError("Expected RuntimeError was not raised.")

        mock_player.assert_called_once()
        mock_ai.assert_called_once()
        mock_finish.assert_not_called()

    print("\nAfter Rollback:")
    print(session)

    print("\n========== Session Rollback Test ==========")

    for key, original_value in original_session.items():
        assert session[key] == original_value, (
            f"Rollback failed for {key}"
        )

        print(f"{key}: PASS")

    assert session == original_session

    print("\nDatabase saving: Not called - PASS")
    print("Session Rollback Test - PASS")


if __name__ == "__main__":
    test_session_rollback()