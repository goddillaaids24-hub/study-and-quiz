from dataclasses import dataclass, asdict
from typing import Optional


@dataclass
class DocumentRecord:
    id: int
    name: str
    file_type: str
    file_path: str
    page_count: int
    status: str
    uploaded_at: str

    def to_dict(self):
        return asdict(self)


@dataclass
class QuizAttempt:
    id: int
    student_id: int
    topic: str
    difficulty: str
    score: float
    answers_json: str
    weak_topics_json: str
    created_at: str
