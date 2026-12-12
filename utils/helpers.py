import re
from datetime import date, timedelta


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text or "")
    return text.strip()


def make_citations(sources: list[dict]) -> list[dict]:
    unique = {}
    for source in sources:
        key = (source.get("document_name"), source.get("page"))
        unique[key] = source
    return list(unique.values())


def citation_text(sources: list[dict]) -> str:
    parts = []
    for source in sources:
        name = source.get("document_name", "Unknown document")
        page = source.get("page")
        section = source.get("section")
        if page:
            parts.append(f"{name}, page {page}")
        elif section:
            parts.append(f"{name}, section {section}")
        else:
            parts.append(name)
    return "; ".join(parts) if parts else "No source retrieved"


def split_schedule(topics: list[str], exam_date: date, hours_per_day: float) -> dict:
    today = date.today()
    if exam_date <= today:
        exam_date = today + timedelta(days=14)
    days = max(1, (exam_date - today).days)
    daily = []
    if not topics:
        return {"daily": daily, "weekly": [], "days_available": days}
    topics_per_day = max(1, len(topics) * 1.0 / max(days, 1))
    cursor = 0
    for offset in range(days):
        scheduled = []
        while cursor < len(topics) and len(scheduled) < max(1, round(topics_per_day)):
            scheduled.append(topics[cursor])
            cursor += 1
        if scheduled:
            daily.append({
                "date": (today + timedelta(days=offset)).isoformat(),
                "topics": scheduled,
                "hours": round(hours_per_day, 1),
            })
        if cursor >= len(topics):
            break
    weekly = []
    for index in range(0, len(daily), 7):
        block = daily[index:index + 7]
        weekly.append({
            "week": (index // 7) + 1,
            "dates": f"{block[0]['date']} to {block[-1]['date']}",
            "topics": sorted({topic for item in block for topic in item["topics"]}),
            "hours": round(sum(item["hours"] for item in block), 1),
        })
    return {"daily": daily, "weekly": weekly, "days_available": days}
