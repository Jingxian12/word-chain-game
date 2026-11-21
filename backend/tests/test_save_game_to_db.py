from game_logic import create_session
from database import init_db, save_game, get_game


# Step 1: Initialize Database
init_db()

# Step 2: Create a sample session
session = create_session("Player1", "easy")

# Simulate a completed game
session["current_round"] = 10
session["total_score"] = 150
session["game_status"] = "completed"

# Step 3: Save to SQLite
save_game(session)

print("Game saved successfully!")

# Step 4: Retrieve from SQLite
game = get_game(session["game_id"])

print("\nRetrieved Game:")
print(game)