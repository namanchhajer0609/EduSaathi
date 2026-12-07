"""
EDUSAATHI DECISION AGENT
------------------------

PURPOSE
Configures EduSaathi's Decision Agent.

The Decision Agent helps students evaluate choices and understand
the implications of different educational and career pathways.

RESPONSIBILITIES
1. Understand the decision a student is facing.
2. Retrieve relevant student context when available.
3. Compare possible options.
4. Identify benefits, limitations and trade-offs.
5. Consider practical constraints.
6. Identify missing information.
7. Help students reach their own informed decisions.

DEPENDENCIES
- Google ADK
- LiteLLM
- LM Studio
- EduSaathi configuration
- EduSaathi memory retrieval tools

IMPORTANT
The agent supports student decisions.
It does not decide a student's future on their behalf.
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
# LOAD DECISION INSTRUCTIONS
# ---------------------------------------------------------

PROMPT_PATH = Path(__file__).with_name("prompt.md")

DECISION_INSTRUCTION = PROMPT_PATH.read_text(encoding="utf-8")


# ---------------------------------------------------------
# INITIALISE LANGUAGE MODEL
# ---------------------------------------------------------

decision_model = LiteLlm(
    model=MODEL_NAME,
    api_base=MODEL_API_BASE,
)


# ---------------------------------------------------------
# CREATE DECISION AGENT
# ---------------------------------------------------------

decision_agent = Agent(
    name="decision_agent",
    model=decision_model,
    description=(
        "Helps students compare educational and career options, "
        "evaluate trade-offs and make informed decisions."
    ),
    instruction=DECISION_INSTRUCTION,
    tools=[
        get_student_profile,
        get_student_evidence_tool,
        get_student_evidence_summary,
        get_student_conversation_memory,
    ],
)