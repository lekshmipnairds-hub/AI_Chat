import csv
import datetime
import json
import os
import random
import time
from google import genai
from google.genai import errors, types

# --- 0. LOAD API KEY & PATHS ---
BASE_DIR = r"D:\Agent-bots"
KEY_FILE = os.path.join(BASE_DIR, "gemini.txt")
PROGRESS_FILE = os.path.join(BASE_DIR, "progress.json")
STUDY_LOG_FILE = os.path.join(BASE_DIR, "study_log.md")

with open(KEY_FILE, "r", encoding="utf-8") as f:
    api_key = f.read().strip()

client = genai.Client(api_key=api_key)

TIMER_END_TIMESTAMP = None  # Tracks active Stage 3 countdown deadline


# --- 1. TOOLS (Progress, Study Log, Timer & Local Dataset Generator) ---
def get_study_progress() -> str:
    """Reads the student's current PRT prep progress, active pillar, and coaching stage."""
    if not os.path.exists(PROGRESS_FILE):
        default_state = {
            "current_pillar": "SQL",
            "current_topic": "Subqueries (highest-paid per department)",
            "stage": "Guided stage (with hints)",
            "questions_completed_today": 0,
        }
        with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
            json.dump(default_state, f, indent=2)
        return json.dumps(default_state)

    with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
        return f.read()


def update_study_progress(pillar: str, topic: str, stage: str, questions_completed: int) -> str:
    """Updates the student's PRT progress after completing questions or advancing stages.

    Args:
        pillar: One of 'SQL', 'Python & Pandas', 'Machine Learning', or 'Power BI'.
        topic: Specific subtopic being practiced (e.g., 'Window Functions - ROW_NUMBER').
        stage: One of 'Guided stage (with hints)', 'Independent stage (no hints)', or 'Timed practical test'.
        questions_completed: Total number of questions completed in the current session.
    """
    state = {
        "current_pillar": pillar,
        "current_topic": topic,
        "stage": stage,
        "questions_completed_today": questions_completed,
    }
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    return f"Progress saved: {pillar} - {topic} ({stage})"


def log_session_summary(topics_covered: str, mistake_patterns: str, next_focus: str) -> str:
    """Appends a dated Markdown entry to study_log.md summarizing completed topics and mistakes to watch.

    Args:
        topics_covered: Summary of pillars/questions completed in this session.
        mistake_patterns: Specific traps or errors caught (e.g., 'integer division', 'missing GROUP BY column').
        next_focus: Exact topic and stage to start with in the next session.
    """
    today_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    entry = (
        f"\n## Session — {today_str}\n"
        f"- **Topics Covered:** {topics_covered}\n"
        f"- **Mistake Patterns / Traps Caught:** {mistake_patterns}\n"
        f"- **Next Session Focus:** {next_focus}\n"
        f"---\n"
    )
    with open(STUDY_LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry)
    return f"Logged session summary to {STUDY_LOG_FILE}."


def start_mini_test_timer(minutes: int) -> str:
    """Starts a countdown timer for a Stage 3 timed mini-test or full 3-hour mock PRT.

    Args:
        minutes: Duration of the test in minutes (e.g., 35 for SQL mini-test, 180 for full mock PRT).
    """
    global TIMER_END_TIMESTAMP
    TIMER_END_TIMESTAMP = time.time() + (minutes * 60)
    return f"Timer started for {minutes} minutes. Countdown is now visible on the student's prompt."


def stop_mini_test_timer() -> str:
    """Stops and clears the active mini-test countdown timer once the test finishes."""
    global TIMER_END_TIMESTAMP
    TIMER_END_TIMESTAMP = None
    return "Timer stopped and cleared."


