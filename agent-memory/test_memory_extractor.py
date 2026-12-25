from memory_extractor import memory_extractor


memory = memory_extractor(
    "What is the current time?",
    "The current time is 07:40 AM",
)

print("Extracted Memory:")
print(memory)
