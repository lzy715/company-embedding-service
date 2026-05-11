from sentence_transformers import SentenceTransformer
from typing import List

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
_model = None


def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(MODEL_NAME)
    return _model


def embed_texts(texts: List[str]) -> List[List[float]]:
    model = get_model()
    vectors = model.encode(texts, normalize_embeddings=True)
    return [vector.tolist() for vector in vectors]


def similarity_scores(query: str, candidates: List[str]) -> List[float]:
    model = get_model()
    embeddings = model.encode([query] + candidates, normalize_embeddings=True)
    query_vec = embeddings[0]
    candidate_vecs = embeddings[1:]
    return [float(query_vec @ vec) for vec in candidate_vecs]
