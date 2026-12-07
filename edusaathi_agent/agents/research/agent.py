
"""EduSaathi Research Agent."""

from pathlib import Path

from google.adk.agents import Agent
from google.adk.models.lite_llm import LiteLlm

from edusaathi_agent.config.settings import MODEL_NAME, MODEL_API_BASE
from edusaathi_agent.rag.retriever import retrieve_knowledge


def search_research_knowledge(query: str) -> str:
    """
    Search EduSaathi's local knowledge base once
    and return relevant information with its sources.
    """

    if not query or not query.strip():
        return "No search query was provided."

    try:
        results = retrieve_knowledge(
            query=query.strip(),
            top_k=5
        )

        if not results:
            return (
                "No relevant information was found in the "
                "EduSaathi knowledge base. Do not invent facts."
            )

        formatted_results = []
        seen_content = set()

        for result in results:
            content = result.get("content", "").strip()

            if not content or content in seen_content:
                continue

            seen_content.add(content)

            formatted_results.append(
                f"Source: {result.get('title', 'Unknown')}\n"
                f"Section: {result.get('section', 'Unknown')}\n"
                f"Content: {content}"
            )

        if not formatted_results:
            return "No usable information was retrieved."

        return "\n\n---\n\n".join(formatted_results)

    except Exception as error:
        return f"Knowledge retrieval failed: {str(error)}"


PROMPT_PATH = Path(__file__).parent / "prompt.md"
RESEARCH_INSTRUCTIONS = PROMPT_PATH.read_text(encoding="utf-8")


research_agent = Agent(
    name="research_agent",
    model=LiteLlm(
        model=MODEL_NAME,
        api_base=MODEL_API_BASE,
    ),
    description=(
        "Researches careers, courses, skills, and education "
        "pathways using EduSaathi's local knowledge base."
    ),
    instruction=RESEARCH_INSTRUCTIONS,
    tools=[search_research_knowledge],
)

# Allows ADK to launch this agent independently.
root_agent = research_agent
