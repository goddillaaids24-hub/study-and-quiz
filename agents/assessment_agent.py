import re

from rag.retriever import retrieve
from utils.llm import invoke_json


def assessment_agent(topic: str, difficulty: str, number: int, question_type: str) -> dict:
    number = max(1, min(int(number), 20))
    sources = retrieve(topic, k=8)
    if not sources:
        return {
            "questions": [],
            "citations": [],
            "message": "The uploaded documents do not contain sufficient information to generate a grounded quiz.",
        }
    context = "\n\n".join(
        f"[Source: {s['document_name']}; page={s['page']}; section={s['section']}]\n{s['text']}"
        for s in sources
    )
    prompt = f"""Generate {number} {difficulty.lower()}-difficulty quiz questions about "{topic}"
from the supplied context only. Question type: {question_type}.
Return a JSON array of objects with: question, type, options (array for MCQs or True/False;
use [] for short answer), answer, explanation, supported_by (source name and page/section).
Do not invent facts or citations. If one source is not enough, state that in explanation and omit it.

Context:
{context}
"""
    parsed = invoke_json(prompt, "You are a document-grounded assessment agent.")
    if isinstance(parsed, list):
        questions = []
        for item in parsed[:number]:
            if not isinstance(item, dict) or not item.get("question") or not item.get("answer"):
                continue
            citation = _grounded_citation(
                sources,
                str(item["question"]),
                str(item["answer"]),
            )
            questions.append({
                "question": str(item["question"]),
                "type": str(item.get("type", question_type)),
                "options": item.get("options", []) if isinstance(item.get("options"), list) else [],
                "answer": str(item["answer"]),
                "explanation": str(item.get("explanation", "Explanation is based on the retrieved study material.")),
                "supported_by": citation,
            })
    else:
        questions = _demo_generate_questions(topic, question_type, number, sources)
    return {"questions": questions, "citations": sources}


def _grounded_citation(sources: list[dict], question: str, answer: str) -> str:
    searchable = f"{question} {answer}".lower()
    for source in sources:
        source_text = source["text"].lower()
        words = [word for word in re.findall(r"[a-zA-Z][a-zA-Z-]{3,}", answer.lower()) if word]
        if (
            answer.lower() in source_text
            or any(word in source_text for word in words)
            or any(word in source_text for word in re.findall(r"[a-zA-Z][a-zA-Z-]{4,}", searchable))
        ):
            citation = source["document_name"]
            if source.get("page"):
                citation += f", page {source['page']}"
            elif source.get("section"):
                citation += f", section {source['section']}"
            return citation
    source = sources[0]
    citation = source["document_name"]
    if source.get("page"):
        citation += f", page {source['page']}"
    elif source.get("section"):
        citation += f", section {source['section']}"
    return citation


def _demo_generate_questions(topic: str, question_type: str, number: int, sources: list[dict]) -> list[dict]:
    sentences = []
    for source in sources:
        for sentence in re.findall(r"[^.!?]+[.!?]", source["text"]):
            sentence = sentence.strip()
            if len(sentence) > 35:
                sentences.append((sentence, source))
    questions = []
    for index in range(number):
        if not sentences:
            break
        sentence, source = sentences[index % len(sentences)]
        citation = source["document_name"]
        if source.get("page"):
            citation += f", page {source['page']}"
        elif source.get("section"):
            citation += f", section {source['section']}"
        effective_type = "MCQ" if question_type == "Mixed" else question_type
        if effective_type == "True/False":
            questions.append({
                "question": f"True or False: {sentence}",
                "type": "True/False",
                "options": ["True", "False"],
                "answer": "True",
                "explanation": "This statement is reproduced from the uploaded source.",
                "supported_by": citation,
            })
        elif effective_type == "Short Answer":
            words = re.findall(r"\b[A-Za-z][A-Za-z-]{3,}\b", sentence)
            answer = words[0] if words else topic
            questions.append({
                "question": f"According to the uploaded material, what topic or term is discussed in: \"{sentence[:220]}\"?",
                "type": "Short Answer",
                "options": [],
                "answer": answer,
                "explanation": f"The phrase appears in the source passage: {sentence}",
                "supported_by": citation,
            })
        else:
            words = re.findall(r"\b[A-Za-z][A-Za-z-]{3,}\b", sentence)
            correct = words[0] if words else topic
            distractors = [f"{topic} (not stated)", "No information provided", "A different concept"]
            questions.append({
                "question": f"Which term is supported by this passage: \"{sentence[:220]}\"?",
                "type": "MCQ",
                "options": [correct, *distractors],
                "answer": correct,
                "explanation": f"This answer is taken from the source passage.",
                "supported_by": citation,
            })
    return questions


def evaluate_answers(questions: list[dict], responses: dict[int, str], weak_topic: str) -> dict:
    if not questions:
        return {"score": 0.0, "correct": 0, "total": 0, "results": [], "weak_topics": [weak_topic]}
    results = []
    correct_count = 0
    for index, question in enumerate(questions):
        response = (responses.get(index, "") or "").strip()
        answer = str(question["answer"]).strip()
        normalized_response = re.sub(r"[^a-z0-9]+", "", response.lower())
        normalized_answer = re.sub(r"[^a-z0-9]+", "", answer.lower())
        correct = bool(normalized_response) and normalized_response == normalized_answer
        if correct:
            correct_count += 1
        results.append({
            "question": question["question"],
            "student_answer": response or "(No answer)",
            "correct_answer": answer,
            "correct": correct,
            "explanation": question["explanation"],
            "supported_by": question.get("supported_by", ""),
        })
    score = round(correct_count * 100.0 / len(questions), 1)
    weak_topics = [] if score >= 80 else [weak_topic]
    return {
        "score": score,
        "correct": correct_count,
        "total": len(questions),
        "results": results,
        "weak_topics": weak_topics,
    }
