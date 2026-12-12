from datetime import date

from langgraph.graph import StateGraph, END

from workflow.state import StudyState
from agents.planning_agent import planning_agent
from agents.tutor_agent import tutor_agent
from agents.assessment_agent import assessment_agent


def planning_node(state: StudyState) -> StudyState:
    exam_date = date.fromisoformat(state["exam_date"])
    state["plan"] = planning_agent(exam_date, state.get("hours_per_day", 2.0))
    return state


def tutor_node(state: StudyState) -> StudyState:
    plan = state.get("plan", {})
    topic = state.get("topic") or (plan.get("topics", [""])[0] if plan.get("topics") else "")
    state["tutor"] = tutor_agent(
        question=state.get("question", ""),
        topic=topic,
    )
    return state


def assessment_node(state: StudyState) -> StudyState:
    plan = state.get("plan", {})
    topic = state.get("topic") or (plan.get("topics", [""])[0] if plan.get("topics") else "")
    state["quiz"] = assessment_agent(
        topic=topic,
        difficulty=state.get("difficulty", "Medium"),
        number=state.get("question_count", 5),
        question_type=state.get("question_type", "MCQ"),
    )
    state["learning_package"] = {
        "study_plan": state["plan"],
        "tutor_material": state["tutor"],
        "quiz": state["quiz"],
        "approval_status": "pending",
    }
    return state


def build_workflow():
    graph = StateGraph(StudyState)
    graph.add_node("planning", planning_node)
    graph.add_node("tutor", tutor_node)
    graph.add_node("assessment", assessment_node)
    graph.set_entry_point("planning")
    graph.add_edge("planning", "tutor")
    graph.add_edge("tutor", "assessment")
    graph.add_edge("assessment", END)
    return graph.compile()


def run_learning_workflow(
    exam_date: str,
    hours_per_day: float,
    topic: str = "",
    difficulty: str = "Medium",
    question_count: int = 5,
    question_type: str = "MCQ",
) -> dict:
    workflow = build_workflow()
    return workflow.invoke({
        "exam_date": exam_date,
        "hours_per_day": hours_per_day,
        "topic": topic,
        "difficulty": difficulty,
        "question_count": question_count,
        "question_type": question_type,
    })
