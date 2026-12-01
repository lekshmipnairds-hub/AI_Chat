import os
from google import genai
from google.genai import types

# Load API key
with open(r"D:\Agent-bots\gemini.txt", "r", encoding="utf-8") as f:
    api_key = f.read().strip()

client = genai.Client(api_key=api_key)

# Load system prompt with fallback if file doesn't exist yet
prompt_path = r"D:\Agent-bots\prompt.txt"
if os.path.exists(prompt_path):
    with open(prompt_path, "r", encoding="utf-8") as f:
        system_prompt = f.read().strip()
else:
    system_prompt = "You are a helpful AI assistant."
    print(f"Note: {prompt_path} not found, using default prompt.\n")

chat = client.chats.create(
    model="gemini-3.5-flash-lite",
    config=types.GenerateContentConfig(
        system_instruction=system_prompt
    )
)

print("Agent ready. Type 'exit' to quit.\n")

while True:
    user_input = input("You: ").strip()
    if not user_input:
        continue
    if user_input.lower() in ["exit", "quit"]:
        print("Bye!")
        break

    response = chat.send_message(user_input)
    print("Agent:", response.text)
    print()