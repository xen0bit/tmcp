#!/usr/bin/env python3
"""
Test client for the Task Management Control Plane server
"""

import asyncio
import json
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters
import os

async def test_server():
    """Test the TMCP server functionality"""
    # Create server parameters for stdio connection
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "main.py"],
        env={}
    )
    
    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                # Initialize the connection
                await session.initialize()
                print("Connected to TMCP server")
                
                # List available tools
                tools = await session.list_tools()
                print(f"Available tools: {[tool.name for tool in tools.tools]}")
                
                # Test set_task
                print("\n--- Testing set_task ---")
                result = await session.call_tool("set_task", {
                    "label": "Test task",
                    "data": {"description": "This is a test task"},
                    "status": "pending"
                })
                print(f"Set task result: {result.content[0].text}")
                
                # Parse the task ID from the result
                task_info = json.loads(result.content[0].text)
                task_id = task_info["id"]
                
                # Test get_task with specific ID
                print("\n--- Testing get_task with ID ---")
                result = await session.call_tool("get_task", {"task_id": task_id})
                print(f"Get task result: {result.content[0].text}")
                
                # Test get_task without ID (should get the same task)
                print("\n--- Testing get_task without ID ---")
                result = await session.call_tool("get_task", {})
                print(f"Get task result: {result.content[0].text}")
                
                # Test update_task
                print("\n--- Testing update_task ---")
                result = await session.call_tool("update_task", {
                    "task_id": task_id,
                    "status": "completed",
                    "data": {"description": "This task is now completed"}
                })
                print(f"Update task result: {result.content[0].text}")
                
                # Verify the update
                print("\n--- Verifying update ---")
                result = await session.call_tool("get_task", {"task_id": task_id})
                print(f"Updated task: {result.content[0].text}")
                
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    asyncio.run(test_server())