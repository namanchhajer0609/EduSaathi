
"""
EduSaathi evidence tools.

Allows agents to retrieve recorded student observations and summaries.
These tools are read-only. They do not create or modify evidence.
"""

from .memory_tools import (
    get_student_evidence_tool as _get_student_evidence,
    get_student_evidence_summary as _get_student_evidence_summary,
)


def get_student_evidence(
    student_id: str,
    parameter_id: str = "",
) -> dict:
    """Retrieve a student's recorded evidence, optionally by parameter."""

    if not student_id or not student_id.strip():
        return {"success": False, "error": "A student ID is required."}

    if parameter_id and parameter_id not in {
        f"P{i:02d}" for i in range(1, 46)
    }:
        return {
            "success": False,
            "error": "Invalid parameter ID. Expected P01 to P45.",
        }

    try:
        return _get_student_evidence(
            student_id=student_id,
            parameter_id=parameter_id,
        )
    except Exception as exc:
        return {
            "success": False,
            "error": f"Could not retrieve student evidence: {str(exc)}",
        }


def get_student_evidence_summary(student_id: str) -> dict:
    """Retrieve an overview of a student's recorded evidence."""

    if not student_id or not student_id.strip():
        return {"success": False, "error": "A student ID is required."}

    try:
        return _get_student_evidence_summary(student_id=student_id)
    except Exception as exc:
        return {
            "success": False,
            "error": f"Could not retrieve evidence summary: {str(exc)}",
        }
