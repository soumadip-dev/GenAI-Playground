import os
import random

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import SummarizationMiddleware, PIIMiddleware

# Load environment variables from the .env file
load_dotenv()

# Get and verify the Gemini API key
gemini_api_key = os.getenv("GEMINI_API_KEY")

if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY environment variable is missing in .env file.")

# LLM configuration
gemini_model_name = "gemini-3.5-flash-lite"

# Initialize the Gemini LLM
llm = ChatGoogleGenerativeAI(
    model=gemini_model_name,
    temperature=0.5,
    google_api_key=gemini_api_key,
)


# Tool 1: Weather
@tool
def get_weather(city: str) -> str:
    """Get the current weather information for a given city."""

    print("[Weather Tool Called]")

    return f"The weather in {city} is 28°C and sunny."


# Tool 2: Motivational Quote
@tool
def get_motivational_quote() -> str:
    """Provide a random motivational quote."""

    print("[Motivational Quote Tool Called]")

    motivational_quotes = [
        "Believe in yourself!",
        "Never give up on your dreams.",
        "Great things take time.",
        "Success starts with consistency.",
    ]

    return random.choice(motivational_quotes)


# Create the agent
agent = create_agent(
    model=llm,
    tools=[
        get_weather,
        get_motivational_quote,
    ],
    system_prompt="""
You are a helpful assistant.

Rules:
- Use get_weather whenever the user asks about the weather.
- Use get_motivational_quote whenever the user asks for motivation or a quote.
- For all other questions, answer normally.
- Keep your answers short and simple.
- When a tool is called, return its exact output without modifying or adding anything.
""",
    checkpointer=InMemorySaver(),
    middleware=[
        SummarizationMiddleware(
            model=llm,
            trigger=("tokens", 4000),
            keep=("messages", 20),
        ),
        PIIMiddleware("email", strategy="redact", apply_to_input=True),
        PIIMiddleware("credit_card", strategy="mask", apply_to_input=True),
    ],
)


while True:
    user_query = input("You: ")

    if user_query == "exit":
        break

    agent_response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_query,
                }
            ]
        },
        {"configurable": {"thread_id": "user_1"}},
    )

    ans = agent_response["messages"][-1].content

    print("AI: ", ans)
