from pathlib import Path

import chromadb
from chromadb.config import Settings

from utils.config import CHROMA_PATH
from rag.embeddings import embed_texts


def get_collection():
    CHROMA_PATH.mkdir(parents=True, exist_ok=True)
    client = chromadb.PersistentClient(
        path=str(CHROMA_PATH),
        settings=Settings(anonymized_telemetry=False),
    )
    return client.get_or_create_collection(
        name="study_documents",
        metadata={"hnsw:space": "cosine"},
    )


def clear_collection():
    collection = get_collection()
    ids = collection.get().get("ids", [])
    if ids:
        collection.delete(ids=ids)


def remove_document_chunks(document_name: str):
    collection = get_collection()
    collection.delete(where={"document_name": document_name})


def add_chunks(chunks: list[dict]):
    if not chunks:
        return 0
    collection = get_collection()
    texts = [chunk["text"] for chunk in chunks]
    embeddings = embed_texts(texts)
    ids = []
    metadatas = []
    for index, chunk in enumerate(chunks):
        ids.append(f"{chunk['document_name']}::{chunk.get('page')}::{chunk.get('section')}::{chunk['chunk_index']}::{index}")
        metadatas.append({
            "document_name": chunk["document_name"],
            "page": str(chunk["page"]) if chunk.get("page") is not None else "",
            "section": chunk.get("section") or "",
        })
    collection.upsert(ids=ids, embeddings=embeddings, documents=texts, metadatas=metadatas)
    return len(chunks)
