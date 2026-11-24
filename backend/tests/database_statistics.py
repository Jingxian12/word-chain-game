import sys
import json
import math
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.append(str(Path(__file__).resolve().parent.parent))

from database import (
    init_db,
    get_connection,
    save_game,
    update_player_stats,
    finish_game,
    get_game,
    get_player_stats
)
from game_logic import create_session


def test_database():
    with TemporaryDirectory() as temp_dir:
        test_db_path = Path(temp_dir) / "test_game.db"

        # Use an isolated database instead of the actual game database
        with patch("database.DB_PATH", test_db_path):
            init_db()
            conn = get_connection()

            try:
                tables = conn.execute("""
                    SELECT name FROM sqlite_master
                    WHERE type = 'table'
                """).fetchall()
                assert {"games", "player_stats"}.issubset(
                    {row[0] for row in tables}
                )
                print("Database initialization and connection: PASS")

                # Difficulty, status, completed rounds, score, expected outcome
                scenarios = [
                    ("easy", "completed", 10, 150, "win"),
                    ("medium", "completed", 5, 80, "loss"),
                    ("hard", "forfeit", 3, 45, "loss"),
                ]

                for difficulty, status, rounds, score, outcome in scenarios:
                    session = create_session("test_user", difficulty)
                    session["game_status"] = status
                    session["current_round"] = rounds
                    session["total_score"] = score

                    with conn:
                        save_game(session, conn)
                        update_player_stats(session, conn)

                    record = conn.execute("""
                        SELECT username, difficulty, final_score,
                               rounds_completed, outcome, timestamp
                        FROM games WHERE game_id = ?
                    """, (session["game_id"],)).fetchone()

                    assert record is not None
                    assert record[:5] == (
                        "test_user", difficulty, score, rounds, outcome
                    )
                    assert record[5] is not None

                    # Verify streak after each game, not only the final game
                    streak = conn.execute("""
                        SELECT current_streak FROM player_stats
                        WHERE username = ?
                    """, ("test_user",)).fetchone()[0]
                    assert streak == (1 if outcome == "win" else 0)

                assert conn.execute("SELECT COUNT(*) FROM games").fetchone()[0] == 3
                print("\n====================== 1) Games Table ======================")
                print("Game records: PASS")
                print("Win / Loss detection: PASS")
                print("Timestamp: PASS")

                # Display games table
                print("\n====== Values ======")

                games = conn.execute("""
                    SELECT username, difficulty, final_score,
                        rounds_completed, outcome, timestamp
                    FROM games
                """).fetchall()

                for game in games:
                    print(f"Username: {game[0]}")
                    print(f"Difficulty: {game[1]}")
                    print(f"Final Score: {game[2]}")
                    print(f"Rounds Completed: {game[3]}")
                    print(f"Outcome: {game[4]}")
                    print(f"Timestamp: {game[5]}")
                    print("-" * 35)

                stats = conn.execute("""
                    SELECT total_games, best_score, average_score,
                           total_wins, wins_by_difficulty, current_streak
                    FROM player_stats WHERE username = ?
                """, ("test_user",)).fetchone()

                assert stats is not None
                assert stats[0] == 3
                print("\n================== 2) Player Statistics Table ==================")
                print("Total games: PASS")
                assert stats[1] == 150
                print("Best score: PASS")
                assert math.isclose(stats[2], (150 + 80 + 45) / 3)
                print("Average score: PASS")
                assert stats[3] == 1
                print("Total wins: PASS")
                assert json.loads(stats[4]) == {"easy": 1, "medium": 0, "hard": 0}
                print("Wins by difficulty: PASS")
                assert stats[5] == 0
                print("Current win streak: PASS")

                # Display player statistics table
                print("\n====== Values ======")

                print("Username: test_user")
                print(f"Total Games: {stats[0]}")
                print(f"Best Score: {stats[1]}")
                print(f"Average Score: {stats[2]:.2f}")
                print(f"Total Wins: {stats[3]}")
                print(f"Wins by Difficulty: {json.loads(stats[4])}")
                print(f"Current Win Streak: {stats[5]}")

            finally:
                conn.close()

    print("\nAll database tests passed!")

def test_finish_game():
    print("\n================== 3) Finish Game ==================")

    with TemporaryDirectory() as temp_dir:
        test_db_path = Path(temp_dir) / "test_game.db"

        with patch("database.DB_PATH", test_db_path):
            init_db()

            # Create a completed game
            session = create_session("finish_test_user", "easy")
            session["current_round"] = 10
            session["total_score"] = 150
            session["game_status"] = "completed"

            # Test 1: Both tables are updated
            finish_game(session)

            game = get_game(session["game_id"])
            player = get_player_stats(session["username"])

            assert game is not None
            assert player is not None

            assert game[3] == 150
            assert game[4] == 10
            assert game[5] == "win"

            assert player[1] == 1
            assert player[2] == 150
            assert player[4] == 1
            assert player[6] == 1

            print("Both tables updated: PASS")
            print("Game retrieval: PASS")
            print("Player statistics retrieval: PASS")

            # Test 2: Prevent duplicate game records
            try:
                finish_game(session)
            except sqlite3.IntegrityError:
                pass
            else:
                raise AssertionError("Duplicate game was saved.")

            player = get_player_stats(session["username"])

            assert player[1] == 1
            assert player[4] == 1
            assert player[6] == 1

            print("Duplicate game prevention: PASS")

            # Test 3: Prevent saving active games
            active_session = create_session(
                "active_test_user", "easy"
            )

            active_session["current_round"] = 5
            active_session["total_score"] = 75

            try:
                finish_game(active_session)
            except ValueError:
                pass
            else:
                raise AssertionError("Active game was saved.")

            assert get_game(active_session["game_id"]) is None
            assert get_player_stats(
                active_session["username"]
            ) is None

            print("Active game protection: PASS")

    print("\nAll finish game tests passed!")

if __name__ == "__main__":
    test_database()
    test_finish_game()

    print("\nAll database and finish game tests passed!")
