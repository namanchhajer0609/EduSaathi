"""
EDUSAATHI EVIDENCE SERVICE
-------------------------

PURPOSE
This file validates and manages student evidence before it reaches
the low-level database storage service.

WHY DOES THIS LAYER EXIST?
The memory_service.py file knows how to insert records into SQLite.
It does not know whether an observation is valid for EduSaathi.

This service adds those application-level checks.

RESPONSIBILITIES
1. Validate the parameter ID against the fixed 45-parameter framework.
2. Validate the framework ID and version.
3. Save the observation with its provenance.
4. Retrieve evidence for a student.
5. Generate a factual evidence summary.

IMPORTANT
An evidence summary counts recorded observations.
It does not calculate a student's ability, personality or suitability.
"""

from ..config.settings import FRAMEWORK_ID, FRAMEWORK_VERSION
from ..framework.parameters import get_parameter
from ..framework.versions import get_version
from ..schemas.observation import Observation
from .memory_service import (
    save_observation,
    get_student_observations,
    count_student_observations,
)


# ---------------------------------------------------------
# RECORD AN OBSERVATION
# ---------------------------------------------------------

def record_observation(observation: Observation) -> dict:
    """
    Validates and saves one observation.

    The Observation Pydantic model checks the data structure.
    This function checks whether the referenced framework
    parameter and framework version are registered.

    Returns the saved observation, including its database ID.
    """

    parameter = get_parameter(observation.parameter_id)

    if parameter is None:
        raise ValueError(
            f"Unknown framework parameter: {observation.parameter_id}"
        )

    if observation.framework_id != FRAMEWORK_ID:
        raise ValueError(
            f"Unsupported framework ID: {observation.framework_id}"
        )

    framework_version = get_version(observation.framework_version)

    if framework_version is None:
        raise ValueError(
            f"Unregistered framework version: "
            f"{observation.framework_version}"
        )

    observation_id = save_observation(
        student_id=observation.student_id,
        parameter_id=observation.parameter_id,
        activity_name=observation.activity_name,
        evidence_type=observation.evidence_type,
        response_data=observation.response_data,
        outcome_data=observation.outcome_data,
        activity_version=observation.activity_version,
        rubric_version=observation.rubric_version,
        difficulty_level=observation.difficulty_level,
        framework_id=observation.framework_id,
        framework_version=observation.framework_version,
        source_description=observation.source_description,
        observed_at=observation.observed_at,
    )

    saved_observation = observation.model_dump(mode="json")
    saved_observation["observation_id"] = observation_id

    return saved_observation


# ---------------------------------------------------------
# RETRIEVE STUDENT EVIDENCE
# ---------------------------------------------------------

def get_student_evidence(
    student_id: str,
    parameter_id: str = None,
    limit: int = None,
) -> list:
    """
    Retrieves saved evidence for a student.

    An optional parameter ID filters the evidence.
    An optional limit restricts the number of returned records.
    """

    if parameter_id is not None:
        parameter = get_parameter(parameter_id)

        if parameter is None:
            raise ValueError(
                f"Unknown framework parameter: {parameter_id}"
            )

    return get_student_observations(
        student_id=student_id,
        parameter_id=parameter_id,
        limit=limit,
    )


# ---------------------------------------------------------
# GENERATE AN EVIDENCE SUMMARY
# ---------------------------------------------------------

def get_evidence_summary(student_id: str) -> dict:
    """
    Generates a factual summary of the evidence stored for a student.

    It reports:
    - Total number of observations.
    - Number of distinct parameters with evidence.
    - Which parameters have evidence.
    - Counts by evidence type.

    It does not generate scores or psychological conclusions.
    """

    observations = get_student_observations(student_id)

    parameters_with_evidence = sorted({
        record["parameter_id"]
        for record in observations
    })

    evidence_by_type = {}

    for record in observations:
        evidence_type = record["evidence_type"]

        evidence_by_type[evidence_type] = (
            evidence_by_type.get(evidence_type, 0) + 1
        )

    return {
        "student_id": student_id,
        "total_observations": len(observations),
        "parameters_with_evidence": parameters_with_evidence,
        "distinct_parameters_count": len(parameters_with_evidence),
        "evidence_by_type": evidence_by_type,
        "interpretation": (
            "These counts describe stored evidence only. "
            "They are not ability scores or validated trait measurements."
        ),
    }


# ---------------------------------------------------------
# GET A COMPACT MEMORY OVERVIEW
# ---------------------------------------------------------

def get_memory_overview(student_id: str) -> dict:
    """
    Combines the student's profile-independent memory counts.

    This is useful for an agent that needs to know whether
    any evidence exists before making claims about the student.
    """

    return {
        "student_id": student_id,
        "total_observations": count_student_observations(student_id),
        "evidence_summary": get_evidence_summary(student_id),
    }