
import unittest
from unittest.mock import patch
from uuid import uuid4

from game_logic import create_session
from game_service import play_round
from database import init_db, get_game, get_player_stats


class TestGameDatabaseIntegration(unittest.TestCase):

    def setUp(self):
        init_db()
        self.session = create_session(
            f"GI_{uuid4().hex[:8]}",
            "easy"
        )

    def test_invalid_word_saved_as_loss(self):
        self.session["last_letter"] = "c"

        # "apple" does not start with "c"
        result = play_round("apple", self.session)

        game = get_game(self.session["game_id"])
        player = get_player_stats(self.session["username"])

        self.assertFalse(result["success"])
        self.assertEqual(self.session["game_status"], "completed")
        self.assertIsNotNone(game)
        self.assertEqual(game[5], "loss")
        self.assertEqual(player[4], 0)

    @patch("game_service.handle_player_turn")
    @patch("game_service.handle_ai_turn")
    def test_round_10_saved_as_win(self, mock_ai, mock_player):
        self.session["current_round"] = 9

        def complete_game(word, session):
            session["current_round"] = 10
            session["total_score"] = 150
            session["game_status"] = "completed"
            return True, "Valid word!", 15

        mock_player.side_effect = complete_game

        result = play_round("apple", self.session)

        game = get_game(self.session["game_id"])
        player = get_player_stats(self.session["username"])

        self.assertTrue(result["success"])
        self.assertEqual(self.session["game_status"], "completed")

        self.assertEqual(game[3], 150)
        self.assertEqual(game[4], 10)
        self.assertEqual(game[5], "win")

        self.assertEqual(player[4], 1)
        mock_ai.assert_not_called()


if __name__ == "__main__":
    unittest.main()
