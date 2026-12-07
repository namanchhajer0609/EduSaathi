
"""Semantic retrieval from EduSaathi's local knowledge base."""

from __future__ import annotations

from edusaathi_agent.rag.vector_store import (
    generate_embeddings,
    get_knowledge_collection,
)


def retrieve_knowledge(
    query: str,
    top_k: int = 5,
    category: str | None = None,
) -> list[dict]:
    """Find relevant knowledge chunks using vector similarity."""

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k < 1:
        raise ValueError("top_k must be at least 1.")

    collection = get_knowledge_collection()
    total_chunks = collection.count()

    if total_chunks == 0:
        return []

    query_embedding = generate_embeddings([query.strip()])[0]

    query_options = {
        "query_embeddings": [query_embedding],
        "n_results": min(top_k, total_chunks),
        "include": ["documents", "metadatas", "distances"],
    }

    if category:
        query_options["where"] = {"category": category.lower()}

    results = collection.query(**query_options)

    retrieved_chunks = []

    result_ids = results.get("ids", [[]])[0]
    result_documents = results.get("documents", [[]])[0]
    result_metadatas = results.get("metadatas", [[]])[0]
    result_distances = results.get("distances", [[]])[0]

    for chunk_id, content, metadata, distance in zip(
        result_ids,
        result_documents,
        result_metadatas,
        result_distances,
    ):
        metadata = metadata or {}

        retrieved_chunks.append(
            {
                "chunk_id": chunk_id,
                "content": content,
                "title": metadata.get("title", "Untitled"),
                "category": metadata.get("category", "general"),
                "section": metadata.get("section", "Unknown"),
                "source_path": metadata.get("source_path", "Unknown"),
                "distance": distance,
            }
        )

    return retrieved_chunks


def retrieve_careers(query: str, top_k: int = 5) -> list[dict]:
    return retrieve_knowledge(query, top_k, category="careers")


def retrieve_courses(query: str, top_k: int = 5) -> list[dict]:
    return retrieve_knowledge(query, top_k, category="courses")


def retrieve_skills(query: str, top_k: int = 5) -> list[dict]:
    return retrieve_knowledge(query, top_k, category="skills")


def retrieve_education(query: str, top_k: int = 5) -> list[dict]:
    return retrieve_knowledge(query, top_k, category="education")
