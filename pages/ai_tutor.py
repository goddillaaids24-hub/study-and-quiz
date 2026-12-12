import streamlit as st

from agents.tutor_agent import tutor_agent
from database.db import save_summary


def render_ai_tutor(student_id: int):
    st.title("AI Tutor")
    st.caption("Ask grounded questions and request summaries from your uploaded material")

    if "tutor_messages" not in st.session_state:
        st.session_state["tutor_messages"] = []

    topic = st.text_input("Optional topic")
    question = st.text_input("Ask a question", placeholder="Explain this concept...")
    col1, col2 = st.columns(2)

    if col1.button("Ask tutor", type="primary"):
        if not topic and not question:
            st.warning("Enter a topic or question.")
        else:
            with st.spinner("Tutor Agent is retrieving and explaining..."):
                result = tutor_agent(question=question, topic=topic)
            st.session_state["tutor_messages"].append({
                "question": question or topic,
                "answer": result["answer"],
                "citations": result["citations"],
                "revision_notes": result["revision_notes"],
            })
            save_summary(
                student_id,
                topic or (question[:60] if question else "Tutor query"),
                result["answer"],
                result["citations"],
            )
    if col2.button("Generate topic summary"):
        if not topic:
            st.warning("Enter a topic for the summary.")
        else:
            with st.spinner("Tutor Agent is creating a revision summary..."):
                result = tutor_agent(topic=topic)
            st.session_state["tutor_messages"].append({
                "question": f"Summary: {topic}",
                "answer": result["summary"],
                "citations": result["citations"],
                "revision_notes": result["revision_notes"],
            })
            save_summary(
                student_id,
                topic,
                result["summary"],
                result["citations"],
            )

    for message in reversed(st.session_state["tutor_messages"]):
        st.markdown(
            f"<div class='dashboard-panel'><strong>You:</strong> "
            f"{message['question']}<br><br>{message['answer']}</div>",
            unsafe_allow_html=True,
        )
        if message["revision_notes"]:
            st.markdown("**Revision notes**")
            for note in message["revision_notes"]:
                st.write(f"- {note}")
        if message["citations"]:
            st.markdown("**Sources**")
            for citation in message["citations"]:
                page = f"page {citation['page']}" if citation.get("page") else ""
                section = f"section {citation['section']}" if citation.get("section") else ""
                reference = ", ".join(part for part in (page, section) if part)
                st.markdown(
                    f"<div class='source-card'><strong>{citation['document_name']}</strong>"
                    f"{' - ' + reference if reference else ''}</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.caption("No document citations were retrieved.")
        st.divider()