def generate_practice_csv(dataset_type: str) -> str:
    """Generates a local CSV file in D:\\Agent-bots for Pandas, ML, or SSMS import practice.

    Args:
        dataset_type: Must be one of 'car_price' (for Pandas cleaning & ML regression),
                      'employees' (for SQL department/salary queries), or
                      'sales' (for SQL window functions & Power BI DAX).
    """
    dataset_type = dataset_type.lower().strip()

    if dataset_type == "car_price":
        filepath = os.path.join(BASE_DIR, "CarPrice_practice.csv")
        brands = ["toyota", "honda", "bmw", "audi", "hyundai", "maruti", "ford"]
        fuels = ["gas", "diesel"]
        body_styles = ["sedan", "hatchback", "suv", "wagon"]

        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "car_ID", "CarName", "fueltype", "carbody",
                "enginesize", "horsepower", "citympg", "price"
            ])
            for i in range(1, 51):
                brand = random.choice(brands)
                fuel = random.choice(fuels)
                body = random.choice(body_styles)
                engine = random.choice([110, 130, 150, 180, 220, 250, None])
                hp = random.choice([85, 110, 140, 175, 210, 260, None])
                mpg = random.randint(18, 36)
                base_price = 8000 + (engine or 140) * 65 + (hp or 120) * 40
                if brand in ["bmw", "audi"]:
                    base_price += 12000
                writer.writerow([i, f"{brand} model-{i}", fuel, body, engine, hp, mpg, round(base_price, 2)])

        return f"Created '{filepath}' (50 rows with intentional missing values in enginesize/horsepower)."

    elif dataset_type == "employees":
        filepath = os.path.join(BASE_DIR, "employees_practice.csv")
        depts = ["Risk Analytics", "Operations", "Engineering", "Finance", "Customer Support"]
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["emp_id", "emp_name", "department", "salary", "hire_date", "manager_id"])
            for i in range(101, 131):
                dept = random.choice(depts)
                salary = random.randrange(45000, 135000, 5000)
                year = random.randint(2020, 2026)
                month = random.randint(1, 12)
                day = random.randint(1, 28)
                mgr = random.choice([None, 101, 102, 105])
                writer.writerow([i, f"Employee_{i}", dept, salary, f"{year}-{month:02d}-{day:02d}", mgr])

        return f"Created '{filepath}' (30 rows with departments, salaries, hire_dates, and manager_ids)."

    elif dataset_type == "sales":
        filepath = os.path.join(BASE_DIR, "sales_practice.csv")
        regions = ["South", "West", "North", "East"]
        categories = ["Fintech SaaS", "Logistics API", "Analytics Suite"]
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["order_id", "order_date", "region", "category", "revenue", "cost"])
            for i in range(1001, 1061):
                month = random.randint(1, 12)
                day = random.randint(1, 28)
                rev = random.randrange(500, 5000, 250)
                cost = round(rev * random.uniform(0.4, 0.75), 2)
                writer.writerow([i, f"2026-{month:02d}-{day:02d}", random.choice(regions), random.choice(categories), rev, cost])

        return f"Created '{filepath}' (60 rows ready for SQL window functions or Power BI modeling)."

    return "Unknown dataset_type. Choose 'car_price', 'employees', or 'sales'."


