import os
from typing import List

from fastapi import FastAPI
from pydantic import BaseModel, Field

from app.embedding import embed_texts, similarity_scores, DEFAULT_MODEL_NAME
from app.normalizer import normalize_company_name

app = FastAPI(title="Company Embedding Service", version="0.3.0")


class EmbedRequest(BaseModel):
    texts: List[str] = Field(default_factory=list, description="Texts to embed")
    normalize: bool = Field(default=True, description="Whether to normalize company names first")


class EmbedItem(BaseModel):
    text: str
    normalizedText: str
    vector: List[float]


class EmbedResponse(BaseModel):
    model: str
    items: List[EmbedItem]


class SimilarityRequest(BaseModel):
    query: str
    candidates: List[str] = Field(default_factory=list)
    normalize: bool = Field(default=True, description="Whether to normalize company names first")


class SimilarityItem(BaseModel):
    text: str
    normalizedText: str
    score: float


class SimilarityResponse(BaseModel):
    model: str
    query: str
    normalizedQuery: str
    items: List[SimilarityItem]


@app.get("/health")
def health():
    return {
        "status": "ok",
        "model": os.getenv("EMBEDDING_MODEL_NAME", DEFAULT_MODEL_NAME),
        "normalize": True,
    }


@app.post("/embed", response_model=EmbedResponse)
def embed(req: EmbedRequest):
    normalized = [normalize_company_name(text) if req.normalize else text for text in req.texts]
    vectors = embed_texts(normalized)
    items = [
        EmbedItem(text=raw, normalizedText=norm, vector=vector)
        for raw, norm, vector in zip(req.texts, normalized, vectors)
    ]
    return EmbedResponse(
        model=os.getenv("EMBEDDING_MODEL_NAME", DEFAULT_MODEL_NAME),
        items=items,
    )


@app.post("/similarity", response_model=SimilarityResponse)
def similarity(req: SimilarityRequest):
    normalized_query = normalize_company_name(req.query) if req.normalize else req.query
    normalized_candidates = [normalize_company_name(text) if req.normalize else text for text in req.candidates]
    scores = similarity_scores(normalized_query, normalized_candidates)
    items = [
        SimilarityItem(text=raw, normalizedText=norm, score=round(score * 100, 4))
        for raw, norm, score in zip(req.candidates, normalized_candidates, scores)
    ]
    items.sort(key=lambda x: x.score, reverse=True)
    return SimilarityResponse(
        model=os.getenv("EMBEDDING_MODEL_NAME", DEFAULT_MODEL_NAME),
        query=req.query,
        normalizedQuery=normalized_query,
        items=items,
    )
