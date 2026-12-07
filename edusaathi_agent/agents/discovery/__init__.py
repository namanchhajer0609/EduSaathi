"""
DISCOVERY AGENT PACKAGE

This package contains EduSaathi's Discovery Agent.

The agent explores a student's:
- Background and educational context.
- Interests and curiosities.
- Experiences and activities.
- Preferences and motivations.
- Reflections and goals.

The agent gathers information through conversation.
It does not independently assign psychological or ability scores.

The exported `discovery_agent` can later be registered as a
specialised sub-agent of the EduSaathi root orchestrator.
"""

from .agent import discovery_agent

__all__ = ["discovery_agent"]