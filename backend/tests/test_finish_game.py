# python -m unittest discover -s tests -p "test_finish_game.py" -v
import unittest
import sqlite3
from uuid import uuid4

from game_logic import create_session
from database import (
    init_db,
    finish_game,
    get_game,
    get_player_stats
)


class TestFinishGame(unittest.TestCase):

    def setUp(self):
        init_db()

        self.session = create_session(
            f"FG_{uuid4().hex[:8]}",
            "easy"
        )

        self.session["current_round"] = 10
        self.session["total_score"] = 150
        self.session["game_status"] = "completed"

    def test_both_tables_updated(self):
        finish_game(self.session)

        game = get_game(self.session["game_id"])
        player = get_player_stats(self.session["username"])

        self.assertIsNotNone(game)
        self.assertIsNotNone(player)

        self.assertEqual(game[3], 150)
        self.assertEqual(game[4], 10)
        self.assertEqual(game[5], "win")

        self.assertEqual(player[1], 1)
        self.assertEqual(player[2], 150)
        self.assertEqual(player[4], 1)
        self.assertEqual(player[6], 1)

    def test_duplicate_game_not_counted_twice(self):
        finish_game(self.session)

        with self.assertRaises(sqlite3.IntegrityError):
            finish_game(self.session)

        player = get_player_stats(self.session["username"])

        self.assertIsNotNone(player)
        self.assertEqual(player[1], 1)
        self.assertEqual(player[4], 1)

    def test_active_game_not_saved(self):
        self.session["game_status"] = "active"

        with self.assertRaises(ValueError):
            finish_game(self.session)

        game = get_game(self.session["game_id"])
        self.assertIsNone(game)

    def test_completed_with_invalid_word_is_loss(self):
        self.session["current_round"] = 5
        self.session["game_status"] = "completed"

        finish_game(self.session)

        game = get_game(self.session["game_id"])
        player = get_player_stats(self.session["username"])

        self.assertEqual(game[5], "loss")
        self.assertEqual(player[4], 0)
        self.assertEqual(player[6], 0)

    def test_forfeit_is_loss(self):
        self.session["current_round"] = 3
        self.session["game_status"] = "forfeit"

        finish_game(self.session)

        game = get_game(self.session["game_id"])
        player = get_player_stats(self.session["username"])

        self.assertEqual(game[5], "loss")
        self.assertEqual(player[4], 0)
        self.assertEqual(player[6], 0)


if __name__ == "__main__":
    unittest.main()
