from game_service import start_game, play_round


# Step 1: Start game
result = start_game("Player1", "easy")

session = result["session"]

print("\n===== WORD CHAIN GAME =====")
print("Difficulty:", session["difficulty"])
print("AI Opening Word:", result["opening_word"])


# Step 2: Play until game ends
while session["game_status"] == "active":

    print(f"\n===== ROUND {session['current_round'] + 1}/10 =====")
    print("Required Starting Letter:", session["last_letter"].upper())
    print("Total Score:", session["total_score"])

    player_word = input("\nYour Word: ").strip()

    result = play_round(player_word, session)

    print("\nMessage:", result["message"])

    if not result["success"]:
        break

    print("Player Score:", result["player_score"])

    if result["ai_word"] is not None:
        print("AI Word:", result["ai_word"])


# Step 3: Display final result
print("\n===== GAME RESULT =====")

if session["game_status"] == "completed":
    print("Congratulations! You completed all 10 rounds!")

elif session["game_status"] == "forfeit":
    print("Game Over! You forfeited the game.")

print("Rounds Completed:", session["current_round"])
print("Final Score:", session["total_score"])
print("Words Used:", session["used_words"])