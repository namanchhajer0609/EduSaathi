"""
EDUSAATHI DECISION AGENT PACKAGE

This package contains the Decision Agent.

The agent helps students evaluate educational and career options
using available student information, evidence and research.

The exported decision_agent can be registered with the
EduSaathi root orchestrator.
"""

from .agent import decision_agent

__all__ = ["decision_agent"]