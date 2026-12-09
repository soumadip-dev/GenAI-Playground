import logging
import os
from datetime import datetime

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import SummarizationMiddleware, PIIMiddleware

from prompt import SYSTEM_PROMPT

from tools import ALL_TOOLS

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
MODEL_NAME = os.getenv("MODEL_NAME", "openai/gpt-oss-120b")

if not GROQ_API_KEY:
    raise ValueError("Missing GROQ_API_KEY")


# Initialize the language model
llm = ChatGroq(
    model=MODEL_NAME,
    temperature=0.5,
)


# Initialize conversation memory
memory = InMemorySaver()


# Create the agent once and reuse it across requests
agent = create_agent(
    model=llm,
    tools=ALL_TOOLS,
    system_prompt=SYSTEM_PROMPT,
    checkpointer=memory,
    middleware=[
        SummarizationMiddleware(
            model=llm,
            trigger=("tokens", 4000),
            keep=("messages", 20),
        ),
        PIIMiddleware("credit_card", strategy="mask", apply_to_input=True),
    ],
)


def generate(user_message: str, thread_id: str) -> str:
    """Generate an assistant response while maintaining conversation history.

    Args:
        user_message: The user's input message.
        thread_id: Unique identifier for the conversation.

    Returns:
        The assistant's response.
    """
    if not user_message.strip():
        raise ValueError("User message cannot be empty.")

    if not thread_id.strip():
        raise ValueError("Thread ID cannot be empty.")

    current_datetime = (
        datetime.now().astimezone().strftime("%a, %d %b %Y %I:%M:%S %p %Z")
    )

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    try:
        response = agent.invoke(
            {
                "messages": [
                    {
                        "role": "user",
                        "content": (
                            f"Current date and time: {current_datetime}\n\n"
                            f"User request: {user_message}"
                        ),
                    }
                ]
            },
            config=config,
        )

        return response["messages"][-1].content

    except Exception:
        logger.exception("Failed to generate agent response.")
        raise
