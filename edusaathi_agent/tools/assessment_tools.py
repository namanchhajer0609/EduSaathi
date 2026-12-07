
"""
EduSaathi assessment tools.

Provides activity creation and deterministic rubric scoring.

The scoring tool calculates only from explicit ratings. It does not
allow the LLM to invent a student's assessment scores.
"""

from edusaathi_agent.assessment.activity_engine import (
    create_activity as _create_activity,
    list_activities as _list_activities,
)

from edusaathi_agent.assessment.scoring import calculate_score as _calculate_score


def get_assessment_activity(activity_id: str) -> dict:
    """Get the instructions and details for an assessment activity."""

    try:
        return _create_activity(activity_id)
    except ValueError as exc:
        return {"success": False, "error": str(exc)}
    except Exception as exc:
        return {
            "success": False,
            "error": f"Could not load activity: {str(exc)}",
        }


def list_assessment_activities() -> dict:
    """List the assessment activities currently available."""

    try:
        activities = _list_activities()

        return {
            "success": True,
            "activities": [
                {
                    "activity_id": activity.activity_id,
                    "title": activity.title,
                    "description": activity.description,
                    "difficulty": activity.difficulty,
                    "rubric_id": activity.rubric_id,
                }
                for activity in activities
            ],
            "count": len(activities),
        }
    except Exception as exc:
        return {
            "success": False,
            "error": f"Could not list activities: {str(exc)}",
        }


def score_assessment(
    rubric_id: str,
    ratings: dict[str, int],
) -> dict:
    """
    Calculate a score using explicit rubric ratings.

    Ratings must come from an actual evaluation process. This function
    does not decide what ratings a student deserves.
    """

    try:
        result = _calculate_score(
            rubric_id=rubric_id,
            ratings=ratings,
        )

        return {
            "success": True,
            "result": result,
        }
    except ValueError as exc:
        return {
            "success": False,
            "error": str(exc),
        }
    except Exception as exc:
        return {
            "success": False,
            "error": f"Scoring failed: {str(exc)}",
        }
