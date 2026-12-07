
"""Persistent ChromaDB storage using local FastEmbed embeddings."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import chromadb
from fastembed import TextEmbedding

from edusaathi_agent.config.settings import VECTOR_STORE_PATH


COLLECTION_NAME = "edusaathi_knowledge"
EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

_embedding_model = None


def get_chroma_client():
    """Create a persistent ChromaDB client."""
    database_path = Path(VECTOR_STORE_PATH)
    database_path.mkdir(parents=True, exist_ok=True)

    return chromadb.PersistentClient(path=str(database_path))


def get_embedding_model():
    """Load the local FastEmbed model once and reuse it."""
    global _embedding_model

    if _embedding_model is None:
        _embedding_model = TextEmbedding(
            model_name=EMBEDDING_MODEL
        )

    return _embedding_model


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Convert text into numerical vectors using FastEmbed."""
    if not texts:
        return []

    model = get_embedding_model()
    embeddings = list(model.embed(texts))

    return [embedding.tolist() for embedding in embeddings]


def get_knowledge_collection():
    """Get or create the persistent ChromaDB collection."""
    client = get_chroma_client()

    return client.get_or_create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )


def _clean_metadata(metadata: dict[str, Any]) -> dict[str, Any]:
    """Convert metadata into ChromaDB-compatible values."""
    cleaned = {}

    for key, value in metadata.items():
        if value is None:
            continue

        if isinstance(value, (str, int, float, bool)):
            cleaned[key] = value
        else:
            cleaned[key] = str(value)

    return cleaned


def upsert_chunks(chunks: list[dict]) -> int:
    """Generate embeddings and insert or update knowledge chunks."""
    if not chunks:
        return 0

    collection = get_knowledge_collection()

    ids = []
    documents = []
    metadatas = []

    for chunk in chunks:
        chunk_id = chunk.get("chunk_id")
        content = chunk.get("content")

        if not isinstance(chunk_id, str) or not chunk_id:
            raise ValueError("Every chunk must have a valid chunk_id.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError(f"Chunk {chunk_id} has empty content.")

        metadata = {
            key: value
            for key, value in chunk.items()
            if key not in {"chunk_id", "content"}
        }

        ids.append(chunk_id)
        documents.append(content.strip())
        metadatas.append(_clean_metadata(metadata))

    embeddings = generate_embeddings(documents)

    collection.upsert(
        ids=ids,
        documents=documents,
        metadatas=metadatas,
        embeddings=embeddings,
    )

    return len(ids)


def get_collection_count() -> int:
    """Return the number of stored knowledge chunks."""
    return get_knowledge_collection().count()


def delete_knowledge_collection() -> None:
    """Delete the entire knowledge collection."""
    get_chroma_client().delete_collection(name=COLLECTION_NAME)
