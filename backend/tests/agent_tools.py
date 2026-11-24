import sys
import json
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

from game_logic import create_session
from agent import agent
from ai_service import validate_ai_word


def test_generate_word_tool():
    print("\nTesting Generate Word Tool")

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

    # Check whether the agent called the correct tool
    tool_messages = [
        msg for msg in response["messages"]
        if msg.type == "tool" and msg.name == "generate_word"
    ]

    assert tool_messages, "Agent did not call generate_word"

    # Validate the tool output
    word = str(tool_messages[-1].content).strip().lower()

    assert validate_ai_word(word, session)

    print("Tool Called: generate_word")
    print("Generated Word:", word)
    print("Generate Word Tool - PASS")


def test_check_creativity_tool():
    print("\nTesting Check Creativity Tool")

    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": (
                    "Use the check_creativity tool "
                    "to evaluate the word quixotic."
                )
            }
        ]
    })

    # Check whether the agent called the correct tool
    tool_messages = [
        msg for msg in response["messages"]
        if msg.type == "tool" and msg.name == "check_creativity"
    ]

    assert tool_messages, "Agent did not call check_creativity"

    # Validate the tool output
    result = str(tool_messages[-1].content).strip().lower()

    assert result in ["true", "false"]

    print("Tool Called: check_creativity")
    print("Word: quixotic")
    print("Is Creative:", result)
    print("Check Creativity Tool - PASS")


if __name__ == "__main__":
    test_generate_word_tool()
    test_check_creativity_tool()