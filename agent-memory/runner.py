import asyncio
import os

from answer import format_answer
from dotenv import load_dotenv
from executor import execute_action
from loop import run_agent_loop
from mcp_client import connect, disconnect, discover_tools
from memory import create_database
from openai import OpenAI
from planner import planner

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


async def main():
    create_database()
    client = await connect()

    tools = await discover_tools(client)

    print()
    print("Available Tools :")
    print("--------------------")

    for tool in tools:
        print(tool.name)

    user_request = input("\nUser : ")

    state = await run_agent_loop(
        user_request, planner, execute_action, format_answer, tools, client
    )

    print()
    print("Final answer: ")
    print("-------------------")
    print(state["final_answer"])

    await disconnect(client)


if __name__ == "__main__":
    asyncio.run(main())
