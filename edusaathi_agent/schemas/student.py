
from datetime import date, datetime, timezone
from typing import Optional

from pydantic import BaseModel, Field, ConfigDict


class StudentProfile(BaseModel):
    """
    Represents the basic profile of an EduSaathi student.
    """

    model_config = ConfigDict(extra="forbid")

    student_id: str = Field(
        min_length=1,
        description="Unique identifier assigned to the student."
    )

    name: str = Field(
        min_length=1,
        max_length=100
    )

    date_of_birth: Optional[date] = None

    current_class: Optional[str] = None

    academic_board: Optional[str] = None

    school_name: Optional[str] = None

    subjects: list[str] = Field(default_factory=list)

    self_reported_interests: list[str] = Field(
        default_factory=list
    )

    self_reported_preferences: dict[str, str] = Field(
        default_factory=dict
    )

    preferred_language: Optional[str] = None

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )

    updated_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )


class StudentProfileUpdate(BaseModel):
    """
    Contains only fields that can be updated.
    """

    model_config = ConfigDict(extra="forbid")

    name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    date_of_birth: Optional[date] = None
    current_class: Optional[str] = None
    academic_board: Optional[str] = None
    school_name: Optional[str] = None
    subjects: Optional[list[str]] = None
    self_reported_interests: Optional[list[str]] = None
    self_reported_preferences: Optional[dict[str, str]] = None
    preferred_language: Optional[str] = None
