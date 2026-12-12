import json
from datetime import date, timedelta

import streamlit as st

from workflow.graph import run_learning_workflow
from database.db import (
    save_study_plan,
    save_teacher_review,
    save_summary,
    save_quiz,
    list_study_plans,
)


def render_study_plan(student_id: int):
    st.title("Personalized Study Plan")
    exam_date = st.date_input("Exam date", date.today() + timedelta(days=30),
                              min_value=date.today())
    hours = st.slider("Available study hours per day", 0.5, 12.0, 2.0, 0.5)
    plans = list_study_plans(student_id)
    if plans:
        latest = plans[0]
        latest_schedule = json.loads(latest.get("schedule_json", "{}"))
        latest_topics = json.loads(latest.get("topics_json", "[]"))
        latest_daily = latest_schedule.get("daily", [])
        today = date.today().isoformat()
        completed = sum(1 for task in latest_daily if task["date"] < today)
        progress = round(completed * 100.0 / len(latest_daily), 1) if latest_daily else 0.0
        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("Identified topics", len(latest_topics))
        metric2.metric("Scheduled days", len(latest_daily))
        metric3.metric("Plan progress", f"{progress:.1f}%")
        st.progress(progress / 100.0)

    if st.button("Generate study plan", type="primary"):
        with st.spinner("Planning Agent is analyzing the uploaded documents..."):
            result = run_learning_workflow(
                exam_date=exam_date.isoformat(),
                hours_per_day=hours,
                difficulty="Medium",
                question_count=3,
                question_type="MCQ",
            )
        st.session_state["learning_package"] = result["learning_package"]
        plan = result["plan"]
        save_study_plan(student_id, exam_date.isoformat(), hours, plan)
        tutor_material = result["tutor"]
        primary_topic = (
            plan["topics"][0]
            if plan.get("topics")
            else "Uploaded study material"
        )
        save_summary(
            student_id,
            primary_topic,
            tutor_material.get("summary", ""),
            tutor_material.get("citations", []),
        )
        quiz = result["quiz"]
        if quiz.get("questions"):
            save_quiz(
                student_id,
                result["topic"] if result.get("topic") else primary_topic,
                "Medium",
                "MCQ",
                quiz["questions"],
            )
        save_teacher_review(student_id, result["learning_package"])
        st.success("Learning package generated and sent to Teacher Review.")

    package = st.session_state.get("learning_package")
    if not package:
        plans = list_study_plans(student_id)
        if not plans:
            st.markdown(
                "<div class='empty-state'>Upload documents, then generate a study plan.</div>",
                unsafe_allow_html=True,
            )
            return
        latest = plans[0]
        package = {
            "study_plan": {
                "topics": json.loads(latest.get("topics_json", "[]")),
                "priorities": json.loads(latest.get("priorities_json", "[]")),
                "schedule": json.loads(latest.get("schedule_json", "{}")),
                "objectives": json.loads(latest.get("objectives_json", "[]")),
            }
        }
    plan = package["study_plan"]
    if plan.get("message"):
        st.warning(plan["message"])
        return

    st.subheader("Learning objectives")
    for objective in plan["objectives"]:
        st.write(f"- {objective}")

    st.subheader("Topic priorities")
    if plan["priorities"]:
        for priority in plan["priorities"]:
            if isinstance(priority, dict):
                st.write(f"**{priority.get('topic', 'Topic')}** - {priority.get('reason', '')}")
            else:
                st.write(f"- {priority}")
    else:
        for topic in plan["topics"]:
            st.write(f"- {topic}")

    st.subheader("Schedule")
    schedule = plan["schedule"]
    if schedule["daily"]:
        for item in schedule["daily"]:
            st.write(f"{item['date']} ({item['hours']} hours): {', '.join(item['topics'])}")
    st.subheader("Weekly overview")
    for week in schedule["weekly"]:
        with st.expander(f"Week {week['week']} - {week['dates']}"):
            st.write(", ".join(week["topics"]))
            st.write(f"Planned hours: {week['hours']}")
