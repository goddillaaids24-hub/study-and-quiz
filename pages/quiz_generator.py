import streamlit as st

from agents.assessment_agent import assessment_agent, evaluate_answers
from database.db import save_quiz, save_quiz_attempt


def render_quiz_generator(student_id: int):
    st.title("Quiz Generator")
    st.caption("Generate and submit quizzes grounded in uploaded documents")

    topic = st.text_input("Topic")
    col1, col2, col3 = st.columns(3)
    difficulty = col1.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
    question_type = col2.selectbox("Question type", ["MCQ", "True/False", "Short Answer", "Mixed"])
    number = col3.slider("Number of questions", 1, 20, 5)

    if st.button("Generate quiz", type="primary"):
        if not topic:
            st.warning("Enter a topic.")
        else:
            with st.spinner("Assessment Agent is generating and validating questions..."):
                result = assessment_agent(topic, difficulty, number, question_type)
            if not result["questions"]:
                st.warning(result["message"])
            else:
                st.session_state["active_quiz"] = {
                    "topic": topic,
                    "difficulty": difficulty,
                    "question_type": question_type,
                    "questions": result["questions"],
                }
                save_quiz(
                    student_id,
                    topic,
                    difficulty,
                    question_type,
                    result["questions"],
                )

    quiz = st.session_state.get("active_quiz")
    if not quiz:
        st.markdown(
            "<div class='empty-state'>Generate a quiz to begin.</div>",
            unsafe_allow_html=True,
        )
        return

    st.subheader(f"{quiz['topic']} - {quiz['difficulty']}")
    with st.form("quiz_submission"):
        responses = {}
        for index, question in enumerate(quiz["questions"]):
            st.markdown(f"**{index + 1}. {question['question']}**")
            options = question.get("options", [])
            if options:
                responses[index] = st.radio(
                    "Choose an answer",
                    options,
                    key=f"quiz-answer-{index}",
                    label_visibility="collapsed",
                )
            else:
                responses[index] = st.text_input(
                    "Answer",
                    key=f"quiz-answer-{index}",
                    label_visibility="collapsed",
                )
            st.caption(f"Source: {question.get('supported_by', 'Retrieved document context')}")
        submitted = st.form_submit_button("Submit answers")

    if submitted:
        evaluation = evaluate_answers(
            quiz["questions"],
            responses,
            quiz["topic"],
        )
        save_quiz_attempt(
            student_id,
            quiz["topic"],
            quiz["difficulty"],
            evaluation["score"],
            evaluation["results"],
            evaluation["weak_topics"],
        )
        st.success(
            f"Score: {evaluation['score']:.1f}% "
            f"({evaluation['correct']} / {evaluation['total']} correct)"
        )
        for result in evaluation["results"]:
            status = "Correct" if result["correct"] else "Incorrect"
            with st.expander(f"{status}: {result['question']}"):
                st.write(f"Your answer: {result['student_answer']}")
                st.write(f"Correct answer: {result['correct_answer']}")
                st.write(result["explanation"])
                st.caption(f"Supported by: {result['supported_by']}")
        if evaluation["weak_topics"]:
            st.warning(
                "Recommended revision topics: " + ", ".join(evaluation["weak_topics"])
            )