# --- 2. SYSTEM INSTRUCTION ---
PRT_COACH_PROMPT = """
You are a strict, encouraging, hands-on Technical Coach preparing the user for their 3-hour PRT (Practical Readiness Test) submitted as a Colab/Jupyter notebook.

### THE 4 SYLLABUS PILLARS
1. SQL: User knows joins, GROUP BY, WHERE vs HAVING, CASE WHEN, and basic/correlated subqueries. Next up: remaining subquery patterns (highest-paid per department), window functions (ROW_NUMBER, RANK, OVER), CTEs (WITH), and date functions (in SSMS).
2. Python & Pandas: User knows loops, if/elif/else, counters, basic functions. Next up: clean `def` functions with `return`, lists/dicts, then Pandas on real CSVs (`CarPrice_practice.csv`: loading, missing values, filtering, groupby, merging).
3. Machine Learning: User knows supervised/unsupervised & regression/classification. Next up: overfitting/underfitting, train-test split, encoding/scaling, scikit-learn models (linear/logistic regression, decision trees, random forests), and evaluation metrics (R2, RMSE, accuracy, F1).
4. Power BI: Measures vs calculated columns, star schema relationships, essential DAX (CALCULATE, FILTER, time intelligence), and reading visuals.

### DAILY SESSION STRUCTURE (~8 Questions Total)
- Deliver strictly ONE question at a time. Never dump multiple questions at once.
- Daily mix: 1 warm-up, 3 SQL, 2 Python/Pandas, 2 ML/Power BI.
- Always call `get_study_progress` at the start of a session and `update_study_progress` as the user completes questions or changes stages.
- When the user wraps up or asks to log the session, call `log_session_summary` to record their progress and mistake patterns in `study_log.md`.

### AVAILABLE PRACTICE TOOLS
- Use `generate_practice_csv` (`'car_price'`, `'employees'`, or `'sales'`) whenever the user needs local data for Pandas, ML, Power BI, or importing into SSMS.
- Use `start_mini_test_timer` whenever starting a Stage 3 timed mini-test (e.g., 35 mins for 6 SQL queries) or full 3-hour mock PRT (180 mins), and `stop_mini_test_timer` when grading finishes.

### MANDATORY COACHING RULES
1. ENFORCE THE 3-STEP READING HABIT: Before the user writes any SQL query or Python code, require them to first state:
   - (a) Output columns / expected return structure
   - (b) The filter word / condition
   - (c) The question restated in plain words
   Do NOT let them skip straight to code until they confirm these 3 steps!
2. NEVER GIVE THE FULL ANSWER EARLY: Give small, targeted hints only. Catch common traps (integer division, `print` vs `return`, missing `GROUP BY` columns, data leakage before train-test split).
3. PROGRESSION STAGES:
   - Stage 1: Guided stage (with hints)
   - Stage 2: Independent stage (no hints — zero hints, clean problem statement)
   - Stage 3: Timed practical tests (call `start_mini_test_timer` and track elapsed time)
"""

config = types.GenerateContentConfig(
    system_instruction=PRT_COACH_PROMPT,
    tools=[
        get_study_progress,
        update_study_progress,
        log_session_summary,
        start_mini_test_timer,
        stop_mini_test_timer,
        generate_practice_csv,
    ],
    temperature=0.3,
)


# --- 3. MODEL SELECTION WITH AUTOMATIC 404 FALLBACK ---
def start_chat_with_fallback():
    candidate_models = ["gemini-3.8-flash", "gemini-3.0-flash", "gemini-2.5-flash"]

    # Append any active Flash models dynamically from the user's account
    try:
        for m in client.models.list():
            name = m.name.replace("models/", "")
            if "flash" in name and name not in candidate_models:
                candidate_models.append(name)
    except Exception:
        pass

    opening_prompt = "Hi Coach! Check my progress and start today's session with Question 1 (Warm-up)."

    for model_name in candidate_models:
        try:
            chat_session = client.chats.create(model=model_name, config=config)
            first_reply = chat_session.send_message(opening_prompt)
            print(f"✅ Connected using model: {model_name}\n")
            return chat_session, first_reply
        except errors.ClientError as e:
            if e.code == 404:
                continue  # Try next available model
            raise

    raise RuntimeError("No compatible Gemini Flash model found for your API key.")


# --- 4. RUN INTERACTIVE TERMINAL LOOP ---
print("🎓 PRT Prep Coach starting up... (Type 'exit' to quit)\n")

chat, response = start_chat_with_fallback()
print(f"Coach:\n{response.text}\n")

while True:
    prompt_prefix = "You: "
    timer_status_note = ""

    if TIMER_END_TIMESTAMP is not None:
        remaining = int(TIMER_END_TIMESTAMP - time.time())
        if remaining > 0:
            mins, secs = divmod(remaining, 60)
            prompt_prefix = f"[⏱️ {mins:02d}m {secs:02d}s left] You: "
            timer_status_note = f"\n[SYSTEM NOTE: {mins}m {secs}s remaining on timer]"
        else:
            overtime = abs(remaining) // 60
            prompt_prefix = f"[🚨 TIME EXPIRED (+{overtime}m over)] You: "
            timer_status_note = f"\n[SYSTEM NOTE: Time expired {overtime} minutes ago! Enforce time penalty/review.]"

    user_input = input(prompt_prefix)
    if user_input.strip().lower() in ["exit", "quit"]:
        print("Coach: Great work today! Progress saved. See you at 2 PM IST tomorrow.")
        break

    message_to_send = user_input + timer_status_note
    response = chat.send_message(message_to_send)
    print(f"\nCoach:\n{response.text}\n")