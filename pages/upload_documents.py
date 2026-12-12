from pathlib import Path
import streamlit as st

from utils.config import UPLOAD_DIR
from database.db import add_document, list_documents, delete_document, update_document_status
from rag.document_processor import process_document
from rag.vector_store import clear_collection


def render_upload_documents(student_id: int):
    st.title("Upload Study Documents")
    st.caption("Upload PDF, DOCX, or TXT material for RAG retrieval")

    documents = list_documents()
    completed = sum(1 for document in documents if document["status"] == "completed")
    failed = sum(1 for document in documents if document["status"] == "failed")
    metric1, metric2, metric3 = st.columns(3)
    metric1.metric("Uploaded", len(documents))
    metric2.metric("Processed", completed)
    metric3.metric("Needs attention", failed)
    st.markdown("<div style='height: 10px'></div>", unsafe_allow_html=True)

    uploaded = st.file_uploader(
        "Choose study files",
        type=["pdf", "docx", "txt"],
        accept_multiple_files=True,
    )
    col1, col2 = st.columns(2)
    with col1:
        process = st.button("Process uploaded files", type="primary")
    with col2:
        clear = st.button("Clear document index")

    if st.button("Load clearly labeled demo sample"):
        source = Path("data") / "demo_study_notes.txt"
        destination = UPLOAD_DIR / "DEMO_SAMPLE_study_notes.txt"
        destination.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        existing = next(
            (
                document for document in documents
                if document["name"] == "DEMO_SAMPLE_study_notes.txt"
            ),
            None,
        )
        if existing:
            if existing["status"] != "completed":
                result = process_document(existing["id"], str(destination))
                if not result["success"]:
                    st.error(f"Demo sample processing failed: {result['error']}")
                    return
            st.success("The clearly labeled demo sample is already loaded.")
        else:
            document_id = add_document(
                "DEMO_SAMPLE_study_notes.txt",
                "txt",
                str(destination),
                status="processing",
            )
            result = process_document(document_id, str(destination))
            if not result["success"]:
                st.error(f"Demo sample processing failed: {result['error']}")
                return
            st.success(
                f"Demo sample loaded ({result['chunk_count']} chunks). "
                "This document is clearly labeled as demo content."
            )
        st.rerun()

    if clear:
        clear_collection()
        st.success("The vector index was cleared. Reprocess documents before asking questions.")
        st.rerun()

    if process and uploaded:
        for file in uploaded:
            suffix = Path(file.name).suffix.lower()
            safe_name = Path(file.name).name
            destination = UPLOAD_DIR / safe_name
            destination.write_bytes(file.getbuffer())
            document_id = add_document(safe_name, suffix.lstrip("."), str(destination), status="processing")
            result = process_document(document_id, str(destination))
            if result["success"]:
                st.success(
                    f"{safe_name}: completed ({result['chunk_count']} chunks, "
                    f"{result['page_count']} pages/sections)"
                )
            else:
                st.error(f"{safe_name}: processing failed - {result['error']}")
        st.rerun()
    elif process:
        st.info("Select at least one document to process.")

    st.subheader("Uploaded documents")
    if not documents:
        st.info("No documents uploaded yet.")
        return
    for document in documents:
        columns = st.columns([4, 2, 2, 1])
        columns[0].write(document["name"])
        columns[1].write(document["status"])
        columns[2].write(f"{document['page_count']} pages/sections")
        if columns[3].button("Remove", key=f"remove-{document['id']}"):
            delete_document(document["id"])
            st.rerun()
