from langchain.agents import create_agent
from langchain.tools import tool
from ai_service import llm, evaluate_creativity,generate_ai_word,validate_ai_word
import json


# Tool: Evaluate word creativity
@tool
def check_creativity(word: str) -> bool:
    """Determine whether an English word is uncommon or creative."""
    return evaluate_creativity(word)

@tool
def generate_word(session_json: str) -> str:
    """Generate a valid AI word based on the current ChainSession."""
    session = json.loads(session_json)

    return generate_ai_word(session)

# Create LangChain Agent (Framework)
agent = create_agent(
    model=llm,
    tools=[check_creativity,generate_word], # tell agent what tools can be used
    system_prompt=(
        "You are an assistant for an English word-chain game. "
        "Use check_creativity to evaluate word creativity. "
        "Use generate_word to generate AI words based on ChainSession. "
        "Do not calculate scores or modify game state."
    )
)

from game_logic import ChainSession,validate_word, process_player_turn

def handle_player_turn(word: str, session: ChainSession):
    # Step 1: Validate player's word
    is_valid, message = validate_word(word, session)

    if not is_valid:
        session["game_status"] = "completed"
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


def handle_ai_turn(session: ChainSession) -> str:
    # Step 1: Check game status
    if session["game_status"] != "active":
        raise ValueError("Game is not active")

    # Step 2: Ask Agent to generate an AI word
    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": (
                    "Use the generate_word tool to generate one AI word "
                    f"using this ChainSession: {json.dumps(session)}"
                )
            }
        ]
    })

    # Step 3: Extract the Tool result
    tool_messages = [
        msg for msg in response["messages"]
        if msg.type == "tool" and msg.name == "generate_word"
    ]

    if not tool_messages:
        raise RuntimeError("Agent did not call generate_word")

    ai_word = str(tool_messages[-1].content).strip().lower()

    # Step 4: Validate AI word
    if not validate_ai_word(ai_word, session):
        raise ValueError(f"Invalid AI word: {ai_word}")

    # Step 5: Update ChainSession
    session["used_words"].append(ai_word)
    session["last_letter"] = ai_word[-1]

    return ai_word