
"""
EduSaathi assessment activity engine.

Defines available activities and provides functions to retrieve them.
Activities generate opportunities to collect evidence; they do not
automatically diagnose or measure permanent student characteristics.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

from .rubrics import get_rubric


@dataclass(frozen=True)
class ActivityDefinition:
    """Describes an assessment activity."""

    activity_id: str
    title: str
    description: str
    instructions: str
    rubric_id: str
    exploratory_parameter_ids: Tuple[str, ...]
    difficulty: str


# Initial activity catalogue.
# Parameter IDs indicate areas an activity may help explore.
# They do not imply that the activity is a validated measure.
ACTIVITIES: Dict[str, ActivityDefinition] = {
    "problem_solving_intro": ActivityDefinition(
        activity_id="problem_solving_intro",
        title="The Problem Solver",
        description=(
            "A short activity where a student works through a problem "
            "and explains their approach."
        ),
        instructions=(
            "Read the problem carefully. Explain how you would approach "
            "it, what steps you would take, and how you would check "
            "whether your solution works."
        ),
        rubric_id="problem_solving_v1",
        exploratory_parameter_ids=("P07",),
        difficulty="beginner",
    ),
}


def get_activity(activity_id: str) -> ActivityDefinition:
    """Retrieve an activity by its unique ID."""

    activity = ACTIVITIES.get(activity_id)

    if activity is None:
        raise ValueError(f"Unknown activity: {activity_id}")

    # Confirm that the activity's rubric exists.
    get_rubric(activity.rubric_id)

    return activity


def list_activities() -> list[ActivityDefinition]:
    """Return all registered assessment activities."""

    return list(ACTIVITIES.values())


def create_activity(activity_id: str) -> dict:
    """
    Return an activity in a format that can be sent to the student app.

    This function prepares activity content. It does not evaluate
    the student's response or assign a score.
    """

    activity = get_activity(activity_id)

    return {
        "activity_id": activity.activity_id,
        "title": activity.title,
        "description": activity.description,
        "instructions": activity.instructions,
        "rubric_id": activity.rubric_id,
        "exploratory_parameter_ids": list(
            activity.exploratory_parameter_ids
        ),
        "difficulty": activity.difficulty,
    }
