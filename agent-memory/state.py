def create_state(user_request, max_steps=5):
    return {
        "user_request": user_request,
        "tasks": [],
        "current_task": None,
        "current_step": 0,
        "max_steps": max_steps,
        "actions": [],
        "observations": [],
        "results": [],
        "memories": [],
        "finished": False,
        "final_answer": "",
    }


def add_task(state, task):
    state["tasks"].append({"task": task, "status": "pending"})


def complete_task(state, task):

    # Normalize the task received from the planner.
    # This makes the comparison tolerant of:
    # "Generate password"
    # "generate password"
    # "generate_password"

    normalized_task = task.strip().lower().replace("_", " ")

    for item in state["tasks"]:
        normalized_existing_task = item["task"].strip().lower().replace("_", " ")

        if normalized_existing_task == normalized_task:
            item["status"] = "completed"

            return True

    return False


## Add an action performned on user request
def add_action(state, action):
    state["actions"].append(action)


# Record observation to state with what action was performed with observation and step
def record_observation(state, action, observation):
    state["observations"] = {
        "step": state["current_step"],
        "action": action,
        "observation": observation,
    }


def add_result(state, result):
    state["results"].append(result)


# This method we will test to set if its logic is same as get_pending_task
def get_pendings_tasks(state):
    for item in state["tasks"]:
        if item["status"] == "pending":
            return item["task"]


def get_pending_tasks(state):
    return [item["task"] for item in state["tasks"] if item["status"] == "pending"]


def all_tasks_completed(state):
    return all(item["status"] == "completed" for item in state["tasks"])


def next_step(state):
    state["current_step"] += 1


def add_memory(state, memory):
    state["memories"].append("memory")


def can_continue(state):
    return not state["finished"] and state["current_step"] < state["max_steps"]


def finish(state, answer):
    state["finished"] = True
    state["final_answer"] = answer
