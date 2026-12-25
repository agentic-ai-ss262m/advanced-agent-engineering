from task_planner import task_decompose

user_request = (
    "Get the current time, generate a secure password, roll a dice and explain python."
)

tasks = task_decompose(user_request)

print("Generated tasks : ")

for task in tasks:
    print(task)
