
"""
EduSaathi assessment evidence builder.

Converts a completed activity result into a structured observation
with source information and framework version details.

An activity score is evidence about one activity, not a permanent
score for a student's personality, intelligence or ability.
"""

from datetime import datetime, timezone
from typing import Any, Dict, Optional
from uuid import uuid4

from edusaathi_agent.config.settings import (
    FRAMEWORK_ID,
    FRAMEWORK_VERSION,
)

from edusaathi_agent.schemas.observation import Observation
from edusaathi_agent.memory.evidence_service import record_observation

from .activity_engine import get_activity


def build_assessment_evidence(
    student_id: str,
    activity_id: str,
    parameter_id: str,
    response_data: Dict[str, Any],
    outcome_data: Dict[str, Any],
    difficulty: Optional[str] = None,
    source_description: Optional[str] = None,
) -> Observation:
    """
    Build a validated observation from a completed activity.

    The caller must explicitly choose the parameter to associate with
    the observation. The activity's exploratory parameter list is
    not an automatic claim that the parameter has been measured.
    """

    activity = get_activity(activity_id)

    if parameter_id not in activity.exploratory_parameter_ids:
        raise ValueError(
            f"{parameter_id} is not listed as an exploratory parameter "
            f"for activity {activity_id}."
        )

    observation = Observation(
        observation_id=str(uuid4()),
        student_id=student_id,
        parameter_id=parameter_id,
        activity_id=activity.activity_id,
        framework_id=FRAMEWORK_ID,
        framework_version=FRAMEWORK_VERSION,
        evidence_type="observed_performance",
        response_data=response_data,
        outcome_data=outcome_data,
        difficulty=difficulty or activity.difficulty,
        source_description=(
            source_description
            or (
                f"Evidence from activity '{activity.title}'. "
                "This records performance in this activity only."
            )
        ),
        observed_at=datetime.now(timezone.utc),
    )

    return observation


def save_assessment_evidence(
    student_id: str,
    activity_id: str,
    parameter_id: str,
    response_data: Dict[str, Any],
    outcome_data: Dict[str, Any],
    difficulty: Optional[str] = None,
    source_description: Optional[str] = None,
) -> dict:
    """
    Build and save an assessment observation using the evidence service.

    The evidence service validates and stores the observation.
    """

    observation = build_assessment_evidence(
        student_id=student_id,
        activity_id=activity_id,
        parameter_id=parameter_id,
        response_data=response_data,
        outcome_data=outcome_data,
        difficulty=difficulty,
        source_description=source_description,
    )

    saved_observation = record_observation(observation)

    return {
        "success": True,
        "observation_id": observation.observation_id,
        "student_id": observation.student_id,
        "parameter_id": observation.parameter_id,
        "framework_id": observation.framework_id,
        "framework_version": observation.framework_version,
        "saved_observation": saved_observation,
    }
