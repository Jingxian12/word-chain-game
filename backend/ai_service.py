import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# load .env (API key)
load_dotenv()

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    google_api_key=os.getenv("GOOGLE_API_KEY")
)

DIFFICULTY_RULES = {
    "easy": (4, 6),
    "medium": (6, 8),
    "hard": (8, 12)
}


def generate_ai_word(session: dict) -> str:
    difficulty = session["difficulty"]
    min_length, max_length = DIFFICULTY_RULES[difficulty]

    last_letter = session["last_letter"]
    used_words = session["used_words"]

    prompt = f"""
    You are playing an English word-chain game.

    Rules:
    - Generate exactly ONE real English word.
    - Word length must be between {min_length} and {max_length}.
    - The word must not be in this list: {used_words}.
    - Return ONLY the word, without explanation.
    """

    if last_letter:
        prompt += f"\n- The word must start with '{last_letter}'."

    if difficulty == "hard":
        prompt += "\n- The word must NOT end with 's'."

    response = llm.invoke(prompt)

    content = response.content

    if isinstance(content, list):
        # Extract text from content blocks (e.g., [{'type': 'text', 'text': 'apple'}])
        text = "".join(
            block["text"] if isinstance(block, dict) and "text" in block else str(block)
            for block in content
        )
    else:
        text = str(content)

    return text.strip().lower()