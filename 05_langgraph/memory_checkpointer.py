import os
from typing import Annotated

from dotenv import load_dotenv
from pydantic import BaseModel

from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.postgres import PostgresSaver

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


# Define Graph State
class ChatState(BaseModel):
    messages: Annotated[list, add_messages]


# Define chatbot node
def chat_bot(state: ChatState):
    response = llm.invoke(state.messages)
    state.messages = [response]
    return state


# Build Graph
graph = StateGraph(ChatState)

graph.add_node("chat_bot", chat_bot)

graph.add_edge(START, "chat_bot")
graph.add_edge("chat_bot", END)


# Use PostgresSaver as a context manager
with PostgresSaver.from_conn_string(DB_URI) as checkpointer:

    # Create required database tables
    checkpointer.setup()

    # Compile Graph
    final_graph = graph.compile(checkpointer=checkpointer)

    # Execute Graph
    res = final_graph.invoke(
        {"messages": [HumanMessage(content="greet me with my name")]},
        {"configurable": {"thread_id": "1"}},
    )

    # Extract response
    ans = res["messages"][-1].content

    print(ans)
