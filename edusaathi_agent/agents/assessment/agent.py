"""
EDUSAATHI ASSESSMENT AGENT
--------------------------

PURPOSE
This file configures EduSaathi's Assessment Agent.

The Assessment Agent is responsible for conducting structured
student activities and evaluating responses carefully.

RESPONSIBILITIES
1. Understand the purpose of an assessment activity.
2. Explain activity instructions to students.
3. Present questions and challenges.
4. Collect student responses.
5. Evaluate responses against available criteria.
6. Distinguish objective results from AI interpretations.
7. Identify when additional evidence is required.

DEPENDENCIES
- Google ADK
- LiteLLM
- LM Studio
- EduSaathi configuration
- EduSaathi memory retrieval tools

IMPORTANT
The agent must not invent scoring rubrics or assessment results.
It must not claim that an activity scientifically measures a
student's stable cognitive or psychological characteristics.

The current memory tools are read-only.
"""

from pathlib import Path

from google.adk.agents.llm_agent import Agent
from google.adk.models.lite_llm import LiteLlm

from ...config.settings import MODEL_NAME, MODEL_API_BASE

from ...tools.memory_tools import (
    get_student_profile,
    get_student_evidence_tool,
    get_student_evidence_summary,
)


# ---------------------------------------------------------
# LOAD AGENT INSTRUCTIONS
# ---------------------------------------------------------

PROMPT_PATH = Path(__file__).with_name("prompt.md")

ASSESSMENT_INSTRUCTION = PROMPT_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------
# INITIALISE LANGUAGE MODEL
# ---------------------------------------------------------

assessment_model = LiteLlm(
    model=MODEL_NAME,
    api_base=MODEL_API_BASE,
)


# ---------------------------------------------------------
# CREATE ASSESSMENT AGENT
# ---------------------------------------------------------

assessment_agent = Agent(
    name="assessment_agent",
    model=assessment_model,
    description=(
        "Conducts structured student activities, evaluates responses "
        "against available criteria and identifies areas requiring "
        "further evidence."
    ),
    instruction=ASSESSMENT_INSTRUCTION,
    tools=[
        get_student_profile,
        get_student_evidence_tool,
        get_student_evidence_summary,
    ],
)