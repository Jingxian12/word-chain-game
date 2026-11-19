import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from agent import agent

response = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Use the check_creativity tool to evaluate the word quixotic."
        }
    ]
})

for message in response["messages"]:
    print("Type:", message.type)
    print("Content:", message.content)

    if hasattr(message, "tool_calls") and message.tool_calls:
        print("Tool Calls:", message.tool_calls)