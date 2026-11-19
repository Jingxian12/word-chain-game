import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from ai_service import evaluate_creativity

words = [
    "apple",
    "banana",
    "serendipity",
    "quixotic",
    "house"
]

for word in words:
    is_creative = evaluate_creativity(word)

    print(f"Word: {word}, Creative: {is_creative}")