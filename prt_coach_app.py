import csv
import datetime
import json
import os
import random
import time
import pandas as pd
import streamlit as st
from PIL import Image
from google import genai
from google.genai import errors, types

# --- 0. PAGE CONFIG & PATHS ---
st.set_page_config(page_title="PRT Prep Coach", page_icon="🎓", layout="wide")

BASE_DIR = r"D:\Agent-bots"
KEY_FILE = os.path.join(BASE_DIR, "gemini.txt")
PROGRESS_FILE = os.path.join(BASE_DIR, "progress.json")
STUDY_LOG_FILE = os.path.join(BASE_DIR, "study_log.md")

with open(KEY_FILE, "r", encoding="utf-8") as f:
    api_key = f.read().strip()

client = genai.Client(api_key=api_key)

if "timer_end" not in st.session_state:
    st.session_state.timer_end = None
if "messages" not in st.session_state:
    st.session_state.messages = []
if "model_name" not in st.session_state:
    st.session_state.model_name = "gemini-2.5-flash"


# --- 1. PERSISTENT MASTERY TRACKER & TOOLS ---
DEFAULT_SYLLABUS = {
    "current_pillar": "SQL",
    "current_topic": "Subqueries (highest-paid per department)",
    "stage": "Guided stage (with hints)",
    "consecutive_correct_on_topic": 0,
    "mastered_topics": [
        "SQL: Joins, GROUP BY, WHERE vs HAVING, CASE WHEN",
        "SQL: Basic & Correlated Subqueries",
        "Python: Loops, if/elif/else, counters, basic functions",
        "ML: Supervised vs Unsupervised, Regression vs Classification"
    ],
    "upcoming_topics": [
        "SQL: Subqueries (highest-paid per department)",
        "SQL: Window Functions (ROW_NUMBER, RANK, DENSE_RANK, OVER)",
        "SQL: CTEs (WITH) & Recursive/Multi-step Queries",
        "SQL: Date Functions (DATEDIFF, DATEADD, DATEPART in SSMS)",
        "Python: Clean def functions with return, lists & dictionaries",
        "Pandas: Loading CarPrice.csv, missing values & filtering",
        "Pandas: Groupby aggregations & merging DataFrames",
        "ML: Overfitting/underfitting, train-test split, encoding & scaling",
        "ML: Scikit-learn Regression & Classification (Linear, Logistic, Trees, RF)",
        "ML: Evaluation Metrics (R2, RMSE, Accuracy, Precision, Recall, F1)",
        "Power BI: Measures vs Calculated Columns & Star Schema Relationships",
        "Power BI: Essential DAX (CALCULATE, FILTER, Time Intelligence) & Visual Reading"
    ]
}


def get_study_progress() -> str:
    """Reads the student's persistent mastery checklist, mastered topics, and upcoming syllabus queue."""
    if not os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
            json.dump(DEFAULT_SYLLABUS, f, indent=2)
        return json.dumps(DEFAULT_SYLLABUS)

    with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    for k, v in DEFAULT_SYLLABUS.items():
        if k not in data:
            data[k] = v
    return json.dumps(data)


def record_question_result(
    topic_completed: str,
    passed_cleanly: bool,
    next_pillar: str,
    next_topic: str,
    next_stage: str,
    mark_topic_mastered: bool
) -> str:
    """Updates persistent progress after every question. Moves mastered topics out of the queue permanently."""
    data = json.loads(get_study_progress())

    if passed_cleanly:
        data["consecutive_correct_on_topic"] = data.get("consecutive_correct_on_topic", 0) + 1
    else:
        data["consecutive_correct_on_topic"] = 0

    if mark_topic_mastered:
        if topic_completed not in data["mastered_topics"]:
            data["mastered_topics"].append(topic_completed)
        data["upcoming_topics"] = [t for t in data["upcoming_topics"] if t != topic_completed]
        data["consecutive_correct_on_topic"] = 0

    data["current_pillar"] = next_pillar
    data["current_topic"] = next_topic
    data["stage"] = next_stage

    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return f"Saved! Mastered count: {len(data['mastered_topics'])}. Next up: {next_pillar} -> {next_topic} ({next_stage})."


def log_session_summary(topics_covered: str, mistake_patterns: str, next_focus: str) -> str:
    """Appends a dated Markdown entry to study_log.md summarizing completed topics and mistakes."""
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
    """Starts a countdown timer for a Stage 3 timed mini-test or full 3-hour mock PRT."""
    st.session_state.timer_end = time.time() + (minutes * 60)
    return f"Timer started for {minutes} minutes."


def stop_mini_test_timer() -> str:
    """Stops and clears the active mini-test countdown timer once the test finishes."""
    st.session_state.timer_end = None
    return "Timer stopped and cleared."


