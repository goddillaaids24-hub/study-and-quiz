import re
from datetime import date

from rag.retriever import retrieve
from utils.helpers import split_schedule, clean_text
from utils.llm import invoke_json


def _extract_topics(sources: list[dict], limit: int = 12) -> list[str]:
    candidates = []
    pattern = re.compile(r"(?m)^\s*(?:#{1,6}\s*)?([A-Z][A-Za-z0-9 &()/.-]{2,60})\s*$")
    for source in sources:
        for line in source["text"].splitlines():
            line = clean_text(line)
            match = pattern.match(line)
            if match:
                candidate = clean_text(match.group(1))
                if (
                    len(candidate) <= 45
                    and not any(character in candidate for character in ".!?")
                    and candidate not in candidates
                ):
                    candidates.append(candidate)
    if candidates:
        return candidates[:limit]
    stop = {"the", "and", "for", "with", "from", "this", "that", "are", "was", "have", "has"}
    words = re.findall(r"\b[A-Za-z][A-Za-z-]{4,}\b", " ".join(s["text"] for s in sources))
    frequencies = {}
    for word in words:
        key = word.lower()
        if key not in stop:
            frequencies[key] = frequencies.get(key, 0) + 1
    return [word.title() for word, _ in sorted(
        frequencies.items(), key=lambda item: (-item[1], item[0])
    )[:limit]]


def planning_agent(exam_date: date, hours_per_day: float) -> dict:
    sources = retrieve(
        "subjects topics subtopics syllabus learning objectives important difficult concepts",
        k=12,
    )
    if not sources:
        return {
            "topics": [],
            "priorities": [],
            "schedule": {"daily": [], "weekly": [], "days_available": 0},
            "objectives": [],
            "citations": [],
            "message": "No uploaded document content is available for planning.",
        }
    prompt = f"""Analyze the following uploaded-document excerpts.
Create a JSON object with topics (array), priorities (array of objects with topic and reason),
and objectives (array).
Only include topics directly supported by these excerpts.
Exam date: {exam_date.isoformat()}
Available hours per day: {hours_per_day}

Excerpts:
{chr(10).join(f"[{s['document_name']} page={s['page']} section={s['section']}] {s['text'][:900]}" for s in sources)}
"""
    parsed = invoke_json(prompt, "You are a study planning agent. Return supported facts only.")
    if isinstance(parsed, dict):
        document_text = " ".join(source["text"] for source in sources).lower()
        topics = [
            clean_text(str(item))
            for item in parsed.get("topics", [])
            if str(item).strip() and str(item).lower() in document_text
        ]
        priorities = [
            priority
            for priority in parsed.get("priorities", [])
            if not isinstance(priority, dict)
            or str(priority.get("topic", "")).lower() in document_text
        ]
        objectives = [
            clean_text(str(item))
            for item in parsed.get("objectives", [])
            if str(item).strip()
        ]
    else:
        topics = _extract_topics(sources)
        priorities = [
            {"topic": topic, "reason": "Identified from uploaded study material"}
            for topic in topics
        ]
        objectives = [f"Understand and review {topic}" for topic in topics[:5]]
    topics = list(dict.fromkeys(topics))
    return {
        "topics": topics,
        "priorities": priorities,
        "schedule": split_schedule(topics, exam_date, hours_per_day),
        "objectives": objectives,
        "citations": sources,
    }
