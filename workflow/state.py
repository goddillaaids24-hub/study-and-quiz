from typing import TypedDict, Any


class StudyState(TypedDict, total=False):
    exam_date: str
    hours_per_day: float
    topic: str
    question: str
    difficulty: str
    question_count: int
    question_type: str
    plan: dict
    tutor: dict
    quiz: dict
    learning_package: dict
