
"""EduSaathi Retrieval-Augmented Generation (RAG) package."""

from edusaathi_agent.rag.chunking import chunk_document
from edusaathi_agent.rag.ingestion import (
    load_knowledge_documents,
    prepare_knowledge_chunks,
)
from edusaathi_agent.rag.pipeline import ingest_knowledge_base
from edusaathi_agent.rag.retriever import (
    retrieve_knowledge,
    retrieve_careers,
    retrieve_courses,
    retrieve_skills,
    retrieve_education,
)
from edusaathi_agent.rag.vector_store import (
    get_chroma_client,
    get_knowledge_collection,
    get_collection_count,
    upsert_chunks,
    delete_knowledge_collection,
)

__all__ = [
    "chunk_document",
    "load_knowledge_documents",
    "prepare_knowledge_chunks",
    "ingest_knowledge_base",
    "retrieve_knowledge",
    "retrieve_careers",
    "retrieve_courses",
    "retrieve_skills",
    "retrieve_education",
    "get_chroma_client",
    "get_knowledge_collection",
    "get_collection_count",
    "upsert_chunks",
    "delete_knowledge_collection",
]
