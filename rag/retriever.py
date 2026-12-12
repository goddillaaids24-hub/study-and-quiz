from rag.embeddings import embed_texts
from rag.vector_store import get_collection


def retrieve(query: str, k: int = 5) -> list[dict]:
    if not query.strip():
        return []
    collection = get_collection()
    count = collection.count()
    if count <= 0:
        return []
    try:
        embedding = embed_texts([query])[0]
    except RuntimeError as exc:
        return []
    n_results = min(max(1, k), count)
    result = collection.query(
        query_embeddings=[embedding],
        n_results=n_results,
        include=["documents", "metadatas", "distances"],
    )
    sources = []
    for index, text in enumerate(result["documents"][0]):
        metadata = result["metadatas"][0][index]
        distance = result["distances"][0][index]
        page = metadata.get("page")
        sources.append({
            "text": text,
            "document_name": metadata.get("document_name", "Unknown document"),
            "page": int(page) if page else None,
            "section": metadata.get("section") or None,
            "distance": distance,
        })
    return sources
