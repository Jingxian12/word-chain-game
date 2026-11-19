from langchain.agents import create_agent
from langchain.tools import tool

from ai_service import llm, evaluate_creativity


# Tool: Evaluate word creativity
@tool
def check_creativity(word: str) -> bool:
    """Determine whether an English word is uncommon or creative."""
    return evaluate_creativity(word)


# Create LangChain Agent
agent = create_agent(
    model=llm,
    tools=[check_creativity], # tell agent can use check_creativity
    system_prompt=(
        "You are an assistant for an English word-chain game. "
        "Use the check_creativity tool when asked to evaluate "
        "whether a word is creative. "
        "Do not calculate scores or modify game state."
    )
)

from game_logic import (
    ChainSession,
    validate_word,
    process_player_turn
)

def handle_player_turn(word: str, session: ChainSession):
    # Step 1: Validate player's word
    is_valid, message = validate_word(word, session)

    if not is_valid:
        session["game_status"] = "forfeit"
        return False, message, 0

    # Step 2: Ask Agent to evaluate creativity
    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": (
                    f"Use the check_creativity tool to evaluate "
                    f"the word '{word}'."
                )
            }
        ]
    })

    # Step 3: Extract result from Tool
    tool_messages = [
        msg for msg in response["messages"]
        if msg.type == "tool" and msg.name == "check_creativity"
    ]

    if not tool_messages:
        raise RuntimeError("Agent did not call check_creativity")

    is_creative = str(tool_messages[-1].content).lower() == "true"

    # Step 4: Calculate score and update ChainSession
    return process_player_turn(word, is_creative, session)