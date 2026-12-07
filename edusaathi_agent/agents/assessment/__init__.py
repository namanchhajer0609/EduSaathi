"""
ASSESSMENT AGENT PACKAGE

This package contains EduSaathi's Assessment Agent.

The agent conducts structured assessment activities and helps
interpret the responses produced by those activities.

It follows predefined activity instructions and scoring rules.

The exported `assessment_agent` can later be registered as a
specialised sub-agent of the EduSaathi root orchestrator.
"""

from .agent import assessment_agent

__all__ = ["assessment_agent"]