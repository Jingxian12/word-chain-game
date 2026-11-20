import sys
import json
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session
from agent import agent


session = create_session("Player1", "easy")

session["last_letter"] = "c"
session["used_words"] = ["quixotic"]

response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": (
                "Use the generate_word tool to generate an AI word "
                f"using this ChainSession: {json.dumps(session)}"
            )
        }
    ]
})

for message in response["messages"]:
    print("Type:", message.type)
    print("Content:", message.content)

    if hasattr(message, "tool_calls") and message.tool_calls:
        print("Tool Calls:", message.tool_calls)