import json

import pandas as pd
import plotly.express as px
import streamlit as st

from database.db import list_quiz_attempts


def render_performance(student_id: int):
    st.title("Performance Analysis")
    attempts = list_quiz_attempts(student_id)
    if not attempts:
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("Attempts", 0)
        metric2.metric("Average score", "0.0%")
        metric3.metric("Highest score", "0.0%")
        st.markdown(
            "<div class='empty-state'>Complete a quiz to begin performance analysis.</div>",
            unsafe_allow_html=True,
        )
        return

    scores = [float(item["score"]) for item in attempts]
    average = sum(scores) / len(scores)
    highest = max(scores)
    weak_topics = set()
    for item in attempts:
        weak_topics.update(json.loads(item.get("weak_topics_json", "[]")))

    col1, col2, col3 = st.columns(3)
    col1.metric("Attempts", len(attempts))
    col2.metric("Average score", f"{average:.1f}%")
    col3.metric("Highest score", f"{highest:.1f}%")

    frame = pd.DataFrame([
        {
            "Attempt": index + 1,
            "Topic": item["topic"],
            "Score": float(item["score"]),
        }
        for index, item in enumerate(reversed(attempts))
    ])
    chart = px.line(frame, x="Attempt", y="Score", color="Topic", range_y=[0, 100], markers=True)
    chart.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=20, r=20, t=20, b=20),
        height=320,
    )
    st.plotly_chart(chart, width="stretch")

    st.subheader("Revision recommendations")
    if weak_topics:
        for topic in sorted(weak_topics):
            st.write(f"- Review **{topic}**")
    else:
        st.success("No weak topics were identified from current attempts.")

    st.subheader("Quiz history")
    for item in attempts:
        st.write(
            f"{item['created_at']} - {item['topic']} ({item['difficulty']}): "
            f"**{float(item['score']):.1f}%**"
        )
