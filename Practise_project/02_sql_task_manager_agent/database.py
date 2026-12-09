import os

from datetime import date, datetime

from dotenv import load_dotenv
from sqlalchemy import create_engine, Column, Integer, String, Date, DateTime
from sqlalchemy.orm import sessionmaker, declarative_base

# Load environment variables
load_dotenv()

DB_CONNECTION = os.getenv("DB_CONNECTION")

if not DB_CONNECTION:
    raise ValueError("DB_CONNECTION is not set in the .env file")

# Database connection
engine = create_engine(DB_CONNECTION)

# Session factory
LocalSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for SQLAlchemy models
Base = declarative_base()


# Task model
class TaskModel(Base):
    """SQLAlchemy model representing a user task."""

    __tablename__ = "user_tasks"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)

    title = Column(String(200), nullable=False)

    description = Column(String(500), nullable=False)

    status = Column(
        String(20), default="pending", nullable=False
    )  # pending | in_progress | done

    priority = Column(
        String(20), default="medium", nullable=False
    )  # low | medium | high

    due_date = Column(Date, nullable=True)

    created_at = Column(DateTime, default=datetime.now, nullable=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "priority": self.priority,
            "due_date": self.due_date.isoformat() if self.due_date else None,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


# Initialize database tables
def init_db():
    Base.metadata.create_all(bind=engine)