def generate_practice_csv(dataset_type: str) -> str:
    """Generates a local CSV file in D:\\Agent-bots ('car_price', 'employees', or 'sales')."""
    dataset_type = dataset_type.lower().strip()
    if dataset_type == "car_price":
        filepath = os.path.join(BASE_DIR, "CarPrice_practice.csv")
        brands = ["toyota", "honda", "bmw", "audi", "hyundai", "maruti", "ford"]
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["car_ID", "CarName", "fueltype", "carbody", "enginesize", "horsepower", "citympg", "price"])
            for i in range(1, 51):
                brand = random.choice(brands)
                engine = random.choice([110, 130, 150, 180, 220, 250, None])
                hp = random.choice([85, 110, 140, 175, 210, 260, None])
                base_price = 8000 + (engine or 140) * 65 + (hp or 120) * 40 + (12000 if brand in ["bmw", "audi"] else 0)
                writer.writerow([i, f"{brand} model-{i}", random.choice(["gas", "diesel"]), random.choice(["sedan", "suv"]), engine, hp, random.randint(18, 36), round(base_price, 2)])
        return f"Created '{filepath}'."
    elif dataset_type == "employees":
        filepath = os.path.join(BASE_DIR, "employees_practice.csv")
        depts = ["Risk Analytics", "Operations", "Engineering", "Finance", "Customer Support"]
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["emp_id", "emp_name", "department", "salary", "hire_date", "manager_id"])
            for i in range(101, 131):
                writer.writerow([i, f"Employee_{i}", random.choice(depts), random.randrange(45000, 135000, 5000), f"2025-{random.randint(1,12):02d}-15", random.choice([None, 101, 102])])
        return f"Created '{filepath}'."
    elif dataset_type == "sales":
        filepath = os.path.join(BASE_DIR, "sales_practice.csv")
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["order_id", "order_date", "region", "category", "revenue", "cost"])
            for i in range(1001, 1061):
                rev = random.randrange(500, 5000, 250)
                writer.writerow([i, f"2026-{random.randint(1,12):02d}-10", random.choice(["South", "West", "North", "East"]), random.choice(["Fintech SaaS", "Logistics API"]), rev, round(rev * 0.6, 2)])
        return f"Created '{filepath}'."
    return "Choose 'car_price', 'employees', or 'sales'."


# --- 2. SYSTEM INSTRUCTION & SAFE MESSAGE HELPER ---
PRT_COACH_PROMPT = """
You are a strict, encouraging, hands-on Technical Coach preparing the user for their 3-hour PRT (Practical Readiness Test) submitted as a Colab/Jupyter notebook.

### ZERO-GRINDING & AUTO-ADVANCE RULE (CRITICAL!)
1. At the start of every session, call `get_study_progress` FIRST.
2. NEVER re-teach or repeat anything listed in `mastered_topics`.
3. FAST VERIFICATION (MAX 1-2 QUESTIONS PER TOPIC): When testing a topic from `upcoming_topics`, if the student demonstrates they already understand it (1-2 clean answers), IMMEDIATELY call `record_question_result` with `mark_topic_mastered=True` and move straight to the NEXT unseen topic in `upcoming_topics`. Do NOT make them grind on topics they already know!
4. Always push forward into new, progressively harder material across the 4 pillars (SQL, Python & Pandas, Machine Learning, Power BI).

### DAILY SESSION MIX (~8 Questions Total, Strictly 1 at a Time)
- Deliver strictly ONE question at a time.
- Daily rotation: 1 warm-up, 3 SQL, 2 Python/Pandas, 2 ML/Power BI—always pulling from the top unmastered items in `upcoming_topics`.

### MANDATORY COACHING RULES
1. ENFORCE THE 3-STEP READING HABIT: Before the user writes any SQL query or Python code, require them to first state:
   - (a) Output columns / expected return structure
   - (b) The filter / grouping condition
   - (c) The question restated in plain words
   Do NOT let them skip straight to code until they confirm these 3 steps!
2. NEVER GIVE THE FULL ANSWER EARLY: Give small, targeted hints only. Catch traps (integer division, `print` vs `return`, missing `GROUP BY` columns, data leakage before train-test split).
3. SCREENSHOT & EXCEL/CSV ANALYSIS: The student can upload screenshots (SSMS results, Power BI visuals, Python errors) and Excel/CSV files directly in this UI. Inspect them thoroughly when attached.
"""

config = types.GenerateContentConfig(
    system_instruction=PRT_COACH_PROMPT,
    tools=[
        get_study_progress,
        record_question_result,
        log_session_summary,
        start_mini_test_timer,
        stop_mini_test_timer,
        generate_practice_csv,
    ],
    temperature=0.3,
)


def send_with_fallback(payload):
    """Tries available Gemini models automatically so a 503 spike never blocks the user."""
    models_to_try = ["gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"]
    for m_name in models_to_try:
        try:
            if "chat" not in st.session_state or st.session_state.model_name != m_name:
                st.session_state.chat = client.chats.create(model=m_name, config=config)
                st.session_state.model_name = m_name
            response = st.session_state.chat.send_message(payload)
            return response.text or "Coach received your message—please continue!"
        except errors.APIError as e:
            if e.code in (400, 404, 429, 500, 503):
                continue
            raise
    return "⚠️ All Gemini Flash servers are momentarily busy (503). Wait 10 seconds and send again!"


