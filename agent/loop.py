from state import (
    add_action,
    can_continue,
    create_state,
    finsh,
    next_step,
    record_observation,
)


async def run_agent_loop(
    user_request, planner, execute_action, format_answer, tools, client
):
    state = create_state(user_request)

    # While can_continue: "This is the heart of our agent.“
    while can_continue(state):
        # The planner decides what to do next.
        action = planner(state, tools)

        print("Planner selected : ", action)

        if action == "FINISH":
            answer = format_answer(state)
            finsh(state, answer)
            break

        # We execute that action.
        observation = await execute_action(state, action, client)

        # We add that action in state
        add_action(state, action)

        # We remember what happened.
        record_observation(state, action, observation)

        # We move next step
        next_step(state)

    return state
