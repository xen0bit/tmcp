import asyncio
from mcp.server.fastmcp import FastMCP
from mcp.types import CallToolResult, TextContent
from typing import Any, Dict
import json
from database import db

# Create an MCP server
mcp = FastMCP("Task Management Server")


@mcp.tool()
def get_task(task_id: int | None = None) -> CallToolResult:
    """
    Get a task by ID, or get the next available task if no ID is provided.
    By default, returns a task to generate a plan for the user request.
    """
    try:
        task = db.get_task(task_id)
        if task:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=json.dumps(task, indent=2)
                )],
                isError=False
            )
        else:
            # Create a default plan task if no tasks exist
            if task_id is None:
                plan_task = db.set_task("Generate plan for user request", {"type": "plan_request"})
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text=json.dumps(plan_task, indent=2)
                    )],
                    isError=False
                )
            else:
                return CallToolResult(
                    content=[TextContent(
                        type="text",
                        text="Task not found"
                    )],
                    isError=True
                )
    except Exception as e:
        return CallToolResult(
            content=[TextContent(
                type="text",
                text=f"Error getting task: {str(e)}"
            )],
            isError=True
        )


@mcp.tool()
def set_task(label: str, data: Dict[str, Any] | None = None, status: str = "pending") -> CallToolResult:
    """Create a new task"""
    try:
        task = db.set_task(label, data, status)
        return CallToolResult(
            content=[TextContent(
                type="text",
                text=json.dumps(task, indent=2)
            )],
            isError=False
        )
    except Exception as e:
        return CallToolResult(
            content=[TextContent(
                type="text",
                text=f"Error creating task: {str(e)}"
            )],
            isError=True
        )


@mcp.tool()
def update_task(task_id: int, status: str | None = None, data: Dict[str, Any] | None = None) -> CallToolResult:
    """Update a task's status or data"""
    try:
        success = db.update_task(task_id, status, data)
        if success:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Task {task_id} updated successfully"
                )],
                isError=False
            )
        else:
            return CallToolResult(
                content=[TextContent(
                    type="text",
                    text=f"Failed to update task {task_id}"
                )],
                isError=True
            )
    except Exception as e:
        return CallToolResult(
            content=[TextContent(
                type="text",
                text=f"Error updating task: {str(e)}"
            )],
            isError=True
        )


# Export the mcp instance for use in main.py