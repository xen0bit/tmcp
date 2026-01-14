# TMCP - Task Management Control Plane

A Python-based server that uses SQLite to manage a graph of dependent tasks, allowing a model to create plans and iterate through tasks without context switching.

## Features

- SQLite-based task graph storage
- Task dependency management
- Tool calls for task manipulation:
  - `get_task`: Retrieve tasks for processing
  - `set_task`: Create new tasks
  - `update_task`: Update task status
  
## Installation

```bash
uv sync
```

## Usage

To run the server:

```bash
uv run python main.py
```

The server will start and listen for MCP connections via stdio.

## Testing

To run the test client:

```bash
uv run python test_client.py
```

## Available Tools

### get_task
Retrieve a task by ID, or get the next available task if no ID is provided.

Arguments:
- `task_id` (optional): Task ID to retrieve

### set_task
Create a new task.

Arguments:
- `label`: Task label
- `data` (optional): Task data as a dictionary
- `status` (optional): Task status (default: "pending")

### update_task
Update a task's status or data.

Arguments:
- `task_id`: Task ID to update
- `status` (optional): New task status
- `data` (optional): New task data as a dictionary

## Database Schema

Tasks are stored in an SQLite database with the following schema:

- `nodes` table: Stores tasks with id, label, status, data, and timestamps
- `edges` table: Stores dependencies between tasks