from langchain_text_splitters import RecursiveCharacterTextSplitter


def split_sections(sections: list[dict], chunk_size: int = 1000, chunk_overlap: int = 150) -> list[dict]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = []
    for section in sections:
        for index, piece in enumerate(splitter.split_text(section["text"])):
            if piece.strip():
                chunks.append({
                    "text": piece.strip(),
                    "document_name": section["document_name"],
                    "page": section.get("page"),
                    "section": section.get("section"),
                    "chunk_index": index,
                })
    return chunks
