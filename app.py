import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
import bcrypt
from datetime import datetime
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder

# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="Career AI Secure System",
    layout="centered"
)

st.markdown("## 💡 Career Intelligence AI System")
st.caption("Secure multi-user AI career recommendation system")
st.markdown("---")

# ---------------- DATABASE ----------------
conn = sqlite3.connect("career_secure.db", check_same_thread=False)
c = conn.cursor()

# USERS TABLE (SECURE PASSWORDS)
c.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password BLOB
)
""")

# RESULTS TABLE
c.execute("""
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    math REAL,
    logic REAL,
    programming REAL,
    communication REAL,
    creativity REAL,
    interest TEXT,
    predicted_career TEXT,
    confidence REAL,
    timestamp TEXT
)
""")

conn.commit()

# ---------------- AUTH FUNCTIONS ----------------
def signup_user(username, password):
    try:
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())

        c.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, hashed_pw)
        )
        conn.commit()
        return True
    except:
        return False


def login_user(username, password):
    c.execute("SELECT password FROM users WHERE username=?", (username,))
    result = c.fetchone()

    if result:
        stored_hash = result[0]

        if isinstance(stored_hash, str):
            stored_hash = stored_hash.encode('utf-8')

        if bcrypt.checkpw(password.encode('utf-8'), stored_hash):
            return True

    return False


def save_result(user, math, logic, programming, communication, creativity,
                interest, career, confidence):

    c.execute("""
        INSERT INTO results (
            username, math, logic, programming, communication, creativity,
            interest, predicted_career, confidence, timestamp
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user,
        math,
        logic,
        programming,
        communication,
        creativity,
        interest,
        career,
        confidence,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()

# ---------------- SESSION ----------------
if "user" not in st.session_state:
    st.session_state.user = None

# ---------------- LOAD DATA ----------------
df = pd.read_csv("data.csv")

le_interest = LabelEncoder()
le_career = LabelEncoder()

df["interest"] = le_interest.fit_transform(df["interest"])
df["career"] = le_career.fit_transform(df["career"])

X = df.drop("career", axis=1)
y = df["career"]

model = RandomForestClassifier(random_state=42)
model.fit(X, y)

# ---------------- LOGIN PAGE ----------------
if st.session_state.user is None:

    st.title("🔐 Secure Career AI Login")

    choice = st.radio("Choose Option", ["Login", "Sign Up"])

    username = st.text_input("Username")
    password = st.text_input("Password", type="password")

    if choice == "Sign Up":
        if st.button("Create Account"):
            if signup_user(username, password):
                st.success("Account created! Please login.")
            else:
                st.error("Username already exists!")

    if choice == "Login":
        if st.button("Login"):
            if login_user(username, password):
                st.session_state.user = username
                st.success("Login successful!")
                st.rerun()
            else:
                st.error("Invalid credentials")

    st.stop()

# ---------------- SIDEBAR ----------------
st.sidebar.success(f"Logged in as: {st.session_state.user}")

if st.sidebar.button("Logout"):
    st.session_state.user = None
    st.rerun()

# ---------------- CAREER DATA ----------------
career_requirements = {
    "Data Scientist": {"math": 8, "logic": 8, "programming": 6, "communication": 5, "creativity": 4},
    "Software Engineer": {"math": 6, "logic": 7, "programming": 8, "communication": 5, "creativity": 4},
    "UI/UX Designer": {"math": 3, "logic": 4, "programming": 3, "communication": 7, "creativity": 9},
    "Product Manager": {"math": 5, "logic": 6, "programming": 4, "communication": 9, "creativity": 6},
    "Web Developer": {"math": 5, "logic": 6, "programming": 7, "communication": 5, "creativity": 6}
}

roadmaps = {
    "Data Scientist": ["Python", "Pandas", "Machine Learning", "Projects"],
    "Software Engineer": ["DSA", "OOP", "Coding Practice", "Projects"],
    "UI/UX Designer": ["Figma", "Design Principles", "Portfolio"],
    "Product Manager": ["Business", "Communication", "Case Studies"],
    "Web Developer": ["HTML", "CSS", "JavaScript", "React"]
}

# ---------------- INPUT UI ----------------
col1, col2 = st.columns(2)

with col1:
    math = st.slider("📘 Math", 0, 10, 5)
    logic = st.slider("🧠 Logic", 0, 10, 5)
    programming = st.slider("💻 Programming", 0, 10, 5)

with col2:
    communication = st.slider("🗣 Communication", 0, 10, 5)
    creativity = st.slider("🎨 Creativity", 0, 10, 5)
    interest = st.selectbox("🎯 Interest", ["Tech", "Business", "Design"])

interest_encoded = le_interest.transform([interest])[0]

input_data = [[
    math, logic, programming,
    communication, creativity,
    interest_encoded
]]

# ---------------- TABS ----------------
tab1, tab2, tab3, tab4 = st.tabs([
    "🎯 Prediction",
    "📊 Analysis",
    "🛣 Roadmap",
    "📁 History"
])

# ================= TAB 1 =================
with tab1:

    if st.button("🚀 Predict Career"):

        pred = model.predict(input_data)
        career = le_career.inverse_transform(pred)[0]

        probs = model.predict_proba(input_data)[0]
        confidence = max(probs)

        st.success(f"🎯 Recommended Career: {career}")
        st.info(f"Confidence: {round(confidence * 100, 2)}%")

        save_result(
            st.session_state.user,
            math, logic, programming,
            communication, creativity,
            interest, career, confidence
        )

        st.subheader("🏆 Top 3 Careers")
        top3 = probs.argsort()[-3:][::-1]

        for i in top3:
            st.write(f"✔ {model.classes_[i]} — {round(probs[i]*100, 2)}%")

# ================= TAB 2 =================
with tab2:

    st.subheader("📊 Skill Analysis")

    skills = ["Math", "Logic", "Programming", "Communication", "Creativity"]
    values = [math, logic, programming, communication, creativity]

    st.progress(math / 10)
    st.progress(logic / 10)
    st.progress(programming / 10)
    st.progress(communication / 10)
    st.progress(creativity / 10)

    fig, ax = plt.subplots()
    ax.barh(skills, values)
    st.pyplot(fig)

# ================= TAB 3 =================
with tab3:

    st.subheader("🛣 Career Roadmap")

    pred = model.predict(input_data)
    career = le_career.inverse_transform(pred)[0]

    st.info(career)

    for step in roadmaps[career]:
        st.write("✔", step)

    st.subheader("📉 Skill Gap")

    req = career_requirements[career]

    user = {
        "math": math,
        "logic": logic,
        "programming": programming,
        "communication": communication,
        "creativity": creativity
    }

    gaps = {}

    for k in req:
        if user[k] < req[k]:
            gaps[k] = req[k] - user[k]

    if gaps:
        for k, v in gaps.items():
            st.write(f"⚠ {k}: +{v}")
    else:
        st.success("No major skill gaps 🎉")

# ================= TAB 4 =================
with tab4:

    st.subheader("📁 Your History")

    df_history = pd.read_sql_query(
        f"SELECT * FROM results WHERE username='{st.session_state.user}' ORDER BY id DESC",
        conn
    )

    st.dataframe(df_history)

    if st.button("🧹 Clear History"):
        c.execute(f"DELETE FROM results WHERE username='{st.session_state.user}'")
        conn.commit()
        st.success("History cleared!")