import unittest
from unittest.mock import patch

from game_logic import create_session
from game_service import play_round


class TestGameService(unittest.TestCase):

    def setUp(self):
        self.session = create_session("Player1", "easy")

    @patch("agent.agent.invoke")
    def test_invalid_starting_letter(self, mock_invoke):
        self.session["last_letter"] = "c"

        result = play_round("apple", self.session)

        self.assertFalse(result["success"])
        self.assertEqual(self.session["game_status"], "forfeit")
        self.assertIsNone(result["ai_word"])
        mock_invoke.assert_not_called()

    @patch("agent.agent.invoke")
    def test_repeated_word(self, mock_invoke):
        self.session["used_words"] = ["apple"]
        self.session["last_letter"] = "a"

        result = play_round("apple", self.session)

        self.assertFalse(result["success"])
        self.assertEqual(self.session["game_status"], "forfeit")
        mock_invoke.assert_not_called()

    @patch("game_service.handle_ai_turn", return_value="tiger")
    @patch("agent.agent.invoke")
    def test_valid_player_turn(self, mock_invoke, mock_ai_turn):
        from langchain_core.messages import ToolMessage

        mock_invoke.return_value = {
            "messages": [
                ToolMessage(
                    content="False",
                    tool_call_id="test-call",
                    name="check_creativity"
                )
            ]
        }

        self.session["last_letter"] = "a"

        result = play_round("apple", self.session)

        self.assertTrue(result["success"])
        self.assertEqual(result["player_score"], 10)
        self.assertEqual(result["ai_word"], "tiger")
        self.assertEqual(self.session["current_round"], 1)
        self.assertEqual(self.session["game_status"], "active")
        mock_ai_turn.assert_called_once()

    @patch("game_service.handle_ai_turn")
    @patch("agent.agent.invoke")
    def test_round_10_completion(self, mock_invoke, mock_ai_turn):
        from langchain_core.messages import ToolMessage

        mock_invoke.return_value = {
            "messages": [
                ToolMessage(
                    content="False",
                    tool_call_id="test-call",
                    name="check_creativity"
                )
            ]
        }

        self.session["current_round"] = 9
        self.session["last_letter"] = "a"

        result = play_round("apple", self.session)

        self.assertTrue(result["success"])
        self.assertEqual(self.session["current_round"], 10)
        self.assertEqual(self.session["game_status"], "completed")
        self.assertIsNone(result["ai_word"])
        mock_ai_turn.assert_not_called()

    @patch("agent.agent.invoke")
    def test_game_already_ended(self, mock_invoke):
        self.session["game_status"] = "completed"

        result = play_round("apple", self.session)

        self.assertFalse(result["success"])
        self.assertEqual(self.session["game_status"], "completed")
        mock_invoke.assert_not_called()


if __name__ == "__main__":
    unittest.main()