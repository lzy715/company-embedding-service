import os
from functools import lru_cache
from pathlib import Path
from typing import List

from sentence_transformers import SentenceTransformer

DEFAULT_MODEL_NAME = "BAAI/bge-m3"
DEFAULT_LOCAL_MODEL_PATH = str(
    Path.home()
    / ".cache"
    / "huggingface"
    / "hub"
    / "models--BAAI--bge-m3"
    / "snapshots"
    / "5617a9f61b028005a4858fdac845db406aefb181"
)

# 尽量离线运行，避免运行时回源
os.environ.setdefault("HF_HUB_OFFLINE", "1")


@lru_cache(maxsize=1)
def get_model() -> SentenceTransformer:
    model_path = os.getenv("EMBEDDING_MODEL_PATH") or DEFAULT_LOCAL_MODEL_PATH
    return SentenceTransformer(model_path)


def embed_texts(texts: List[str]) -> List[List[float]]:
    if not texts:
        return []
    model = get_model()
    vectors = model.encode(texts, normalize_embeddings=True)
    return [vector.tolist() for vector in vectors]


def similarity_scores(query: str, candidates: List[str]) -> List[float]:
    if not candidates:
        return []
    model = get_model()
    embeddings = model.encode([query] + candidates, normalize_embeddings=True)
    query_vec = embeddings[0]
    candidate_vecs = embeddings[1:]
    return [float(query_vec @ vec) for vec in candidate_vecs]
