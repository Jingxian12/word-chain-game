import sys
from pathlib import Path

# Check parents file to find game_logic and ai_service files
sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session
from ai_service import generate_ai_word, validate_ai_word

for difficulty in ["easy", "medium", "hard"]:
    session = create_session("Player1", difficulty)

    word = generate_ai_word(session)

    print(f"Difficulty: {difficulty}")
    print(f"AI Word: {word}")
    print(f"Length: {len(word)}")
    print(f"Valid: {validate_ai_word(word, session)}")
    if difficulty == "hard":
        print(f"Ends with S: {word.endswith('s')}")
    print("---------------------")