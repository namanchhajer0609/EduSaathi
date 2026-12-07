
"""
EduSaathi assessment package.

Exports the main activity, rubric, scoring and evidence functions.
"""

from .activity_engine import (
    ActivityDefinition,
    create_activity,
    get_activity,
    list_activities,
)

from .rubrics import (
    AssessmentRubric,
    RubricCriterion,
    RubricLevel,
    get_rubric,
    validate_rubric,
)

from .scoring import calculate_score

from .evidence import (
    build_assessment_evidence,
    save_assessment_evidence,
)

__all__ = [
    "ActivityDefinition",
    "AssessmentRubric",
    "RubricCriterion",
    "RubricLevel",
    "create_activity",
    "get_activity",
    "list_activities",
    "get_rubric",
    "validate_rubric",
    "calculate_score",
    "build_assessment_evidence",
    "save_assessment_evidence",
]
