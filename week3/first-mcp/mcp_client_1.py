import asyncio
from pathlib import Path

from fastmcp import Client

async def main():
    # Point the client at your server file
    server_path = Path(__file__).with_name("my_server.py")
    client = Client(server_path)
      
    # Connect to the server  
    async with client:
        # List available tools
        tools = await client.list_tools()
        print("Available tools:")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")

        print("\n" + "=" * 50 + "\n")

        # Call the weather tool
        result = await client.call_tool(
            "get_weather",
            {"city": "Tokyo"}
        )
        print(f"Weather result: {result.data}")

if __name__ == "__main__":
    asyncio.run(main())