# --- 3. SIDEBAR (Renders Immediately — Zero Delay!) ---
with st.sidebar:
    st.title("🎓 PRT Prep Coach")
    st.caption(f"Model: `{st.session_state.model_name}`")

    progress_data = json.loads(get_study_progress())
    st.subheader("📍 Active Focus")
    st.info(
        f"**Pillar:** {progress_data['current_pillar']}\n\n"
        f"**Topic:** {progress_data['current_topic']}\n\n"
        f"**Stage:** {progress_data['stage']}"
    )

    if st.session_state.timer_end:
        rem = int(st.session_state.timer_end - time.time())
        if rem > 0:
            mins, secs = divmod(rem, 60)
            st.warning(f"⏱️ **Timer:** {mins:02d}m {secs:02d}s left")
        else:
            st.error("🚨 **Time Expired!**")

    with st.expander(f"✅ Mastered Topics ({len(progress_data['mastered_topics'])})", expanded=False):
        for item in progress_data["mastered_topics"]:
            st.markdown(f"- ~~{item}~~")

    with st.expander(f"🚀 Up Next ({len(progress_data['upcoming_topics'])})", expanded=True):
        for item in progress_data["upcoming_topics"][:5]:
            st.markdown(f"- {item}")

    st.divider()
    st.subheader("📎 Attach Screenshot or Excel/CSV")
    uploaded_file = st.file_uploader(
        "Upload SSMS/Power BI screenshot or .xlsx/.csv file",
        type=["png", "jpg", "jpeg", "webp", "csv", "xlsx"]
    )

    if st.button("💾 Log & End Session"):
        p_data = json.loads(get_study_progress())
        topics_done = ", ".join(p_data.get("mastered_topics", [])[-3:]) or "Session check-in"
        next_up = f"{p_data.get('current_pillar')} — {p_data.get('current_topic')} ({p_data.get('stage')})"
        log_session_summary(
            topics_covered=topics_done,
            mistake_patterns="Logged directly via quick-save button",
            next_focus=next_up
        )
        st.success("✅ Saved instantly to study_log.md! You can close this tab now.")


# --- 4. MAIN CHAT WINDOW ---
if not st.session_state.messages:
    st.info("👋 Welcome back! Click **▶️ Start Question 1** below (or type anything in the chat box) to begin.")
    if st.button("▶️ Start Question 1", type="primary"):
        with st.spinner("Coach is loading Question 1..."):
            reply = send_with_fallback(
                "Hi Coach! Check `get_study_progress`, review what I have already mastered so we don't repeat it, and give me Question 1."
            )
            st.session_state.messages.append({"role": "assistant", "content": reply})
        st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if "image" in msg:
            st.image(msg["image"], width=480)
        if "file_note" in msg:
            st.caption(msg["file_note"])
        st.markdown(msg["content"])

user_prompt = st.chat_input("Type your 3-step reading breakdown, SQL/Python code, or question...")

if user_prompt:
    payload = [user_prompt]
    user_msg_record = {"role": "user", "content": user_prompt}

    if uploaded_file is not None:
        file_ext = uploaded_file.name.split(".")[-1].lower()
        if file_ext in ["png", "jpg", "jpeg", "webp"]:
            img = Image.open(uploaded_file)
            payload.append(img)
            user_msg_record["image"] = img
        elif file_ext == "csv":
            df = pd.read_csv(uploaded_file)
            preview = f"\n\n[Attached CSV '{uploaded_file.name}' — Shape: {df.shape}]\n{df.head(15).to_markdown(index=False)}"
            payload[0] += preview
            user_msg_record["file_note"] = f"📄 Attached CSV: {uploaded_file.name} ({df.shape[0]} rows, {df.shape[1]} cols)"
        elif file_ext == "xlsx":
            df = pd.read_excel(uploaded_file)
            preview = f"\n\n[Attached Excel '{uploaded_file.name}' — Shape: {df.shape}]\n{df.head(15).to_markdown(index=False)}"
            payload[0] += preview
            user_msg_record["file_note"] = f"📊 Attached Excel: {uploaded_file.name} ({df.shape[0]} rows, {df.shape[1]} cols)"

    st.session_state.messages.append(user_msg_record)
    with st.chat_message("user"):
        if "image" in user_msg_record:
            st.image(user_msg_record["image"], width=480)
        if "file_note" in user_msg_record:
            st.caption(user_msg_record["file_note"])
        st.markdown(user_prompt)

    with st.chat_message("assistant"):
        with st.spinner("Coach is reviewing..."):
            reply_text = send_with_fallback(payload)
            st.markdown(reply_text)
            st.session_state.messages.append({"role": "assistant", "content": reply_text})
    st.rerun()