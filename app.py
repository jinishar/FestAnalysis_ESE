import streamlit as st
import pandas as pd
import plotly.express as px
from wordcloud import WordCloud
import matplotlib.pyplot as plt
from textblob import TextBlob
import json

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(page_title="GATEWAYS 2025 Dashboard", layout="wide")

st.title("🎉 GATEWAYS-2025 Participation Dashboard")

# -----------------------------
# LOAD DATA
# -----------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("fest_dataset.csv")
    return df

df = load_data()

# -----------------------------
# SIDEBAR FILTERS
# -----------------------------
st.sidebar.header("🔍 Filters")

selected_event = st.sidebar.multiselect(
    "Select Event",
    options=df["Event Name"].unique(),
    default=df["Event Name"].unique()
)

selected_state = st.sidebar.multiselect(
    "Select State",
    options=df["State"].unique(),
    default=df["State"].unique()
)

filtered_df = df[
    (df["Event Name"].isin(selected_event)) &
    (df["State"].isin(selected_state))
]

# -----------------------------
# KPI METRICS
# -----------------------------
col1, col2, col3 = st.columns(3)

col1.metric("Total Participants", len(filtered_df))
col2.metric("Total Revenue ₹", filtered_df["Amount Paid"].sum())
col3.metric("Average Rating ⭐", round(filtered_df["Rating"].mean(), 2))

st.divider()

# -----------------------------
# 1️⃣ PARTICIPATION ANALYSIS
# -----------------------------
st.subheader("📊 Participation Trends")

col1, col2 = st.columns(2)

# Event-wise participation
event_counts = filtered_df["Event Name"].value_counts().reset_index()
event_counts.columns = ["Event", "Count"]

fig1 = px.bar(event_counts, x="Event", y="Count",
              title="Event-wise Participation",
              color="Count")

col1.plotly_chart(fig1, use_container_width=True)

# College-wise participation
college_counts = filtered_df["College"].value_counts().head(10).reset_index()
college_counts.columns = ["College", "Count"]

fig2 = px.bar(college_counts, x="College", y="Count",
              title="Top Colleges Participation",
              color="Count")

col2.plotly_chart(fig2, use_container_width=True)

# -----------------------------
# 🌍 INDIA MAP (STATEWISE)
# -----------------------------
st.subheader("🗺️ State-wise Participation (India Map)")

state_counts = filtered_df["State"].value_counts().reset_index()
state_counts.columns = ["State", "Count"]

# Load GeoJSON
with open("india_states.geojson") as f:
    india_geojson = json.load(f)

fig_map = px.choropleth(
    state_counts,
    geojson=india_geojson,
    featureidkey="properties.ST_NM",
    locations="State",
    color="Count",
    color_continuous_scale="Viridis",
    title="Participants Across India"
)

fig_map.update_geos(fitbounds="locations", visible=False)

st.plotly_chart(fig_map, use_container_width=True)

# -----------------------------
# 2️⃣ FEEDBACK ANALYSIS
# -----------------------------
st.subheader("💬 Feedback Analysis")

# Sentiment Analysis
def get_sentiment(text):
    analysis = TextBlob(str(text))
    if analysis.sentiment.polarity > 0:
        return "Positive"
    elif analysis.sentiment.polarity == 0:
        return "Neutral"
    else:
        return "Negative"

filtered_df["Sentiment"] = filtered_df["Feedback on Fest"].apply(get_sentiment)

sentiment_counts = filtered_df["Sentiment"].value_counts().reset_index()
sentiment_counts.columns = ["Sentiment", "Count"]

fig3 = px.pie(sentiment_counts,
              names="Sentiment",
              values="Count",
              title="Feedback Sentiment Distribution")

st.plotly_chart(fig3, use_container_width=True)

# -----------------------------
# WORD CLOUD
# -----------------------------
st.subheader("☁️ Feedback Word Cloud")

text = " ".join(filtered_df["Feedback on Fest"].astype(str))

wordcloud = WordCloud(width=800, height=400, background_color='white').generate(text)

plt.figure(figsize=(10, 5))
plt.imshow(wordcloud, interpolation='bilinear')
plt.axis("off")

st.pyplot(plt)

# -----------------------------
# 3️⃣ RATINGS ANALYSIS
# -----------------------------
st.subheader("⭐ Ratings Analysis")

fig4 = px.histogram(filtered_df, x="Rating",
                    nbins=5,
                    title="Rating Distribution",
                    color="Rating")

st.plotly_chart(fig4, use_container_width=True)

# -----------------------------
# RAW DATA VIEW
# -----------------------------
st.subheader("📄 View Data")
st.dataframe(filtered_df)