"""
EDUSAATHI MEMORY TOOLS
----------------------

PURPOSE
This file exposes selected memory operations as tools for
EduSaathi's Google ADK agents.

WHAT IS AN ADK TOOL?
An ADK tool is a normal Python function that an AI agent can call
when it needs information or needs to perform an allowed action.

TOOLS PROVIDED
1. get_student_profile:
   Retrieves a student's saved profile.

2. get_student_evidence:
   Retrieves observations, optionally filtered by parameter.

3. get_student_evidence_summary:
   Retrieves factual counts of recorded evidence.

4. get_student_conversation_memory:
   Retrieves previously saved conversation summaries.

SAFETY DESIGN
These tools are read-only.

They do not let the language model:
- Create or modify student profiles.
- Invent or insert assessment evidence.
- Save conversation summaries without explicit consent.
- Delete student records.

IMPORTANT
In the eventual API, student_id must be checked against the
authenticated student's identity. Never rely on an ID supplied
only by the language model as an authorization check.
"""

from ..memory.profile_service import get_student
from ..memory.evidence_service import (
    get_student_evidence,
    get_evidence_summary,
)
from ..memory.conversation_service import (
    get_conversation_summaries,
)


# ---------------------------------------------------------
# TOOL 1: RETRIEVE STUDENT PROFILE
# ---------------------------------------------------------

def get_student_profile(student_id: str) -> dict:
    """
    Retrieve a student's saved profile.

    Use this tool when you need the student's registered
    educational context, subjects or self-reported preferences.

    Self-reported preferences are not demonstrated abilities.
    Do not treat them as assessment results.
    """

    try:
        profile = get_student(student_id)

        if profile is None:
            return {
                "found": False,
                "message": "No student profile was found.",
            }

        return {
            "found": True,
            "profile": profile,
        }

    except Exception:
        return {
            "error": "Unable to retrieve the student profile.",
        }


# ---------------------------------------------------------
# TOOL 2: RETRIEVE STUDENT EVIDENCE
# ---------------------------------------------------------

def get_student_evidence_tool(
    student_id: str,
    parameter_id: str = "",
) -> dict:
    """
    Retrieve recorded observations for a student.

    Optionally provide a parameter ID such as P07 or P20
    to retrieve evidence for only that parameter.

    Use this tool before discussing what evidence exists.
    Never invent missing observations or scores.
    """

    try:
        observations = get_student_evidence(
            student_id=student_id,
            parameter_id=parameter_id if parameter_id else None,
        )

        return {
            "student_id": student_id,
            "total_observations": len(observations),
            "observations": observations,
        }

    except ValueError as error:
        return {
            "error": str(error),
        }

    except Exception:
        return {
            "error": "Unable to retrieve student evidence.",
        }


# ---------------------------------------------------------
# TOOL 3: RETRIEVE EVIDENCE SUMMARY
# ---------------------------------------------------------

def get_student_evidence_summary(student_id: str) -> dict:
    """
    Retrieve a factual overview of a student's recorded evidence.

    Use this when you need to know how much evidence exists
    before making a statement about the student's progress.

    The summary contains counts, not psychological conclusions.
    """

    try:
        return get_evidence_summary(student_id)

    except Exception:
        return {
            "error": "Unable to generate the evidence summary.",
        }


# ---------------------------------------------------------
# TOOL 4: RETRIEVE CONVERSATION MEMORY
# ---------------------------------------------------------

def get_student_conversation_memory(
    student_id: str,
    limit: int = 10,
) -> dict:
    """
    Retrieve previously saved conversation summaries.

    Use this when continuing a conversation and when relevant
    student-approved context from earlier sessions may help.

    These summaries are not assessment evidence unless a
    separate, validated observation has been recorded.
    """

    try:
        summaries = get_conversation_summaries(
            student_id=student_id,
            limit=limit,
        )

        return {
            "student_id": student_id,
            "total_summaries": len(summaries),
            "summaries": summaries,
        }

    except Exception:
        return {
            "error": "Unable to retrieve conversation memory.",
        }