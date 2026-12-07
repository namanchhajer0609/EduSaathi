
"""
EduSaathi student tools.

Provides student-profile and conversation-memory access to ADK agents.
These tools reuse the existing memory layer instead of accessing SQLite
directly.
"""

from .memory_tools import (
    get_student_profile as _get_student_profile,
    get_student_conversation_memory as _get_student_conversation_memory,
)


def get_student_profile(student_id: str) -> dict:
    """Retrieve the stored profile for a student."""

    if not student_id or not student_id.strip():
        return {"success": False, "error": "A student ID is required."}

    try:
        return _get_student_profile(student_id)
    except Exception as exc:
        return {
            "success": False,
            "error": f"Could not retrieve student profile: {str(exc)}",
        }


def get_student_conversation_memory(
    student_id: str,
    limit: int = 10,
) -> dict:
    """Retrieve consent-approved conversation summaries."""

    if not student_id or not student_id.strip():
        return {"success": False, "error": "A student ID is required."}

    if limit < 1 or limit > 50:
        return {"success": False, "error": "Limit must be between 1 and 50."}

    try:
        return _get_student_conversation_memory(
            student_id=student_id,
            limit=limit,
        )
    except Exception as exc:
        return {
            "success": False,
            "error": f"Could not retrieve conversation memory: {str(exc)}",
        }
