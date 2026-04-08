import streamlit as st
import sqlite3
from datetime import date, timedelta

st.markdown("""
<style>

/* --- BACKGROUND (KEEP THIS CLEAN & DEEP) --- */
.stApp {
    background: radial-gradient(circle at top, #0a0f1f, #000000 85%);
    color: #e2e8f0;
}

/* --- MAIN TITLE (STRONG BUT CONTROLLED) --- */
h1 {
    color: #ffffff;
    text-shadow: 
        0 0 8px #ff2bd6,
        0 0 20px #ff2bd6;
    font-weight: 800;
}

/* --- SECTION HEADERS --- */
h2, h3 {
    color: #00f7ff;
    text-shadow: 0 0 10px rgba(0,247,255,0.7);
}

/* --- LABELS (THIS IS KEY) --- */
label {
    color: #00f7ff !important;
    font-weight: 700;
    letter-spacing: 0.5px;
    text-shadow:
        0 0 6px #00f7ff,
        0 0 12px rgba(0,247,255,0.5);
}

/* --- INPUT BOXES (RETRO TERMINAL FEEL) --- */
input, textarea {
    background-color: #020617 !important;
    color: #00f7ff !important;
    border: 1px solid #ff2bd6 !important;
    border-radius: 6px !important;
    font-family: 'Courier New', monospace;
    box-shadow: 0 0 8px rgba(255,43,214,0.5);
}

/* --- INPUT FOCUS (THIS MAKES IT POP) --- */
input:focus, textarea:focus {
    outline: none !important;
    border: 1px solid #00f7ff !important;
    box-shadow: 
        0 0 10px #00f7ff,
        0 0 20px rgba(0,247,255,0.6);
}

/* --- PLACEHOLDER TEXT --- */
input::placeholder {
    color: rgba(0,247,255,0.5);
}

/* --- BUTTON --- */
.stButton>button {
    background: linear-gradient(90deg, #ff2bd6, #00f7ff);
    color: black;
    font-weight: bold;
    border-radius: 8px;
    border: none;
    box-shadow: 0 0 10px #ff2bd6;
}

.stButton>button:hover {
    transform: scale(1.05);
    box-shadow: 0 0 20px #00f7ff;
}

/* --- DROPDOWN --- */
div[data-baseweb="select"] {
    background-color: #020617 !important;
    border: 1px solid #ff2bd6 !important;
    box-shadow: 0 0 8px rgba(255,43,214,0.4);
}

/* --- DROPDOWN TEXT --- */
div[data-baseweb="select"] * {
    color: #ffffff !important;
    font-weight: 600;
}

/* --- METRIC BOX --- */
[data-testid="stMetric"] {
    background: rgba(0, 0, 0, 0.6);
    border: 1px solid #ff2bd6;
    border-radius: 10px;
    padding: 15px;
    box-shadow: 0 0 15px rgba(255, 43, 214, 0.3);
}

/* --- METRIC VALUE --- */
[data-testid="stMetricValue"] {
    color: #00f7ff;
    font-size: 40px;
    font-weight: 800;
    text-shadow: 0 0 10px #00f7ff;
}

/* --- SESSION TEXT --- */
.stMarkdown p {
    color: #ffffff;
    font-weight: 600;
}

/* --- GENERAL TEXT --- */
p, div, span {
    color: #cbd5f5;
}

</style>
""", unsafe_allow_html=True)


# --- DATABASE SETUP ---
conn = sqlite3.connect("database.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT,
    training_type TEXT,
    duration INTEGER
)
""")
conn.commit()

# --- TITLE ---
st.title("🥊 MMA Training Tracker")

# --- INPUT FORM ---
with st.form("session_form"):
    session_date = st.date_input("Date", value=date.today())
    training_type = st.text_input("Training Type (e.g. BJJ, Striking)")
    duration = st.number_input("Duration (minutes)", min_value=1)

    submitted = st.form_submit_button("Add Session")

if submitted:
    try:
        # --- VALIDATION ---
        if not training_type.strip():
            raise ValueError("Training type cannot be empty.")

        # --- INSERT ---
        cursor.execute(
            "INSERT INTO sessions (date, training_type, duration) VALUES (?, ?, ?)",
            (str(session_date), training_type.strip(), duration)
        )
        conn.commit()

        st.success("Session added!")

    except ValueError as ve:
        st.error(f"⚠️ {ve}")

    except Exception as e:
        st.error("Something went wrong. Please try again.")
        print(e)  # for debugging in terminal

# --- FILTER ---
st.subheader("🔍 Filter Sessions")

cursor.execute("SELECT DISTINCT training_type FROM sessions")
types = [row[0] for row in cursor.fetchall()]

selected_type = st.selectbox("Filter by training type", ["All"] + types)

# --- FETCH DATA ---
if selected_type == "All":
    cursor.execute("SELECT * FROM sessions ORDER BY id DESC")
else:
    cursor.execute(
        "SELECT * FROM sessions WHERE training_type=? ORDER BY id DESC",
        (selected_type,)
    )

sessions = cursor.fetchall()

# --- DISPLAY SESSIONS ---
st.subheader("📊 Past Sessions")

for session in sessions:
    col1, col2 = st.columns([4, 1])

    with col1:
        st.write(f"📅 {session[1]} | 🥋 {session[2]} | ⏱️ {session[3]} mins")

    with col2:
        if st.button("❌", key=session[0]):
            cursor.execute("DELETE FROM sessions WHERE id=?", (session[0],))
            conn.commit()
            st.rerun()

# --- WEEKLY STATS ---
st.subheader("📈 Weekly Stats")

today = date.today()
week_ago = today - timedelta(days=7)

cursor.execute("SELECT * FROM sessions")
all_sessions = cursor.fetchall()

weekly_minutes = 0

for session in all_sessions:
    session_date = date.fromisoformat(session[1])
    if session_date >= week_ago:
        weekly_minutes += session[3]

st.metric("Total Minutes (Last 7 Days)", weekly_minutes)

# Optional breakdown
st.write("### Breakdown by Type")

breakdown = {}

for session in all_sessions:
    session_date = date.fromisoformat(session[1])
    if session_date >= week_ago:
        t_type = session[2]
        breakdown[t_type] = breakdown.get(t_type, 0) + session[3]

for t_type, mins in breakdown.items():
    st.write(f"{t_type}: {mins} mins")