from utils.config import EMBEDDING_MODEL


_model = None
_model_error = None


def get_embedding_model():
    global _model, _model_error
    if _model is None:
        try:
            from sentence_transformers import SentenceTransformer
            _model = SentenceTransformer(EMBEDDING_MODEL)
        except Exception as exc:
            _model_error = str(exc)
            raise RuntimeError(
                "Sentence Transformer embedding model could not be loaded. "
                f"{_model_error}"
            ) from exc
    return _model


def embed_texts(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []
    model = get_embedding_model()
    vectors = model.encode(texts, show_progress_bar=False, convert_to_numpy=True)
    return [vector.tolist() for vector in vectors]
