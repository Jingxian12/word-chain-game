import uuid
from typing import TypedDict, Literal
from wordfreq import zipf_frequency

# ChainSession Schema (save game status)
class ChainSession(TypedDict):
    game_id: str
    username: str
    difficulty: Literal["easy", "medium", "hard"]
    current_round: int
    total_score: int
    used_words: list[str]
    last_letter: str
    cascade_streak: int
    game_status: Literal["active", "completed", "forfeit"]

# create new game
def create_session(
    username: str,
    difficulty: Literal["easy", "medium", "hard"]) -> ChainSession:

    if not username.strip():
        raise ValueError("Username cannot be empty.")

    if difficulty not in ["easy", "medium", "hard"]:
        raise ValueError("Invalid difficulty.")

    session: ChainSession = {
        "game_id": str(uuid.uuid4()),
        "username": username,
        "difficulty": difficulty,
        "current_round": 0,
        "total_score": 0,
        "used_words": [],
        "last_letter": "",
        "cascade_streak": 0,
        "game_status": "active"
    }

    return session

# Check the words enter by user
def validate_word(word: str, session: ChainSession) -> tuple[bool, str]:
    word = word.strip().lower()

    # 1. Check empty input
    if not word:
        return False, "Word cannot be empty."

    # 2. Allow English letters only
    if not word.isascii() or not word.isalpha():
        return False, "Word must contain only English letters."

    # 3. Check repeated words (exact match)
    if word in [w.lower() for w in session["used_words"]]:
        return False, "Word has already been used."

    # 4. Check starting letter
    if not word.startswith(session["last_letter"].lower()):
        return False, f"Word must start with '{session['last_letter']}'."

    # 5. Check whether the word is recognized
    if zipf_frequency(word, "en") <= 0:
        return False, "Word is not recognized as an English word."

    return True, "Valid word."


def calculate_score(
    word: str,
    is_creative: bool,
    session: ChainSession) -> int:

    # 1. Base score
    score = 10

    # 2. Creativity bonus and streak
    if is_creative:
        score += 5
        session["cascade_streak"] += 1
    else:
        session["cascade_streak"] = 0

    # 3. Cascade multiplier
    if session["cascade_streak"] >= 3:
        score *= 2

    # 4. Length bonus
    length_bonus = max(0, len(word) - 5)
    score += length_bonus

    return score

# all process in one round
def process_player_turn(
    word: str,
    is_creative: bool,
    session: ChainSession
) -> tuple[bool, str, int]:

    # 1. Check game status
    if session["game_status"] != "active":
        return False, "Game is not active.", 0

    # 2. Normalize word
    word = word.strip().lower()

    # 3. Calculate score
    score = calculate_score(word, is_creative, session)

    # 4. Update session
    session["total_score"] += score
    session["used_words"].append(word)
    session["last_letter"] = word[-1]
    session["current_round"] += 1

    # 5. Check game completion
    if session["current_round"] >= 10:
        session["game_status"] = "completed"
        return True, "Game completed!", score

    return True, "Valid word!", score 

# Check whether the player is win or loss
def is_game_won(session: ChainSession) -> bool:
    return (
        session["game_status"] == "completed"
        and session["current_round"] == 10
    )