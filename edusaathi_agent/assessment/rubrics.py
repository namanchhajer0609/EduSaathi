
"""
EduSaathi assessment rubrics.

A rubric defines the criteria and observable performance descriptions
used to evaluate a particular activity.

These rubrics are activity-specific. They are not validated psychological
or psychometric tests, and their scores must not be treated as fixed
measures of a student's abilities.
"""

from dataclasses import dataclass
from typing import Dict, Tuple


@dataclass(frozen=True)
class RubricLevel:
    """Describes one observable performance level."""

    level: int
    description: str


@dataclass(frozen=True)
class RubricCriterion:
    """Defines one criterion used to evaluate an activity."""

    criterion_id: str
    name: str
    description: str
    weight: float
    levels: Tuple[RubricLevel, ...]


@dataclass(frozen=True)
class AssessmentRubric:
    """Complete rubric for one assessment activity."""

    rubric_id: str
    name: str
    version: str
    description: str
    criteria: Tuple[RubricCriterion, ...]


# Standard performance levels for the example rubric.
# These are descriptive activity ratings, not psychological scores.
STANDARD_LEVELS = (
    RubricLevel(0, "No assessable evidence was provided."),
    RubricLevel(1, "The student needs substantial support."),
    RubricLevel(2, "The student demonstrates partial understanding."),
    RubricLevel(3, "The student demonstrates the expected approach."),
    RubricLevel(4, "The student demonstrates a strong and well-supported approach."),
)


# Example rubric for a problem-solving activity.
# This is an initial working rubric, not a scientifically validated instrument.
PROBLEM_SOLVING_RUBRIC = AssessmentRubric(
    rubric_id="problem_solving_v1",
    name="Problem Solving Activity Rubric",
    version="1.0.0",
    description=(
        "Evaluates observable performance in a specific problem-solving "
        "activity through three defined criteria."
    ),
    criteria=(
        RubricCriterion(
            criterion_id="problem_understanding",
            name="Problem Understanding",
            description=(
                "How clearly the student identifies the problem, "
                "requirements and relevant information."
            ),
            weight=1.0,
            levels=STANDARD_LEVELS,
        ),
        RubricCriterion(
            criterion_id="strategy",
            name="Strategy Selection",
            description=(
                "How appropriately the student selects and explains "
                "an approach to solving the given problem."
            ),
            weight=1.0,
            levels=STANDARD_LEVELS,
        ),
        RubricCriterion(
            criterion_id="testing_reflection",
            name="Testing and Reflection",
            description=(
                "How the student checks the result, identifies errors "
                "and reflects on possible improvements."
            ),
            weight=1.0,
            levels=STANDARD_LEVELS,
        ),
    ),
)


# Registry of available assessment rubrics.
RUBRICS: Dict[str, AssessmentRubric] = {
    PROBLEM_SOLVING_RUBRIC.rubric_id: PROBLEM_SOLVING_RUBRIC,
}


def get_rubric(rubric_id: str) -> AssessmentRubric:
    """Retrieve a rubric using its unique ID."""

    rubric = RUBRICS.get(rubric_id)

    if rubric is None:
        raise ValueError(f"Unknown rubric: {rubric_id}")

    return rubric


def validate_rubric(rubric: AssessmentRubric) -> bool:
    """Check that a rubric has valid criteria, weights and levels."""

    if not rubric.rubric_id.strip():
        raise ValueError("Rubric ID cannot be empty.")

    if not rubric.criteria:
        raise ValueError("A rubric must contain at least one criterion.")

    criterion_ids = set()

    for criterion in rubric.criteria:
        if criterion.criterion_id in criterion_ids:
            raise ValueError(
                f"Duplicate criterion ID: {criterion.criterion_id}"
            )

        criterion_ids.add(criterion.criterion_id)

        if criterion.weight <= 0:
            raise ValueError(
                f"Weight must be positive: {criterion.criterion_id}"
            )

        if not criterion.levels:
            raise ValueError(
                f"Criterion has no levels: {criterion.criterion_id}"
            )

        level_numbers = [level.level for level in criterion.levels]

        if len(level_numbers) != len(set(level_numbers)):
            raise ValueError(
                f"Duplicate levels in criterion: {criterion.criterion_id}"
            )

    return True
