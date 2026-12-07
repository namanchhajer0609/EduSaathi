
"""EduSaathi Research Agent package."""

from .agent import research_agent

# ADK expects this name when launching an agent directory directly.
root_agent = research_agent

__all__ = ["research_agent", "root_agent"]
