import sys
from pathlib import Path

# Check parents file to find game_logic and ai_service
sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session
from ai_service import generate_ai_word

session = create_session("Player1", "easy")

word = generate_ai_word(session)

print("AI Word:", word)
print("Length:", len(word))