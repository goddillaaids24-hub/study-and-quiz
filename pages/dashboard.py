import json
from datetime import date

import plotly.express as px
import streamlit as st

from database.db import list_documents, list_study_plans, list_quiz_attempts


def render_dashboard(student_id: int):
    st.title("Study Dashboard")
    st.caption("A grounded view of your documents, plans, and quiz performance")
    documents = list_documents()
    plans = list_study_plans(student_id)
    attempts = list_quiz_attempts(student_id)

    topic_count = 0
    upcoming = []
    completed_tasks = 0
    total_tasks = 0
    plan_progress = 0.0
    plan_hours = 0.0
    exam_date = None
    if plans:
        topic_count = len(json.loads(plans[0].get("topics_json", "[]")))
        schedule = json.loads(plans[0].get("schedule_json", "{}"))
        today = date.today().isoformat()
        daily_tasks = schedule.get("daily", [])
        total_tasks = len(daily_tasks)
        completed_tasks = sum(1 for item in daily_tasks if item["date"] < today)
        upcoming = [item for item in daily_tasks if item["date"] >= today][:5]
        plan_progress = (
            round(completed_tasks * 100.0 / total_tasks, 1)
            if total_tasks
            else 0.0
        )
        plan_hours = sum(float(item.get("hours", 0)) for item in daily_tasks)
        exam_date = plans[0].get("exam_date")

    average = 0.0
    if attempts:
        average = sum(float(item["score"]) for item in attempts) / len(attempts)

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Uploaded documents", len(documents),
                delta=f"{sum(1 for item in documents if item['status'] == 'completed')} processed")
    col2.metric("Topics identified", topic_count)
    col3.metric("Study plan progress", f"{plan_progress:.1f}%",
                delta=f"{completed_tasks}/{total_tasks} scheduled days")
    col4.metric("Recent quiz average", f"{average:.1f}%",
                delta=f"{len(attempts)} recorded attempts")

    st.markdown("<div style='height: 8px'></div>", unsafe_allow_html=True)
    left, right = st.columns([3, 2], gap="large")
    with left:
        st.subheader("Upcoming study tasks")
        if upcoming:
            for task in upcoming:
                st.markdown(
                    f"<div class='source-card'><strong>{task['date']}</strong>"
                    f"<br>{task['hours']} hr | {', '.join(task['topics'])}</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.markdown(
                "<div class='empty-state'>No upcoming study tasks. "
                "Generate a study plan to populate this section.</div>",
                unsafe_allow_html=True,
            )
    with right:
        st.subheader("Recent quiz scores")
        if attempts:
            data = {
                "Topic": [item["topic"] for item in attempts[:8]],
                "Score": [float(item["score"]) for item in attempts[:8]],
            }
            chart = px.bar(
                data,
                x="Topic",
                y="Score",
                range_y=[0, 100],
                text="Score",
                color="Score",
                color_continuous_scale=["#ef4444", "#f59e0b", "#22c55e"],
            )
            chart.update_layout(
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                margin=dict(l=20, r=20, t=20, b=20),
                coloraxis_showscale=False,
                height=280,
            )
            st.plotly_chart(chart, width="stretch")
        else:
            st.markdown(
                "<div class='empty-state'>No quiz attempts recorded yet.</div>",
                unsafe_allow_html=True,
            )

    if plans:
        st.subheader("Study plan overview")
        overview_left, overview_right = st.columns(2)
        overview_left.progress(
            plan_progress / 100.0,
            text=f"{completed_tasks} of {total_tasks} scheduled days completed",
        )
        overview_right.metric("Planned study time", f"{plan_hours:.1f} hours")
