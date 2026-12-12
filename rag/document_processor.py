from rag.document_loader import load_document
from rag.text_splitter import split_sections
from rag.vector_store import add_chunks, remove_document_chunks
from database.db import update_document_status


def process_document(document_id: int, path: str) -> dict:
    try:
        from pathlib import Path
        remove_document_chunks(Path(path).name)
        sections, page_count = load_document(path)
        chunks = split_sections(sections)
        count = add_chunks(chunks)
        update_document_status(document_id, "completed", page_count)
        return {"success": True, "page_count": page_count, "chunk_count": count}
    except Exception as exc:
        update_document_status(document_id, "failed")
        return {"success": False, "error": str(exc)}
