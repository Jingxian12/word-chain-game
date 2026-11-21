# python -m unittest discover -s tests -p "test_quit_game.py" -v
import unittest
from uuid import uuid4

from game_logic import create_session
from game_service import quit_game
from database import init_db, get_game, get_player_stats


class TestQuitGame(unittest.TestCase):

    def setUp(self):
        init_db()
        self.session = create_session(
            f"Q_{uuid4().hex[:8]}",
            "easy"
        )

    def test_quit_active_game(self):
        self.session["current_round"] = 3
        self.session["total_score"] = 45

        result = quit_game(self.session)

        game = get_game(self.session["game_id"])
        player = get_player_stats(self.session["username"])

        self.assertTrue(result["success"])
        self.assertEqual(result["game_status"], "forfeit")
        self.assertEqual(result["final_score"], 45)
        self.assertEqual(result["rounds_completed"], 3)

        self.assertEqual(game[5], "loss")
        self.assertEqual(player[1], 1)  # total_games
        self.assertEqual(player[4], 0)  # total_wins
        self.assertEqual(player[6], 0)  # current_streak

    def test_quit_completed_game(self):
        self.session["game_status"] = "completed"

        with self.assertRaises(ValueError):
            quit_game(self.session)

        self.assertIsNone(get_game(self.session["game_id"]))

    def test_quit_twice(self):
        quit_game(self.session)

        with self.assertRaises(ValueError):
            quit_game(self.session)

        player = get_player_stats(self.session["username"])
        self.assertEqual(player[1], 1)


if __name__ == "__main__":
    unittest.main()
