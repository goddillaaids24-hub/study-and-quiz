import json
import sqlite3
from pathlib import Path
from typing import Any, Iterable

from utils.config import DATABASE_PATH


SCHEMA = """
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    file_type TEXT NOT NULL,
    file_path TEXT NOT NULL,
    page_count INTEGER DEFAULT 0,
    status TEXT DEFAULT 'pending',
    uploaded_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS study_plans (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    exam_date TEXT,
    hours_per_day REAL,
    topics_json TEXT,
    priorities_json TEXT,
    schedule_json TEXT,
    objectives_json TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS summaries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    topic TEXT,
    content TEXT,
    citations_json TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS quizzes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    topic TEXT,
    difficulty TEXT,
    question_type TEXT,
    questions_json TEXT,
    status TEXT DEFAULT 'draft',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS quiz_attempts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    topic TEXT,
    difficulty TEXT,
    score REAL,
    answers_json TEXT,
    weak_topics_json TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS teacher_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER,
    package_json TEXT,
    status TEXT DEFAULT 'pending',
    feedback TEXT,
    edited_package_json TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
);
"""


def get_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_db():
    with get_connection() as conn:
        conn.executescript(SCHEMA)


def ensure_default_student(name: str = "Student") -> int:
    initialize_db()
    with get_connection() as conn:
        row = conn.execute("SELECT id FROM students ORDER BY id LIMIT 1").fetchone()
        if row:
            return int(row["id"])
        cur = conn.execute("INSERT INTO students(name) VALUES (?)", (name,))
        return int(cur.lastrowid)


def add_document(name: str, file_type: str, file_path: str, page_count: int = 0, status: str = "pending") -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO documents(name,file_type,file_path,page_count,status) VALUES(?,?,?,?,?)",
            (name, file_type, file_path, page_count, status),
        )
        return int(cur.lastrowid)


def update_document_status(document_id: int, status: str, page_count: int | None = None):
    with get_connection() as conn:
        if page_count is None:
            conn.execute("UPDATE documents SET status=? WHERE id=?", (status, document_id))
        else:
            conn.execute(
                "UPDATE documents SET status=?, page_count=? WHERE id=?",
                (status, page_count, document_id),
            )


def list_documents():
    with get_connection() as conn:
        return [dict(row) for row in conn.execute("SELECT * FROM documents ORDER BY uploaded_at DESC")]


def delete_document(document_id: int):
    document_name = None
    with get_connection() as conn:
        row = conn.execute(
            "SELECT name,file_path FROM documents WHERE id=?",
            (document_id,),
        ).fetchone()
        conn.execute("DELETE FROM documents WHERE id=?", (document_id,))
    if row:
        document_name = row["name"]
        path = Path(row["file_path"])
        if path.exists() and path.is_file():
            path.unlink()
    if document_name:
        from rag.vector_store import remove_document_chunks
        remove_document_chunks(document_name)


def save_study_plan(student_id: int, exam_date: str, hours: float, plan: dict):
    with get_connection() as conn:
        conn.execute(
            """INSERT INTO study_plans(student_id,exam_date,hours_per_day,topics_json,
               priorities_json,schedule_json,objectives_json)
               VALUES(?,?,?,?,?,?,?)""",
            (
                student_id,
                exam_date,
                hours,
                json.dumps(plan.get("topics", [])),
                json.dumps(plan.get("priorities", [])),
                json.dumps(plan.get("schedule", {})),
                json.dumps(plan.get("objectives", [])),
            ),
        )


def list_study_plans(student_id: int):
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM study_plans WHERE student_id=? ORDER BY created_at DESC",
            (student_id,),
        )]


def save_summary(student_id: int, topic: str, content: str, citations: list[dict]):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO summaries(student_id,topic,content,citations_json) VALUES(?,?,?,?)",
            (student_id, topic, content, json.dumps(citations)),
        )


def list_summaries(student_id: int):
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM summaries WHERE student_id=? ORDER BY created_at DESC",
            (student_id,),
        )]


def save_quiz(student_id: int, topic: str, difficulty: str, question_type: str, questions: list[dict]) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO quizzes(student_id,topic,difficulty,question_type,questions_json,status) VALUES(?,?,?,?,?,?)",
            (student_id, topic, difficulty, question_type, json.dumps(questions), "draft"),
        )
        return int(cur.lastrowid)


def list_quizzes(student_id: int):
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM quizzes WHERE student_id=? ORDER BY created_at DESC",
            (student_id,),
        )]


def save_quiz_attempt(student_id: int, topic: str, difficulty: str, score: float,
                      answers: list[dict], weak_topics: list[str]):
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO quiz_attempts(student_id,topic,difficulty,score,answers_json,weak_topics_json) VALUES(?,?,?,?,?,?)",
            (student_id, topic, difficulty, score, json.dumps(answers), json.dumps(weak_topics)),
        )
        return int(cur.lastrowid)


def list_quiz_attempts(student_id: int):
    with get_connection() as conn:
        return [dict(row) for row in conn.execute(
            "SELECT * FROM quiz_attempts WHERE student_id=? ORDER BY created_at DESC",
            (student_id,),
        )]


def save_teacher_review(student_id: int, package: dict) -> int:
    with get_connection() as conn:
        cur = conn.execute(
            "INSERT INTO teacher_reviews(student_id,package_json,status) VALUES(?,?,?)",
            (student_id, json.dumps(package), "pending"),
        )
        return int(cur.lastrowid)


def latest_teacher_review(student_id: int):
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM teacher_reviews WHERE student_id=? ORDER BY created_at DESC LIMIT 1",
            (student_id,),
        ).fetchone()
        return dict(row) if row else None


def update_teacher_review(review_id: int, status: str, feedback: str, package: dict):
    with get_connection() as conn:
        conn.execute(
            """UPDATE teacher_reviews SET status=?, feedback=?, edited_package_json=?,
               updated_at=CURRENT_TIMESTAMP WHERE id=?""",
            (status, feedback, json.dumps(package), review_id),
        )
