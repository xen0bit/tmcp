#!/usr/bin/env python3
"""
Demo script showing how to use the Task Management Control Plane server
"""

import asyncio
import json
from mcp import ClientSession
from mcp.client.stdio import stdio_client, StdioServerParameters

async def demo():
    """Demonstrate the TMCP server functionality"""
    # Create server parameters for stdio connection
    server_params = StdioServerParameters(
        command="uv",
        args=["run", "python", "main.py"],
        env={}
    )
    
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()
            print("✓ Connected to TMCP server")
            
            # List available tools
            tools = await session.list_tools()
            print(f"✓ Available tools: {[tool.name for tool in tools.tools]}")
            
            # Create a plan task (this is what get_task does by default)
            print("\n1. Creating a plan task...")
            result = await session.call_tool("set_task", {
                "label": "Generate plan for user request",
                "data": {"type": "plan_request", "request": "Help me organize a birthday party"},
                "status": "pending"
            })
            plan_task = json.loads(result.content[0].text)
            print(f"   Created task: {plan_task['label']}")
            
            # Create some subtasks
            print("\n2. Creating subtasks...")
            subtasks = []
            for i, task_desc in enumerate([
                "Choose a venue",
                "Create guest list", 
                "Order decorations",
                "Plan menu"
            ]):
                result = await session.call_tool("set_task", {
                    "label": task_desc,
                    "data": {"parent_task": plan_task["id"]},
                    "status": "pending"
                })
                task = json.loads(result.content[0].text)
                subtasks.append(task)
                print(f"   Created: {task['label']} (ID: {task['id']})")
            
            # Get the next task to work on
            print("\n3. Getting next task...")
            result = await session.call_tool("get_task", {})
            task = json.loads(result.content[0].text)
            print(f"   Next task: {task['label']} (ID: {task['id']})")
            
            # Mark the task as completed
            print("\n4. Completing task...")
            result = await session.call_tool("update_task", {
                "task_id": task["id"],
                "status": "completed",
                "data": {"completed_at": "2026-01-13", "notes": "Venue booked successfully"}
            })
            print(f"   {result.content[0].text}")
            
            # Check the updated task
            result = await session.call_tool("get_task", {"task_id": task["id"]})
            updated_task = json.loads(result.content[0].text)
            print(f"   Updated task status: {updated_task['status']}")
            
            print("\n✓ Demo completed successfully!")

if __name__ == "__main__":
    asyncio.run(demo())