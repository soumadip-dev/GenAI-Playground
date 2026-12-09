from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from agent import generate
from database import init_db

# ==============================
# DATABASE INITIALIZATION
# ==============================


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database tables when the application starts."""

    print("Initializing database...")

    init_db()

    print("Database initialized successfully!")

    yield

    print("Application shutting down...")


# ==============================
# FASTAPI APPLICATION
# ==============================

app = FastAPI(
    title="AI Personal Assistant",
    description="A LangChain-powered chatbot with web search and tool calling.",
    version="1.0.0",
    lifespan=lifespan,
)


# ==============================
# CORS CONFIGURATION
# ==============================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==============================
# REQUEST SCHEMA
# ==============================


class ChatRequest(BaseModel):
    """Request schema for the chat endpoint."""

    message: str
    thread_id: str


# ==============================
# ROOT ENDPOINT
# ==============================


@app.get("/")
def read_root():
    """Check whether the API is running."""

    return {"message": "Welcome to AI Personal Assistant!"}


# ==============================
# CHAT ENDPOINT
# ==============================


@app.post("/chat")
def chat(payload: ChatRequest):
    """Generate an assistant response for the given conversation."""

    if not payload.thread_id.strip():
        raise HTTPException(
            status_code=400,
            detail="Thread ID cannot be empty.",
        )

    if not payload.message.strip():
        raise HTTPException(
            status_code=400,
            detail="Message cannot be empty.",
        )

    print(f"Thread ID: {payload.thread_id}")
    print(f"Message: {payload.message}")

    try:
        reply = generate(
            user_message=payload.message,
            thread_id=payload.thread_id,
        )

        return {
            "reply": reply or "No response generated.",
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Something went wrong while generating the response.",
        )
