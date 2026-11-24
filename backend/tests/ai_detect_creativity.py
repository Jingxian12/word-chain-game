# TEST whether AI can found creative words or not
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from ai_service import evaluate_creativity

words = [
    "apple",
    "banana",
    "house",
    "train",
    "elephant",
    "serendipity",
    "quixotic",
    "ephemeral",
    "ubiquitous",
    "kaleidoscope"
]

for word in words:
    is_creative = evaluate_creativity(word)

    print(f"Word: {word}, Creative: {is_creative}")