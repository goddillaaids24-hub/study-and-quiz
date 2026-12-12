import re

from rag.retriever import retrieve
from utils.helpers import citation_text, make_citations
from utils.llm import invoke_text


def tutor_agent(question: str = "", topic: str = "") -> dict:
    query = clean_query = " ".join(part for part in (topic, question) if part).strip()
    if not clean_query:
        return {
            "answer": "Please enter a topic or question.",
            "summary": "",
            "revision_notes": [],
            "examples": [],
            "citations": [],
        }
    sources = retrieve(query, k=6)
    if not sources:
        return {
            "answer": "The uploaded documents do not contain sufficient information to answer this request.",
            "summary": "No supported summary could be generated because no relevant document text was retrieved.",
            "revision_notes": [],
            "examples": [],
            "citations": [],
        }
    context = "\n\n".join(
        f"[Source: {s['document_name']}; page={s['page']}; section={s['section']}]\n{s['text']}"
        for s in sources
    )
    prompt = f"""Use only the supplied source context. Explain the request in simple language,
provide examples only if supported, and state if the documents are insufficient.
Identify any contradictions between sources.
Do not invent citations. Request: {clean_query}

Context:
{context}
"""
    answer = invoke_text(
        prompt,
        "You are a grounded tutor. Answer only from uploaded source context and cite source names/pages/sections.",
    )
    if not answer:
        answer = f"Based on the retrieved uploaded material:\n\n{sources[0]['text'][:1400]}"
        answer += "\n\nSources: " + citation_text(make_citations(sources))
    sentences = re.findall(r"[^.!?]+[.!?]", " ".join(s["text"] for s in sources))
    revision_notes = [sentence.strip() for sentence in sentences[:5] if len(sentence.strip()) > 20]
    return {
        "answer": answer,
        "summary": answer,
        "revision_notes": revision_notes,
        "examples": [],
        "citations": make_citations(sources),
    }
