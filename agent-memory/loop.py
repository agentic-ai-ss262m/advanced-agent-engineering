from memory import save_memory, save_semantic_memory, search_semantic_memories
from memory_extractor import memory_extractor
from state import *
from task_planner import task_decompose


def parse_decision(decision):

    task = None
    tool = None

    # Handle the normal two-line format
    for line in decision.splitlines():
        line = line.strip()

        if line.startswith("TASK:"):
            task = line[5:].strip()

        elif line.startswith("TOOL:"):
            tool = line[5:].strip()

    # Handle the case where the LLM puts
    # TASK and TOOL on the same line.
    if task and "TOOL:" in task:
        parts = task.split("TOOL:", 1)

        task = parts[0].strip()

        if not tool:
            tool = parts[1].strip()

    return task, tool


async def run_agent_loop(
    user_request, planner, execute_action, format_answer, tools, client
):
    state = create_state(user_request)

    # --------------------------------
    # Step 1: Search in existing stored memories
    # --------------------------------

    memories = search_semantic_memories(user_request, top_k=3)

    for memory in memories:
        add_memory(state, memory)

    # --------------------------------
    # Step 1: Decompose the goal
    # --------------------------------

    # Break the user's request into tasks
    planned_tasks = task_decompose(user_request)

    # Store the tasks in the state
    for task in planned_tasks:
        add_task(state, task)

    print("\n Task Plan")
    print("----------------")

    for item in state["tasks"]:
        print("-", item["task"])

    # While can_continue: "This is the heart of our agent.“
    while can_continue(state):
        # --------------------------------
        # Check whether all tasks are done
        # --------------------------------

        if all_tasks_completed(state):
            print(f"\n--- Step {state['current_step'] + 1} ---")
            print("Planner decision : ")
            print("TASK : FINISH")

            answer = format_answer(state)

            finish(state, answer)

            break

        print(f"\n--- Step {state['current_step'] + 1} ---")

        # --------------------------------
        # Ask planner for next task
        # --------------------------------

        decision = planner(state, tools)

        print("Planner decision : ")

        print(decision)

        # --------------------------------
        # Check FINISH
        # --------------------------------

        if decision.strip().upper() == "FINISH":
            answer = format_answer(state)
            finish(state, answer)
            save_memory(user_request, answer)
            fact = memory_extractor(user_request, answer)
            if fact != "NONE":
                save_semantic_memory(fact)
            break

        # --------------------------------
        # Extract task and tool
        # --------------------------------

        task, tool = parse_decision(decision)

        if not task or not tool:
            add_result(state, "Invalid planner decision")

            next_step(state)
            continue

        state["current_task"] = task

        # --------------------------------
        # Execute tool
        # --------------------------------

        observation = await execute_action(state, tool, client)

        # print("Observation:", observation)

        # --------------------------------
        # Update state
        # --------------------------------

        add_action(state, tool)

        # We remember what happened.
        record_observation(state, tool, observation)

        add_result(state, observation)

        # --------------------------------
        # Mark task complete
        # --------------------------------

        if not observation.lower().startswith("error"):
            complete_task(state, task)
        else:
            add_result(
                state, "The previous action failed. The planner must reconsider."
            )

        # We move next step
        next_step(state)

    return state
