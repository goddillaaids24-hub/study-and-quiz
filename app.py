import streamlit as st

from database.db import initialize_db, ensure_default_student
from pages.dashboard import render_dashboard
from pages.upload_documents import render_upload_documents
from pages.study_plan import render_study_plan
from pages.ai_tutor import render_ai_tutor
from pages.quiz_generator import render_quiz_generator
from pages.performance import render_performance
from pages.teacher_review import render_teacher_review
from utils.config import demo_mode_enabled


st.set_page_config(
    page_title="Personalized Study & Quiz Assistant",
    page_icon="🎓",
    layout="wide",
)

initialize_db()
student_id = ensure_default_student()

st.markdown(
    """
    <style>
    .block-container {
      padding-top: 2rem;
      padding-bottom: 2.5rem;
      max-width: 1180px;
    }
    [data-testid="stMetric"] {
      background: var(--secondary-background-color);
      border: 1px solid rgba(128, 128, 128, 0.22);
      border-radius: 14px;
      padding: 16px 18px;
      box-shadow: 0 2px 10px rgba(0, 0, 0, 0.04);
      min-height: 112px;
    }
    [data-testid="stMetricLabel"] {
      color: var(--text-color);
      opacity: 0.78;
    }
    [data-testid="stMetricValue"] {
      color: var(--text-color);
    }
    [data-testid="stSidebar"] {
      border-right: 1px solid rgba(128, 128, 128, 0.18);
    }
    [data-testid="stSidebarNav"] {
      display: none;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label {
      border-radius: 8px;
      margin: 2px 0;
      padding: 6px 8px;
    }
    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
      background: var(--secondary-background-color);
    }
    .source-card {
      background: var(--secondary-background-color);
      border-left: 4px solid #4c78ff;
      border: 1px solid rgba(128, 128, 128, 0.20);
      border-left-width: 4px;
      border-radius: 8px;
      padding: 10px 14px;
      margin: 6px 0;
    }
    div[data-testid="stProgress"] > div {
      border-radius: 999px;
    }
    [data-testid="stExpander"] {
      border: 1px solid rgba(128, 128, 128, 0.20);
      border-radius: 10px;
    }
    [data-baseweb="textarea"],
    [data-baseweb="input"] {
      border-radius: 8px;
    }
    .dashboard-panel {
      background: var(--secondary-background-color);
      border: 1px solid rgba(128, 128, 128, 0.20);
      border-radius: 14px;
      padding: 18px;
      min-height: 180px;
      margin-top: 8px;
    }
    .empty-state {
      border: 1px dashed rgba(128, 128, 128, 0.35);
      border-radius: 12px;
      padding: 22px;
      text-align: center;
      color: var(--text-color);
      opacity: 0.82;
      margin: 8px 0;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.title("Study Assistant")
    st.caption("Student learning workspace")
    if demo_mode_enabled():
        st.warning("Demo mode: no API key configured")
    page = st.radio(
        "Navigate",
        [
            "🏠 Dashboard",
            "📄 Upload Documents",
            "📅 Personalized Study Plan",
            "💬 AI Tutor",
            "📝 Quiz Generator",
            "📊 Performance Analysis",
            "✅ Teacher Review",
        ],
    )

if page == "🏠 Dashboard":
    render_dashboard(student_id)
elif page == "📄 Upload Documents":
    render_upload_documents(student_id)
elif page == "📅 Personalized Study Plan":
    render_study_plan(student_id)
elif page == "💬 AI Tutor":
    render_ai_tutor(student_id)
elif page == "📝 Quiz Generator":
    render_quiz_generator(student_id)
elif page == "📊 Performance Analysis":
    render_performance(student_id)
else:
    render_teacher_review(student_id)
