# 🤖 Gemini Terminal AI Chatbot

A lightweight, interactive command-line AI chatbot powered by Google's **Gemini API** (`google-genai` SDK). This project enables stateful, multi-turn conversations directly in your terminal with support for custom system instructions to tailor the AI's persona and behavior.

---

## 📖 Project Overview

`Agent.py` serves as a straightforward conversational agent that maintains context throughout a chat session. 

### Key Features
* **Multi-Turn Conversations:** Uses the `client.chats` interface to remember previous messages in the session, allowing for natural follow-up questions.
* **Customizable Persona:** Dynamically loads a `prompt.txt` file to set the AI's system instructions (e.g., coding assistant, tutor, or customer support bot), falling back gracefully to a default assistant persona if the file is missing.
* **Lightweight & Fast:** Built with minimal overhead using the `gemini-3.5-flash-lite` model for rapid terminal responses.
* **Clean Exit Handling:** Type `exit` or `quit` at any time to cleanly terminate the session.

---

## 🛠️ Prerequisites & Dependencies

Before running the project, ensure you have the following:

1. **Python 3.9 or higher** installed on your system.
2. **Google Gemini API Key:** You can generate a free API key from [Google AI Studio](https://aistudio.google.com/).
3. **Google GenAI SDK:** The official Python library required to interact with Gemini models.

---

## 🚀 Step-by-Step Setup Guide

Follow these steps to clone and run the chatbot on your local machine:

### Step 1: Clone the Repository
Open your terminal or command prompt and clone this repository to your local machine:
```bash
git clone <your-repository-url>
cd <your-repository-folder>
```

### Step 2: Set Up a Virtual Environment (Recommended)
Create and activate a virtual environment to keep dependencies isolated:

* **Windows:**
  ```bash
  python -m venv venv
  venv\Scripts\activate
  ```
* **macOS / Linux:**
  ```bash
  python3 -m venv venv
  source venv/bin/activate
  ```

### Step 3: Install Required Dependencies
Install the official Google GenAI SDK using `pip`:
```bash
pip install google-genai
```

### Step 4: Configure Your API Key & System Prompt
Currently, `Agent.py` looks for your API key and optional system prompt at specific local paths (`D:\Agent-bots\gemini.txt` and `D:\Agent-bots\prompt.txt`). 

To run this on your own system, either create that directory structure or update the file paths in `Agent.py` to point to local files in your project folder:

1. **Create `gemini.txt`:** Paste your Gemini API key inside this file (with no extra spaces or quotes).
2. **Create `prompt.txt` (Optional):** Write custom instructions for how you want the AI to behave (e.g., *"You are a sarcastic pirate"* or *"You are an expert Python tutor"*). If omitted, the bot will use a standard helpful assistant prompt.
3. **Update `Agent.py` paths** (if storing files in the same folder as the script):
   ```python
   # Update these lines in Agent.py to use relative paths:
   with open("gemini.txt", "r", encoding="utf-8") as f:
       api_key = f.read().strip()

   prompt_path = "prompt.txt"
   ```

> **⚠️ Security Note:** Never commit your `gemini.txt` file containing your actual API key to a public GitHub repository. Add `gemini.txt` to your `.gitignore` file.

### Step 5: Run the Chatbot
Start the application by running:
```bash
python Agent.py
```

Once you see `Agent ready. Type 'exit' to quit.`, start typing your messages!

---

## 💬 Example Usage

```text
Note: prompt.txt not found, using default prompt.

Agent ready. Type 'exit' to quit.

You: Hello! Who are you?
Agent: Hello! I am a helpful AI assistant powered by Gemini. How can I help you today?

You: Give me 3 quick tips for writing clean Python code.
Agent: Here are three quick tips:
1. Follow PEP 8 naming conventions (use snake_case for variables and functions).
2. Keep functions small and focused on doing one thing well.
3. Use meaningful variable names instead of single letters.

You: exit
Bye!
```
