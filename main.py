import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from server import mcp
import asyncio

def main():
    """Main entry point for the TMCP server"""
    print("Starting Task Management Control Plane server...")
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
