import json

import streamlit as st

from database.db import latest_teacher_review, update_teacher_review


def render_teacher_review(student_id: int):
    st.title("Teacher Review Panel")
    review = latest_teacher_review(student_id)
    if not review:
        st.info("Generate a learning package from Personalized Study Plan first.")
        return

    status = review["status"]
    status_label = status.replace("_", " ").title()
    status_color = {
        "approved": "🟢",
        "published": "🔵",
        "revision_requested": "🟠",
        "pending": "🟡",
    }.get(status, "⚪")
    status_card, feedback_card = st.columns(2)
    status_card.metric("Review status", f"{status_color} {status_label}")
    feedback_card.metric(
        "Questions",
        len(package.get("quiz", {}).get("questions", [])),
    )
    package = json.loads(
        review.get("edited_package_json")
        if review.get("edited_package_json")
        else review["package_json"]
    )

    plan = package.get("study_plan", {})
    tutor = package.get("tutor_material", {})
    quiz = package.get("quiz", {})

    st.subheader("Study plan")
    plan_text = "\n".join(plan.get("topics", []))
    plan_edit = st.text_area("Edit identified topics", plan_text, height=120)

    st.subheader("Tutor summary")
    summary_edit = st.text_area(
        "Edit tutor learning material",
        tutor.get("summary", ""),
        height=180,
    )

    st.subheader("Quiz")
    questions = quiz.get("questions", [])
    quiz_edit = st.text_area(
        "Edit quiz JSON",
        json.dumps(questions, indent=2),
        height=300,
    )

    feedback = st.text_area(
        "Teacher feedback",
        review.get("feedback") or "",
        height=100,
    )
    try:
        edited_quiz = json.loads(quiz_edit)
        if not isinstance(edited_quiz, list):
            raise ValueError("Quiz JSON must be an array")
    except Exception as exc:
        st.error(f"Invalid quiz JSON: {exc}")
        edited_quiz = questions

    edited_package = {
        "study_plan": {
            **plan,
            "topics": [topic.strip() for topic in plan_edit.splitlines() if topic.strip()],
        },
        "tutor_material": {
            **tutor,
            "summary": summary_edit,
        },
        "quiz": {
            **quiz,
            "questions": edited_quiz,
        },
        "approval_status": status,
    }

    col1, col2, col3 = st.columns(3)
    if col1.button("Approve", type="primary"):
        edited_package["approval_status"] = "approved"
        update_teacher_review(review["id"], "approved", feedback, edited_package)
        st.success("Learning package approved and finalized.")
        st.rerun()
    if col2.button("Request revision"):
        edited_package["approval_status"] = "revision_requested"
        update_teacher_review(review["id"], "revision_requested", feedback, edited_package)
        st.warning("Revision requested.")
        st.rerun()
    if col3.button("Publish"):
        if status != "approved":
            st.error("Only approved learning packages can be published.")
        else:
            edited_package["approval_status"] = "published"
            update_teacher_review(review["id"], "published", feedback, edited_package)
            st.success("Final learning package published.")
            st.rerun()
