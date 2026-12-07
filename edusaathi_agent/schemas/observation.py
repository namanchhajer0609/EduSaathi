
from datetime import datetime, timezone
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, ConfigDict, field_validator


EvidenceType = Literal[
    "self_report",
    "observed_performance",
    "reflection",
    "third_party_report",
    "ai_interpretation",
]


class Observation(BaseModel):
    """
    A historical record of evidence related to a student parameter.
    """

    model_config = ConfigDict(extra="forbid")

    observation_id: Optional[str] = None

    student_id: str = Field(min_length=1)

    parameter_id: str

    activity_name: str = Field(min_length=1)

    activity_version: Optional[str] = None

    rubric_version: Optional[str] = None

    framework_id: str = "EDUS-PF"

    framework_version: str = "1.0.0"

    evidence_type: EvidenceType

    response_data: Optional[dict[str, Any]] = None

    outcome_data: Optional[dict[str, Any]] = None

    difficulty_level: Optional[str] = None

    source_description: Optional[str] = None

    observed_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    @field_validator("parameter_id")
    @classmethod
    def validate_parameter_id(cls, value):
        if value not in {
            f"P{i:02d}" for i in range(1, 46)
        }:
            raise ValueError(
                "parameter_id must be between P01 and P45."
            )
        return value

    @field_validator("framework_id")
    @classmethod
    def validate_framework_id(cls, value):
        if value != "EDUS-PF":
            raise ValueError("Unknown framework ID.")
        return value
