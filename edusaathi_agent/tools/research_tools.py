
"""
EduSaathi research tools.

Searches locally stored career, course, skill and education documents.

This is a basic keyword-based retrieval implementation. It does not
perform live internet research and does not generate unsupported facts.
"""

import re
from pathlib import Path
from typing import Any

from edusaathi_agent.config.settings import KNOWLEDGE_PATH


KNOWLEDGE_CATEGORIES = {
    "careers",
    "courses",
    "skills",
    "education",
}


def _normalise(text: str) -> list[str]:
    """Convert text into searchable lowercase keywords."""

    return re.findall(r"[a-zA-Z0-9+#.]+", text.lower())


def search_knowledge_base(
    query: str,
    category: str = "",
    limit: int = 5,
) -> dict[str, Any]:
    """
    Search local EduSaathi knowledge documents using keyword matching.

    Args:
        query: The topic or question to search for.
        category: Optional category: careers, courses, skills or education.
        limit: Maximum number of matching documents to return.
    """

    if not query or not query.strip():
        return {"success": False, "error": "Search query cannot be empty."}

    if limit < 1 or limit > 10:
        return {"success": False, "error": "Limit must be between 1 and 10."}

    if category and category not in KNOWLEDGE_CATEGORIES:
        return {
            "success": False,
            "error": (
                "Invalid category. Choose careers, courses, "
                "skills or education."
            ),
        }

    search_terms = set(_normalise(query))

    if not search_terms:
        return {"success": False, "error": "No searchable keywords found."}

    root = Path(KNOWLEDGE_PATH)
    categories = [category] if category else sorted(KNOWLEDGE_CATEGORIES)

    matches = []

    for selected_category in categories:
        folder = root / selected_category

        if not folder.exists():
            continue

        for file_path in folder.rglob("*"):
            if not file_path.is_file():
                continue

            if file_path.suffix.lower() not in {".md", ".txt"}:
                continue

            try:
                content = file_path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue

            content_terms = set(_normalise(content))
            matched_terms = search_terms.intersection(content_terms)

            if not matched_terms:
                continue

            score = len(matched_terms) / len(search_terms)

            matches.append({
                "title": file_path.stem.replace("_", " ").title(),
                "category": selected_category,
                "source": str(file_path.relative_to(root)),
                "relevance": round(score, 3),
                "matched_terms": sorted(matched_terms),
                "content": content[:2500],
            })

    matches.sort(
        key=lambda item: item["relevance"],
        reverse=True,
    )

    return {
        "success": True,
        "query": query,
        "results": matches[:limit],
        "result_count": min(len(matches), limit),
        "total_matches": len(matches),
        "source_type": "local_knowledge_files",
        "notice": (
            "Results come only from locally stored documents. "
            "No live web research was performed."
        ),
    }


def search_careers(query: str, limit: int = 5) -> dict:
    """Search locally stored career information."""

    return search_knowledge_base(
        query=query,
        category="careers",
        limit=limit,
    )


def search_courses(query: str, limit: int = 5) -> dict:
    """Search locally stored course information."""

    return search_knowledge_base(
        query=query,
        category="courses",
        limit=limit,
    )


def search_skills(query: str, limit: int = 5) -> dict:
    """Search locally stored skill information."""

    return search_knowledge_base(
        query=query,
        category="skills",
        limit=limit,
    )


def search_education(query: str, limit: int = 5) -> dict:
    """Search locally stored education information."""

    return search_knowledge_base(
        query=query,
        category="education",
        limit=limit,
    )
