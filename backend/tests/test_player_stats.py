# python -m unittest discover -s tests -p "test_player_stats.py" -v
import unittest
from uuid import uuid4

from game_logic import create_session
from database import (
    init_db,
    get_connection,
    update_player_stats,
    get_player_stats
)

class TestPlayerStats(unittest.TestCase):

    def setUp(self):
        init_db()
        self.username = f"PS_{uuid4().hex}"

    def save_stats(self, difficulty, score, status, rounds):
        session = create_session(self.username, difficulty)
        session["total_score"] = score
        session["game_status"] = status
        session["current_round"] = rounds

        with get_connection() as conn:
            update_player_stats(session, conn)

    def test_player_statistics(self):
        # Game 1: Win
        self.save_stats("easy", 100, "completed", 10)

        # Game 2: Win
        self.save_stats("medium", 80, "completed", 10)

        # Game 3: Loss (Forfeit)
        self.save_stats("hard", 30, "forfeit", 3)

        player = get_player_stats(self.username)

        self.assertIsNotNone(player)
        self.assertEqual(player[1], 3)      # total_games
        self.assertEqual(player[2], 100)    # best_score
        self.assertAlmostEqual(player[3], 70.0)  # average_score
        self.assertEqual(player[4], 2)      # total_wins
        self.assertEqual(player[6], 0)      # current_streak

        import json
        wins = json.loads(player[5])

        self.assertEqual(wins["easy"], 1)
        self.assertEqual(wins["medium"], 1)
        self.assertEqual(wins["hard"], 0)

    def test_loss_after_completed_status(self):
        # Invalid word ends game as completed, but counts as loss
        self.save_stats("easy", 40, "completed", 4)

        player = get_player_stats(self.username)

        self.assertEqual(player[1], 1)
        self.assertEqual(player[4], 0)
        self.assertEqual(player[6], 0)


if __name__ == "__main__":
    unittest.main()
