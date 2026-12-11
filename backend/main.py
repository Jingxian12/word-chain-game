# uvicorn main:app --reload
import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Literal
from database import init_db, get_player_stats, get_leaderboard
from game_service import start_game, play_round, quit_game

app = FastAPI(title="Word Chain Game API")

# Allow React Frontend sends requests to FastAPI
allowed_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]
frontend_url = os.getenv("FRONTEND_URL")

if frontend_url:
    allowed_origins.append(frontend_url)
    
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize SQLite Database
init_db()

# Store game sessions temporarily in memory
active_sessions = {}

# -------------------------
#       Request Models
# -------------------------
class StartGameRequest(BaseModel):
    username: str
    difficulty: Literal["easy", "medium", "hard"]

class TurnRequest(BaseModel):
    word: str


# API Endpoints
@app.get("/")
def root():
    return {"message": "Word Chain Game API is running."}
    
# -------------------------
# Endpoint 1 : Start Game
# -------------------------
@app.post("/game/start")
def start_game_endpoint(request: StartGameRequest):
    result = start_game(
        request.username,
        request.difficulty
    )

    session = result["session"]
    active_sessions[session["game_id"]] = session

    return result

# -------------------------
# Endpoint 2 : User enter input 
# -------------------------
@app.post("/game/{game_id}/turn")
def play_turn_endpoint(game_id: str, request: TurnRequest):
    session = active_sessions.get(game_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Game not found"
        )
    if session["game_status"] != "active":
        raise HTTPException(
            status_code=400,
            detail="Game has already ended"
        )

    try:
        return play_round(request.word, session)

    except RuntimeError as err:
        print(f"Game processing error: {err}")

        raise HTTPException(
            status_code=503,
            detail="AI failed to process the turn. Please try again."
        ) from err

    except Exception as err:
        print(f"Game processing error: {err}")

        raise HTTPException(
            status_code=500,
            detail="Unable to process the turn. Please try again."
        ) from err

# ---------------------------------------
# Endpoint 3 : Check current ChainSession
# ---------------------------------------
@app.get("/game/{game_id}/state")
def get_game_state_endpoint(game_id: str):
    session = active_sessions.get(game_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Game not found"
        )

    return {"session": session}

# ---------------------------------------
# Endpoint 4 : End the game early
# ---------------------------------------
@app.post("/game/{game_id}/quit")
def quit_game_endpoint(game_id: str):
    session = active_sessions.get(game_id)

    if session is None:
        raise HTTPException(
            status_code=404,
            detail="Game not found"
        )

    if session["game_status"] != "active":
        raise HTTPException(
            status_code=400,
            detail="Game has already ended"
        )

    result = quit_game(session)

    return result

# ---------------------------------------
# Endpoint 5 : Get Player Statistics
# ---------------------------------------
@app.get("/stats/{username}")
def get_stats_endpoint(username: str):
    player = get_player_stats(username)

    if player is None:
        raise HTTPException(
            status_code=404,
            detail="Player not found"
        )

    return {
        "username": player[0],
        "total_games": player[1],
        "best_score": player[2],
        "average_score": player[3],
        "total_wins": player[4],
        "wins_by_difficulty": json.loads(player[5]),
        "current_streak": player[6]
    }

# ---------------------------------------
# Endpoint 6 : Check Leaderboard
# ---------------------------------------
@app.get("/leaderboard")
def get_leaderboard_endpoint():
    players = get_leaderboard()
    leaderboard = []

    for rank, player in enumerate(players, start=1):
        leaderboard.append({
            "rank": rank,
            "username": player[0],
            "best_score": player[1],
            "difficulty": player[2]
        })

    return {"leaderboard": leaderboard}