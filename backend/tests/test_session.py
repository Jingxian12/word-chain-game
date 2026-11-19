from game_logic import create_session,validate_word,calculate_score,process_player_turn

session = create_session("Player1", "easy")

# # Step 2
# # Simulate AI opening word
# session["used_words"].append("apple")
# session["last_letter"] = "e"

# print(validate_word("elephant", session))
# print(validate_word("banana", session))
# print(validate_word("apple", session))
# print(validate_word("", session))
# print(validate_word("e123", session))

# # Step 3
# words = [
#     ("apple", True),
#     ("elephant", True),
#     ("tiger", True),
#     ("rabbit", False),
# ]

# for word, is_creative in words:
#     score = calculate_score(word, is_creative, session)
#     session["total_score"] += score

#     print(
#         f"Word: {word}, "
#         f"Score: {score}, "
#         f"Streak: {session['cascade_streak']}"
#     )

# print("Total Score:", session["total_score"])

# Step 4:
# Simulate AI opening word
session["used_words"].append("apple")
session["last_letter"] = "e"

valid, message, score = process_player_turn(
    "elephant",
    True,
    session
)

print("Valid:", valid)
print("Message:", message)
print("Score:", score)
print("Session:", session)