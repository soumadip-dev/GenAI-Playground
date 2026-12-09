import random

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import SummarizationMiddleware, PIIMiddleware

# Load environment variables
load_dotenv()


# Initialize the language model
MODEL_NAME = "groq:openai/gpt-oss-120b"

llm = init_chat_model(
    MODEL_NAME,
    temperature=0.5,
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

    config = {"configurable": {"thread_id": "user_1"}}

    agent_response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": user_query,
                }
            ]
        },
        config=config,
    )

    ans = agent_response["messages"][-1].content

    print("AI: ", ans)
