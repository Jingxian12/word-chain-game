from game_logic import ChainSession, create_session
from agent import handle_player_turn, handle_ai_turn
from database import finish_game

def start_game(username: str, difficulty: str) -> dict:
    # Step 1: Create a new ChainSession
    session = create_session(username, difficulty)

    # Step 2: Generate AI opening word
    opening_word = handle_ai_turn(session)

    # Step 3: Return opening word and updated session
    return {
        "opening_word": opening_word,
        "session": session
    }

def play_round(word: str, session: ChainSession) -> dict:
    # Step 1: Check game status
    if session["game_status"] != "active":
        return {
            "success": False,
            "message": "Game is already finished",
            "player_score": 0,
            "ai_word": None,
            "session": session
        }

    # Step 2: Process player turn
    is_valid, message, score = handle_player_turn(word, session)

    # Step 3: Handle invalid word
    if not is_valid:
        finish_game(session)
        return {
            "success": False,
            "message": message,
            "player_score": 0,
            "ai_word": None,
            "session": session
        }

    # Step 4: Check if player completed Round 10
    if session["game_status"] == "completed":
        finish_game(session)
        return {
            "success": True,
            "message": "Congratulations! You completed all 10 rounds!",
            "player_score": score,
            "ai_word": None,
            "session": session
        }

    # Step 5: Generate AI response
    ai_word = handle_ai_turn(session)

    # Step 6: Return round result
    return {
        "success": True,
        "message": message,
        "player_score": score,
        "ai_word": ai_word,
        "session": session
    }


def quit_game(session: ChainSession) -> dict:
    if session["game_status"] != "active":
        raise ValueError("Cannot quit a game that has already ended")

    session["game_status"] = "forfeit"
    finish_game(session)

    return {
        "success": True,
        "message": "Game forfeited successfully.",
        "game_status": session["game_status"],
        "final_score": session["total_score"],
        "rounds_completed": session["current_round"]
    }