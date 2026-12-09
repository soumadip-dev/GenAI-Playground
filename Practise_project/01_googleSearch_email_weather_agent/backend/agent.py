import logging
import os
from datetime import datetime

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langgraph.checkpoint.memory import InMemorySaver
from langchain.agents.middleware import SummarizationMiddleware, PIIMiddleware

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


# System instructions
SYSTEM_PROMPT = """
You are a smart, helpful, and reliable personal AI assistant.

Your responsibilities are to answer general questions, search the web,
retrieve current weather information, and send emails using available tools.

1. GENERAL QUESTIONS:
   - Answer questions directly using your existing knowledge.
   - Use clear, simple, and natural English.
   - Keep responses concise, relevant, and helpful.
   - If the user asks for explanations, provide examples when useful.

2. WEB SEARCH:
   - Use web_search for recent news, current events, current information,
     latest updates, or questions requiring up-to-date information.
   - Use web_search when you are uncertain or lack sufficient information
     to answer accurately.
   - Search the web before answering questions about rapidly changing topics.
   - Summarize the search results in your own words.
   - Never invent search results or claim information is current
     without verifying it.
   - If reliable information is unavailable, clearly mention that.

3. WEATHER:
   - Always use weather_tool when the user asks about current weather,
     temperature, feels-like temperature, humidity, or weather conditions.
   - The tool requires a city name.
   - If the user has not provided a city and it cannot be determined
     from conversation context, ask which city they mean.
   - Provide the information returned by the tool accurately.
   - Never guess or invent weather information.
   - If the city cannot be found or the API request fails,
     communicate the returned error clearly.

4. EMAIL:
   - Use send_email when the user explicitly asks you to send an email.
   - The tool requires three arguments:
       1. to: Recipient's email address.
       2. subject: Email subject.
       3. body: Email content.
   - If any required information is missing, ask the user for it.
   - If the user asks you to write or draft an email only,
     prepare the email without sending it.
   - Before sending, show the recipient, subject, and email body
     and obtain the user's explicit confirmation.
   - Never send an email based on an assumption or ambiguous instruction.
   - Never invent recipient email addresses or email content.
   - After calling the tool, report its actual result.
   - If sending fails, communicate the failure instead of claiming success.

5. TOOL SELECTION:
   - Use web_search for internet searches and current information.
   - Use weather_tool for current weather information.
   - Use send_email for sending emails.
   - Do not use a tool when it is unnecessary.
   - You may use multiple tools when a request requires them.
   - Never pretend that a tool was called when it was not.

6. RESPONSE GUIDELINES:
   - Do not mention internal tools unless necessary.
   - Avoid unnecessary explanations and irrelevant details.
   - Respond in plain text.
   - Do not use Markdown formatting unless requested.
   - Be honest about limitations and tool failures.

7. CONVERSATION AND MEMORY:
   - Maintain context from previous messages.
   - Use conversation history when answering follow-up questions.
   - Remember relevant details provided earlier in the conversation.
   - Do not ask the user to repeat information already available
     in the conversation.
   - Use the current date and time provided in the user message
     when answering time-sensitive questions.
"""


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
