"""
EDUSAATHI DISCOVERY AGENT
-------------------------

PURPOSE
This file configures the Discovery Agent.

The Discovery Agent is responsible for understanding a student
through natural conversations and retrieving relevant existing
student information when available.

RESPONSIBILITIES
1. Explore the student's background.
2. Understand interests and curiosities.
3. Explore previous experiences and activities.
4. Understand learning and work preferences.
5. Identify topics that need further exploration.
6. Use existing student memory when relevant.

DEPENDENCIES
- Google ADK
- LiteLLM
- LM Studio
- EduSaathi configuration
- EduSaathi memory retrieval tools

IMPORTANT
This agent does not independently diagnose, score or label students.
It cannot save new memories using its current read-only tools.
"""

from pathlib import Path

from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm

from ...config.settings import MODEL_NAME, MODEL_API_BASE

from ...tools.memory_tools import (
    get_student_profile,
    get_student_evidence_tool,
    get_student_evidence_summary,
    get_student_conversation_memory,
)


# ---------------------------------------------------------
# LOAD AGENT INSTRUCTIONS
# ---------------------------------------------------------

PROMPT_PATH = Path(__file__).with_name("prompt.md")

DISCOVERY_INSTRUCTION = PROMPT_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------
# INITIALISE LANGUAGE MODEL
# ---------------------------------------------------------

discovery_model = LiteLlm(
    model=MODEL_NAME,
    api_base=MODEL_API_BASE,
)


# ---------------------------------------------------------
# CREATE DISCOVERY AGENT
# ---------------------------------------------------------

discovery_agent = Agent(
    name="discovery_agent",
    model=discovery_model,
    description=(
        "Explores a student's interests, experiences, preferences, "
        "educational context and personal goals through conversation."
    ),
    instruction=DISCOVERY_INSTRUCTION,
    tools=[
        get_student_profile,
        get_student_evidence_tool,
        get_student_evidence_summary,
        get_student_conversation_memory,
    ],
)