from rag.text_splitter import split_sections
from utils.helpers import make_citations


def test_split_sections_preserves_source_metadata():
    chunks = split_sections([{
        "text": "Photosynthesis converts light energy.",
        "document_name": "biology.pdf",
        "page": 3,
        "section": None,
    }])
    assert chunks
    assert chunks[0]["document_name"] == "biology.pdf"
    assert chunks[0]["page"] == 3


def test_make_citations_is_unique():
    sources = [
        {"document_name": "notes.pdf", "page": 2},
        {"document_name": "notes.pdf", "page": 2},
        {"document_name": "notes.pdf", "page": 3},
    ]
    citations = make_citations(sources)
    assert len(citations) == 2
