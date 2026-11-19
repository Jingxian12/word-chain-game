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