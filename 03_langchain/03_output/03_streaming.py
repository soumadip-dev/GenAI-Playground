import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Load environment variables from .env file
load_dotenv()


# Get and verify API key
gemini_api_key = os.getenv("GEMINI_API_KEY")

if not gemini_api_key:
    raise ValueError("GEMINI_API_KEY environment variable is missing in .env file.")


# LLM configuration
gemini_model_name = "gemini-3.5-flash-lite"


# Initialize LLM
llm = ChatGoogleGenerativeAI(
    model=gemini_model_name,
    temperature=0.5,
    google_api_key=gemini_api_key,
    streaming=True,
)

# =========================================================
# =========================================================

# Create an output parser that converts the LLM response into a plain string
output_parser = StrOutputParser()


# System prompt
system_prompt = """
You are a helpful chatbot.

Answer the user's query in a simple and easy-to-understand way.
Keep your response within 10 lines.
"""

# Create prompt template
prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system_prompt),
        ("human", "{query}"),
    ]
)


# Create the LCEL chain
chain = prompt | llm | output_parser

# Get User Input and Stream the Response

user_query = input("You: ")

response = chain.stream({"query": user_query})

print("\nBot: ", end="", flush=True)

# Stream the response chunk by chunk
for chunk in response:
    print(chunk, end="", flush=True)

print()
