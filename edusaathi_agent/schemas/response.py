
from datetime import datetime, timezone
from typing import Any, Literal, Optional

from pydantic import BaseModel, Field, ConfigDict


ResponseType = Literal[
    "message",
    "question",
    "assessment",
    "career_guidance",
    "information",
    "error",
]


class AgentResponse(BaseModel):
    """
    Standard response format used across EduSaathi agents.
    """

    model_config = ConfigDict(extra="forbid")

    response_id: Optional[str] = None

    student_id: Optional[str] = None

    agent_name: str

    response_type: ResponseType

    message: str

    data: dict[str, Any] = Field(
        default_factory=dict
    )

    observations_created: list[str] = Field(
        default_factory=list
    )

    requires_student_action: bool = False

    suggested_action: Optional[str] = None

    sources: list[str] = Field(
        default_factory=list
    )

    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
