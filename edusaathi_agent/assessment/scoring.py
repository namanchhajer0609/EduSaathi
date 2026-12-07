
"""
EduSaathi deterministic assessment scoring.

This module calculates activity-level scores from explicit rubric ratings.

The scoring calculation is performed using Python rather than asking
an LLM to invent or estimate numerical scores.

A result represents performance on one particular activity only.
It must not be treated as a permanent student trait or ability score.
"""

from typing import Dict, Any

from .rubrics import AssessmentRubric, get_rubric, validate_rubric


def calculate_score(
    rubric_id: str,
    ratings: Dict[str, int],
) -> Dict[str, Any]:
    """
    Calculate a weighted score from explicit rubric ratings.

    Args:
        rubric_id: ID of the rubric being used.
        ratings: Dictionary mapping criterion IDs to selected levels.

    Returns:
        A structured dictionary containing the score and rating details.

    Every criterion must have an explicit rating. Missing ratings
    are rejected rather than silently treated as zero.
    """

    rubric: AssessmentRubric = get_rubric(rubric_id)

    validate_rubric(rubric)

    expected_criteria = {
        criterion.criterion_id: criterion
        for criterion in rubric.criteria
    }

    supplied_criteria = set(ratings.keys())
    required_criteria = set(expected_criteria.keys())

    # Reject missing criteria.
    missing = required_criteria - supplied_criteria

    if missing:
        raise ValueError(
            f"Missing ratings for criteria: {sorted(missing)}"
        )

    # Reject ratings for criteria that do not belong to this rubric.
    unexpected = supplied_criteria - required_criteria

    if unexpected:
        raise ValueError(
            f"Unexpected criteria: {sorted(unexpected)}"
        )

    weighted_score = 0.0
    total_weight = 0.0
    rating_details = {}

    for criterion_id, criterion in expected_criteria.items():

        selected_level = ratings[criterion_id]

        # Find the selected level in the rubric.
        available_levels = {
            level.level: level
            for level in criterion.levels
        }

        if selected_level not in available_levels:
            raise ValueError(
                f"Invalid level {selected_level} "
                f"for criterion {criterion_id}."
            )

        maximum_level = max(available_levels.keys())

        if maximum_level <= 0:
            raise ValueError(
                f"Invalid maximum level for {criterion_id}."
            )

        # Convert the selected level to a percentage.
        criterion_score = (
            selected_level / maximum_level
        ) * 100

        weighted_score += criterion_score * criterion.weight
        total_weight += criterion.weight

        rating_details[criterion_id] = {
            "criterion_name": criterion.name,
            "selected_level": selected_level,
            "level_description": (
                available_levels[selected_level].description
            ),
            "criterion_score": round(criterion_score, 2),
            "weight": criterion.weight,
        }

    if total_weight <= 0:
        raise ValueError("Total rubric weight must be positive.")

    final_score = weighted_score / total_weight

    return {
        "rubric_id": rubric.rubric_id,
        "rubric_version": rubric.version,
        "rubric_name": rubric.name,
        "score": round(final_score, 2),
        "maximum_score": 100,
        "criteria_rated": len(rating_details),
        "total_criteria": len(expected_criteria),
        "ratings": rating_details,
        "interpretation": (
            "This score describes performance on this activity only. "
            "It is not a diagnosis or a permanent measure of ability."
        ),
    }
