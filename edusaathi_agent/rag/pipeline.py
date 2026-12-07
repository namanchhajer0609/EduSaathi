
"""End-to-end knowledge ingestion pipeline for EduSaathi."""

from __future__ import annotations

from pathlib import Path

from edusaathi_agent.config.settings import KNOWLEDGE_PATH
from edusaathi_agent.rag.ingestion import prepare_knowledge_chunks
from edusaathi_agent.rag.vector_store import (
    get_collection_count,
    upsert_chunks,
)


def ingest_knowledge_base(
    knowledge_root: Path | str = KNOWLEDGE_PATH,
    chunk_size: int = 1000,
    overlap: int = 150,
) -> dict:
    """
    Read knowledge documents, create chunks, and store their embeddings.

    Returns a summary of the ingestion operation.
    """
    root = Path(knowledge_root).expanduser().resolve()

    chunks = prepare_knowledge_chunks(
        knowledge_root=root,
        chunk_size=chunk_size,
        overlap=overlap,
    )

    indexed_count = upsert_chunks(chunks)

    return {
        "knowledge_directory": str(root),
        "chunks_processed": len(chunks),
        "chunks_indexed": indexed_count,
        "total_chunks_in_database": get_collection_count(),
        "status": "success",
    }
