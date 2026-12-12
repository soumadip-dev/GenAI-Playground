import os
from typing import Annotated

from dotenv import load_dotenv
from pydantic import BaseModel

from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.prebuilt import tools_condition, ToolNode

# Load environment variables
load_dotenv()

MODEL_NAME = os.getenv("MODEL_NAME")
DB_URI = os.getenv("DB_CONNECTION")

if not MODEL_NAME:
    raise ValueError("MODEL_NAME is missing from environment variables.")

if not DB_URI:
    raise ValueError("DB_CONNECTION is missing from environment variables.")

# Initialize LLM
llm = ChatGroq(model=MODEL_NAME, temperature=0.5)


@tool
def weather_tool(city: str) -> str:
    """Get the current weather information for a given city.

    Args:
        city: The name of the city.

    Returns:
        Current temperature, feels-like temperature, humidity,
        and weather conditions.
    """
    print("[Weather Tool Called]")

    return (
        f"Weather in {city.title()}:\n"
        "Temperature: 28°C\n"
        "Feels Like: 30°C\n"
        "Humidity: 65%\n"
        "Conditions: Partly Cloudy"
    )


@tool
def calculate_tool(expression: str) -> str:
    """Calculate a mathematical expression using eval.

    Args:
        expression: The mathematical expression to calculate.

    Returns:
        The calculated result.
    """
    print("[Calculator Tool Called]")

    try:
        result = eval(expression)
        return f"Result: {result}"

    except Exception as e:
        return f"Calculation error: {e}"


# Define Graph State
class AgentState(BaseModel):
    messages: Annotated[list, add_messages]


tools = [weather_tool, calculate_tool]

llm_with_tools = llm.bind_tools(tools)


# Define chatbot node
def chat_bot(state: AgentState):
    response = llm_with_tools.invoke(state.messages)
    state.messages = [response]
    return state


tool_node = ToolNode(tools)

# Build Graph
graph = StateGraph(AgentState)

graph.add_node("chat_bot", chat_bot)
graph.add_node("tools", tool_node)

graph.add_edge(START, "chat_bot")
graph.add_conditional_edges("chat_bot", tools_condition)
graph.add_edge("tools", "chat_bot")
graph.add_edge("chat_bot", END)

# Use PostgresSaver as a context manager
with PostgresSaver.from_conn_string(DB_URI) as checkpointer:

    # Create required database tables
    checkpointer.setup()

    # Compile Graph
    final_graph = graph.compile(checkpointer=checkpointer)

    # Execute Graph
    res = final_graph.invoke(
        {"messages": [HumanMessage(content="what is the weather in capital of paschim banga")]},
        {"configurable": {"thread_id": "1"}},
    )

    # Extract response
    ans = res["messages"][-1].content

    print(ans)
