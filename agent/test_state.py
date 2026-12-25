from state import *

state = create_state("Generate a password and tell me current time.")

print("Initial state : \n", state)

add_action(state, "generate_password")

record_observation(state, "generate_password", "Password : X#8Lm4@P")

next_step(state)

print("\nState after first iteration.")

print(state)

finsh(state, "Password : X#8Lm4@P\nCurrent Time : 10:35 AM")

print("Final state")

print(state)
