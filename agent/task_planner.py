import os

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(base_url=os.getenv("BASE_URL"), api_key=os.getenv("API_KEY"))


def task_decompose(user_request):
    prompt = f"""
You are an AI task planner. Break user's request into smaller tasks.

Rules:
1. Create only the tasks necessary to complete the request.
2. Put the tasks in correct execution order.
3. Each tasks should be of short action.
4. Return one task per line.
5. Do not number the tasks.
6. Do not explain anything.

User request:

{user_request}
"""
    response = client.chat.completions.create(
        model=os.getenv("MODEL"),
        messages=[
            {"role": "system", "content": "You are an AI Task planner."},
            {"role": "user", "content": prompt},
        ],
    )

    result = response.choices[0].message.content.strip()

    tasks = []

    for line in result.splitlines():
        line = line.strip()
        if line:
            tasks.append(line)

    return tasks


def add_task(state, task):
    state["tasks"].append({"task": task, "status": "pending"})


def complete_task(state, task):
    for item in state["tasks"]:
        if item["task"] == task:
            item["status"] = "completed"
            return


def get_pending_tasks(state):
    for item in state["tasks"]:
        if item["status"] == "pending":
            return item["task"]


def all_tasks_completed(state):
    return all(item["status"] == "completed" for item in state["tasks"])
