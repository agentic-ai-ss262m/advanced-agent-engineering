import os

from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()

# Create AI client
client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


### Returns the tool name and description in string format by taking tools as input ###
def build_tools_description(tools):
    descriptions = ""

    for tool in tools:
        descriptions += f"""
Tool: 
{tool.name}

Description:
{tool.description}
-----------------------------
"""
    return descriptions


### LLM returns the tool name after taking user input and tools description as string
def planner(state, tools):
    tool_descriptions = build_tools_description(tools)

    prompt = f"""
You are an AI Planner.

You job is to decide ONLY the next action.

User request:

{state["user_request"]}

Completed actions:

{state["actions"]}

Previous observations:

{state["observations"]}

Available Tools

{tool_descriptions}

Rules:

1. Choose only ONE next action.
2. Never repeat an action that has already been completed.
3. Use the observations to decide what is still required.
4. If the user's request has been completely satisfied, return FINISH.
5. Return ONLY the tool name or FINISH.
6. Do not explain your answer.

Next action:
"""
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {"role": "system", "content": "You are an AI Planner"},
            {"role": "user", "content": prompt},
        ],
    )

    tool_name = response.choices[0].message.content
    return tool_name.strip()
