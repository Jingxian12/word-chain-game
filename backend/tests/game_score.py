# Check whether the scoring is correct or not
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from game_logic import create_session, calculate_score


def test_scoring():
    session = create_session("test_user", "easy")
    
    test_cases = [
    # word, is_creative, expected_score, expected_streak
        ("apple", False, 10, 0),
        ("ephemeral", True, 19, 1),
        ("labyrinth", True, 19, 2),
        ("hippopotamus", True, 37, 3),
        ("syzygy", True, 31, 4),
        ("rabbit", False, 11, 0),
        ("telescope", False, 14, 0),
    ]
    print( "Game 1:")
    for word, is_creative, expected_score, expected_streak in test_cases:
        score = calculate_score(word, is_creative, session)

        # Stop immediately and raise AssertionError if the returned score is wrong
        assert score == expected_score, (
            f"{word}: Expected {expected_score}, got {score}"
        )

        assert session["cascade_streak"] == expected_streak, (
            f"{word}: Expected streak {expected_streak}, "
            f"got {session['cascade_streak']}"
        )
        
        print(
           
            f"Word: {word:<15} "
            f"Score: {score:<3} "
            f"Streak: {session['cascade_streak']} - PASS"
        )


if __name__ == "__main__":
    test_scoring()
