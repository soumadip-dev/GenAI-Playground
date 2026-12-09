from langchain_core.tools import tool
from database import LocalSession, TaskModel

from datetime import datetime, date

# ==============================
# HELPER FUNCTIONS
# ==============================


def parse_due_date(due_date: str | None) -> date | None:
    """Convert DD-MM-YYYY string into Python date object."""

    if due_date is None or not due_date.strip():
        return None

    try:
        return datetime.strptime(due_date.strip(), "%d-%m-%Y").date()
    except ValueError:
        raise ValueError("Invalid due date. Use DD-MM-YYYY format.")


def validate_status(status: str) -> str:
    """Validate task status."""

    status = status.lower().strip()

    if status not in ["pending", "in_progress", "done"]:
        raise ValueError("Status must be pending, in_progress, or done.")

    return status


def validate_priority(priority: str) -> str:
    """Validate task priority."""

    priority = priority.lower().strip()

    if priority not in ["low", "medium", "high"]:
        raise ValueError("Priority must be low, medium, or high.")

    return priority


# ==============================
# 1. CREATE TASK
# ==============================


@tool
def create_todo(
    title: str, description: str, priority: str = "medium", due_date: str | None = None
) -> dict:
    """Create a new todo task in the database.

    Args:
        title: Task title (required).
        description: Task description (required).
        priority: Task priority (low, medium, high). Default medium.
        due_date: Due date in DD-MM-YYYY format (optional).
    """

    print("[CREATE TODO TOOL CALLED]")
    session = LocalSession()

    try:
        if not title or not title.strip():
            raise ValueError("Task title cannot be empty.")

        if not description or not description.strip():
            raise ValueError("Task description cannot be empty.")

        task_priority = validate_priority(priority)
        task_due_date = parse_due_date(due_date)

        todo = TaskModel(
            title=title.strip(),
            description=description.strip(),
            priority=task_priority,
            due_date=task_due_date,
            status="pending",
            created_at=datetime.now(),
        )

        session.add(todo)
        session.commit()
        session.refresh(todo)

        return {
            "success": True,
            "message": "Task created successfully.",
            "task": todo.to_dict(),
        }

    except Exception as e:
        session.rollback()

        return {"success": False, "message": str(e)}

    finally:
        session.close()


# ==============================
# 2. LIST ALL TASKS
# ==============================


@tool
def list_todos(status: str | None = None, priority: str | None = None) -> dict:
    """Get all todo tasks with optional filters.

    Args:
        status: Optional status filter (pending, in_progress, done, or all).
        priority: Optional priority filter (low, medium, high, or all).
    """

    print("[GET ALL TODO TOOL CALLED]")
    session = LocalSession()

    try:
        query = session.query(TaskModel)

        # Filter by status
        if status and status.lower().strip() != "all":
            task_status = validate_status(status)
            query = query.filter(TaskModel.status == task_status)

        # Filter by priority
        if priority and priority.lower().strip() != "all":
            task_priority = validate_priority(priority)
            query = query.filter(TaskModel.priority == task_priority)

        todos = query.order_by(TaskModel.id.desc()).all()

        return {
            "success": True,
            "total_tasks": len(todos),
            "tasks": [todo.to_dict() for todo in todos],
        }

    except Exception as e:
        return {"success": False, "message": str(e)}

    finally:
        session.close()


# ==============================
# 3. UPDATE TASK
# ==============================


@tool
def update_todo(
    todo_id: int,
    title: str | None = None,
    description: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    due_date: str | None = None,
) -> dict:
    """Update an existing todo task by its ID.

    Only provide the fields you want to change.
    Fields set to None remain unchanged.

    Args:
        todo_id: ID of the task to update (required).
        title: New task title (optional).
        description: New task description (optional).
        status: New status (pending, in_progress, done).
        priority: New priority (low, medium, high).
        due_date: New due date in DD-MM-YYYY format.
                  Pass an empty string to remove the due date.
    """

    print("[UPDATE TODO TOOL CALLED]")
    session = LocalSession()

    try:
        todo = session.get(TaskModel, todo_id)

        if not todo:
            return {"success": False, "message": f"Task with ID {todo_id} not found."}

        # Update title
        if title is not None:
            if not title.strip():
                raise ValueError("Task title cannot be empty.")

            todo.title = title.strip()

        # Update description
        if description is not None:
            if not description.strip():
                raise ValueError("Task description cannot be empty.")

            todo.description = description.strip()

        # Update status
        if status is not None:
            todo.status = validate_status(status)

        # Update priority
        if priority is not None:
            todo.priority = validate_priority(priority)

        # Update due date
        if due_date is not None:
            todo.due_date = parse_due_date(due_date)

        session.commit()
        session.refresh(todo)

        return {
            "success": True,
            "message": "Task updated successfully.",
            "task": todo.to_dict(),
        }

    except Exception as e:
        session.rollback()

        return {"success": False, "message": str(e)}

    finally:
        session.close()


# ==============================
# 4. DELETE TASK
# ==============================


@tool
def delete_todo(todo_id: int) -> dict:
    """Permanently delete a todo task by its ID.

    Args:
        todo_id: ID of the task to delete (required).
    """

    print("[DELETE TODO TOOL CALLED]")
    session = LocalSession()

    try:
        todo = session.get(TaskModel, todo_id)

        if not todo:
            return {"success": False, "message": f"Task with ID {todo_id} not found."}

        task_title = todo.title

        session.delete(todo)
        session.commit()

        return {
            "success": True,
            "message": "Task deleted successfully.",
            "deleted_task": {"id": todo_id, "title": task_title},
        }

    except Exception as e:
        session.rollback()

        return {"success": False, "message": str(e)}

    finally:
        session.close()


ALL_TOOLS = [create_todo, list_todos, update_todo, delete_todo]
