import streamlit as st
import pandas as pd
import os
import time

st.set_page_config(page_title="Emotion Dashboard", layout="wide")

# -----------------------------
# CLEAN DARK UI
# -----------------------------
st.markdown("""
<style>
.main {
    background-color: #0f1117;
}

h1, h2, h3 {
    color: #ffffff;
}

.card {
    background: #161a23;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #2a2f3a;
    text-align: center;
}

.card-title {
    color: #9aa4b2;
    font-size: 13px;
}

.card-value {
    color: white;
    font-size: 26px;
    font-weight: bold;
}

.section {
    margin-top: 25px;
}
</style>
""", unsafe_allow_html=True)

# -----------------------------
# LOAD DATA
# -----------------------------
def load_data():
    folder = "/home/cheth/output"

    if not os.path.exists(folder):
        return pd.DataFrame()

    files = [os.path.join(folder, f) for f in os.listdir(folder) if f.startswith("part")]

    if not files:
        return pd.DataFrame()

    df_list = []
    for f in files:
        try:
            temp = pd.read_csv(f, header=None)

            # ✅ Ensure only 2 columns
            temp = temp.iloc[:, :2]

            df_list.append(temp)
        except:
            continue

    if not df_list:
        return pd.DataFrame()

    df = pd.concat(df_list)

    # ✅ Force correct column order
    df.columns = ["dialogue", "emotion"]

    return df


df = load_data()

# -----------------------------
# WAIT STATE
# -----------------------------
if df.empty:
    st.title("Real-Time Emotion Dashboard")
    st.warning("Waiting for streaming data...")
    time.sleep(2)
    st.rerun()

# -----------------------------
# PROCESS DATA
# -----------------------------
mapping = {"positive": 1, "neutral": 0, "negative": -1}
df["score"] = df["emotion"].map(mapping)

# -----------------------------
# HEADER
# -----------------------------
st.title("Real-Time Emotion Dashboard")

# -----------------------------
# KPI CARDS
# -----------------------------
total = len(df)
pos = (df["emotion"] == "positive").sum()
neg = (df["emotion"] == "negative").sum()
neu = (df["emotion"] == "neutral").sum()

col1, col2, col3, col4 = st.columns(4)

def card(title, value):
    st.markdown(f"""
    <div class="card">
        <div class="card-title">{title}</div>
        <div class="card-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)

with col1: card("Total Messages", total)
with col2: card("Positive", pos)
with col3: card("Neutral", neu)
with col4: card("Negative", neg)

# -----------------------------
# CHARTS
# -----------------------------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Sentiment Trend")
    st.line_chart(df["score"].rolling(20).mean())

with col2:
    st.subheader("Distribution")

    # ✅ FIXED distribution (NO weird text)
    dist = df["emotion"].value_counts()

    # ensure consistent order
    dist = dist.reindex(["positive", "neutral", "negative"]).fillna(0)

    st.bar_chart(dist)

# -----------------------------
# TABLE
# -----------------------------
st.markdown('<div class="section"></div>', unsafe_allow_html=True)
st.subheader("Live Feed")

st.dataframe(df.tail(50), use_container_width=True)

# -----------------------------
# AUTO REFRESH
# -----------------------------
time.sleep(2)
st.rerun()