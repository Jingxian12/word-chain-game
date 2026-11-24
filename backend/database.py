import sqlite3
import json
from pathlib import Path
from contextlib import closing
from game_logic import ChainSession, is_game_won

# DATABASE location
DB_PATH = Path(__file__).resolve().parent / "word_chain.db"

# Connect SQLite Database
def get_connection():
    return sqlite3.connect(DB_PATH)

# Initialize Database
def init_db():
    # conn = Database Connection Object
    with closing(get_connection()) as conn, conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS games (
                game_id TEXT PRIMARY KEY,
                username TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                final_score INTEGER DEFAULT 0,
                rounds_completed INTEGER DEFAULT 0,
                outcome TEXT DEFAULT 'active',
                timestamp TEXT DEFAULT (datetime(CURRENT_TIMESTAMP, '+8 hours'))
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS player_stats (
                username TEXT PRIMARY KEY,
                total_games INTEGER DEFAULT 0,
                best_score INTEGER DEFAULT 0,
                average_score REAL DEFAULT 0,
                total_wins INTEGER DEFAULT 0,
                wins_by_difficulty TEXT DEFAULT '{"easy":0,"medium":0,"hard":0}',
                current_streak INTEGER DEFAULT 0
            )
        """)
        
# Use parameterized queries (?) to prevent SQL injection.
def save_game(session: ChainSession, conn):
        outcome = "win" if is_game_won(session) else "loss"
        conn.execute("""
            INSERT INTO games (
                game_id,
                username,
                difficulty,
                final_score,
                rounds_completed,
                outcome
            )
            VALUES (?, ?, ?, ?, ?, ?) 
        """, (
            session["game_id"],
            session["username"],
            session["difficulty"],
            session["total_score"],
            session["current_round"],
            outcome
        ))

# Print out results on terminal
def get_game(game_id: str):
    with closing(get_connection()) as conn, conn:
        cursor = conn.execute("""
            SELECT *
            FROM games
            WHERE game_id = ?
        """, (game_id,))

        return cursor.fetchone()
    
def update_player_stats(session: ChainSession, conn):
    username = session["username"]
    score = session["total_score"]
    difficulty = session["difficulty"]
    is_win = is_game_won(session)

    # Retrieve existing player statistics
    player = conn.execute("""
        SELECT total_games, best_score, average_score,
                total_wins, wins_by_difficulty, current_streak
        FROM player_stats
        WHERE username = ?
    """, (username,)).fetchone()

    if player is None:
        total_games = 0
        best_score = 0
        average_score = 0.0
        total_wins = 0
        wins_by_difficulty = {
            "easy": 0,
            "medium": 0,
            "hard": 0
        }
        current_streak = 0

    else:
        (
            total_games,
            best_score,
            average_score,
            total_wins,
            wins_json,
            current_streak
        ) = player

        wins_by_difficulty = json.loads(wins_json)

    # Update total games and average score
    new_total_games = total_games + 1

    new_average_score = (
        (average_score * total_games + score)
        / new_total_games
    )

    new_best_score = max(best_score, score)

    # Update wins and streak
    if is_win:
        total_wins += 1
        wins_by_difficulty[difficulty] += 1
        current_streak += 1
    else:
        current_streak = 0

    # Insert new player or update existing player
    conn.execute("""
        INSERT INTO player_stats (
            username,
            total_games,
            best_score,
            average_score,
            total_wins,
            wins_by_difficulty,
            current_streak
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(username) DO UPDATE SET
            total_games = excluded.total_games,
            best_score = excluded.best_score,
            average_score = excluded.average_score,
            total_wins = excluded.total_wins,
            wins_by_difficulty = excluded.wins_by_difficulty,
            current_streak = excluded.current_streak
    """, (
        username,
        new_total_games,
        new_best_score,
        new_average_score,
        total_wins,
        json.dumps(wins_by_difficulty),
        current_streak
    ))

# Print out results on terminal
def get_player_stats(username: str):
    with closing(get_connection()) as conn, conn:
        return conn.execute("""
            SELECT *
            FROM player_stats
            WHERE username = ?
        """, (username,)).fetchone()


def finish_game(session: ChainSession):
    if session["game_status"] not in ("completed", "forfeit"):
        raise ValueError("Cannot save an active game")

    conn = get_connection()

    try:
        with conn:
            save_game(session, conn)
            update_player_stats(session, conn)
    finally:
        conn.close()


def get_leaderboard():
    with closing(get_connection()) as conn:
        return conn.execute("""
            WITH ranked_games AS (
                SELECT username, final_score, difficulty,
                    ROW_NUMBER() OVER (
                        PARTITION BY username
                        ORDER BY final_score DESC,
                            CASE difficulty
                                WHEN 'hard' THEN 3
                                WHEN 'medium' THEN 2
                                WHEN 'easy' THEN 1
                            END DESC
                    ) AS row_num
                FROM games
            )
            SELECT username, final_score, difficulty
            FROM ranked_games
            WHERE row_num = 1
            ORDER BY final_score DESC, username ASC
            LIMIT 10
        """).fetchall()