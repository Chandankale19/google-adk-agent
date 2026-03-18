"""
researcher.py
====================================================================

Production-grade implementation of the Researcher Agent used in the
multi-agent research and writing system.

This module defines an agent responsible for:

1. Performing web-based research
2. Extracting factual information
3. Structuring findings into JSON
4. Providing verified sources
5. Summarizing collected knowledge

The agent uses the Google ADK Agent abstraction and integrates
external tools such as a web search tool.

Architecture Role
-----------------

User Request
      │
      ▼
Host Agent
      │
      ▼
Manager Agent
      │
      ▼
Researcher Agent  ← (THIS MODULE)
      │
      ▼
Writer Agent

Responsibilities
----------------

• Collect accurate research data
• Ensure information credibility
• Structure research output
• Provide verifiable sources
• Avoid hallucinated information

Framework
---------

Agent framework: Google ADK
Search capability: web_search_tool

Author: Production Multi-Agent System
"""

from __future__ import annotations

import logging
from typing import List

from google.adk.agents import Agent

# Import external research tools
from google_adk_project.shared.config import ModelConfig
from google_adk_project.tools.search_tools import web_search_tool
import os

# =============================================================================
# Logging Configuration
# =============================================================================

logger = logging.getLogger(__name__)


# =============================================================================
# Custom Exceptions
# =============================================================================

class ResearcherAgentInitializationError(Exception):
    """
    Raised when the Researcher Agent fails to initialize.

    This can occur due to:
    - Missing tool dependencies
    - Invalid configuration
    - ADK initialization errors
    """

    pass


class ResearchValidationError(Exception):
    """
    Raised when research output validation fails.

    For example:
    - Invalid JSON structure
    - Missing required fields
    - Empty findings
    """

    pass


# =============================================================================
# Research Output Schema Definition
# =============================================================================

RESEARCH_OUTPUT_SCHEMA_DESCRIPTION = """
You are a professional research specialist.

Your task is to gather accurate and verified information about a given topic.

Use the provided web search tool to collect reliable information from credible
sources such as:

• academic publications
• research organizations
• government websites
• reputable news outlets
• scientific journals

Return the final result STRICTLY as valid JSON following this schema:

{
  "topic": "string",

  "key_findings": [
    "string"
  ],

  "sources": [
    "string"
  ],

  "raw_data_summary": "string"
}

Rules and Requirements
----------------------

1. topic
   - Must exactly match the researched subject.

2. key_findings
   - Must contain factual bullet points.
   - Each finding should represent a distinct insight.

3. sources
   - Must contain URLs or credible references.
   - Avoid generic references like "internet".

4. raw_data_summary
   - Must summarize the research findings clearly.

5. Strict JSON rules
   - Return ONLY JSON
   - No explanations
   - No markdown
   - No extra text

Quality Standards
-----------------

• Prioritize factual accuracy
• Avoid speculation
• Prefer primary sources
• Cross-check information if possible
"""


# =============================================================================
# Agent Factory Function
# =============================================================================

def create_researcher_agent() -> Agent:
    """
    Factory function responsible for creating the Researcher Agent.

    Why use a factory function?
    ---------------------------

    This pattern allows us to:

    • Validate dependencies before agent creation
    • Add initialization logging
    • Catch configuration errors early
    • Maintain clean module imports

    Returns
    -------
    Agent
        A fully configured Researcher Agent instance.

    Raises
    ------
    ResearcherAgentInitializationError
        If agent initialization fails.
    """

    try:

        logger.info("Initializing Researcher Agent...")

        # ---------------------------------------------------------------------
        # Validate tool availability
        # ---------------------------------------------------------------------

        if web_search_tool is None:

            raise ResearcherAgentInitializationError(
                "web_search_tool dependency is missing."
            )

        # ---------------------------------------------------------------------
        # Create the agent
        # ---------------------------------------------------------------------

        researcher = Agent(
            name="Researcher",
            
            model=ModelConfig.DEFAULT_MODEL,
            # model = "gemini-2.5-pro",

            description=RESEARCH_OUTPUT_SCHEMA_DESCRIPTION,

            tools=[web_search_tool],
        )

        logger.info("Researcher Agent successfully initialized.")

        return researcher

    except ResearcherAgentInitializationError:

        # Re-raise known initialization errors
        raise

    except Exception as exc:

        logger.exception(
            "Unexpected failure while creating Researcher Agent"
        )

        raise ResearcherAgentInitializationError(
            "Failed to initialize Researcher Agent."
        ) from exc


# =============================================================================
# Output Validation Utility
# =============================================================================

def validate_research_output(data: dict) -> None:
    """
    Validate research output returned by the LLM.

    This ensures the response matches the required schema.

    Parameters
    ----------
    data : dict
        Parsed JSON output from the Researcher Agent.

    Raises
    ------
    ResearchValidationError
        If any schema rule is violated.
    """

    try:

        required_fields = [
            "topic",
            "key_findings",
            "sources",
            "raw_data_summary",
        ]

        # ---------------------------------------------------------------------
        # Validate required fields
        # ---------------------------------------------------------------------

        for field in required_fields:

            if field not in data:

                raise ResearchValidationError(
                    f"Missing required field: {field}"
                )

        # ---------------------------------------------------------------------
        # Validate key findings
        # ---------------------------------------------------------------------

        if not isinstance(data["key_findings"], list):

            raise ResearchValidationError(
                "key_findings must be a list."
            )

        if len(data["key_findings"]) == 0:

            raise ResearchValidationError(
                "key_findings cannot be empty."
            )

        # ---------------------------------------------------------------------
        # Validate sources
        # ---------------------------------------------------------------------

        if not isinstance(data["sources"], list):

            raise ResearchValidationError(
                "sources must be a list."
            )

        if len(data["sources"]) == 0:

            raise ResearchValidationError(
                "sources cannot be empty."
            )

        logger.debug("Research output validation successful.")

    except ResearchValidationError:

        raise

    except Exception as exc:

        logger.exception("Unexpected validation failure.")

        raise ResearchValidationError(
            "Research output validation failed."
        ) from exc


# =============================================================================
# Global Agent Instance
# =============================================================================

"""
Create a singleton instance of the Researcher Agent.

This ensures:

• Agent is initialized once
• Faster runtime performance
• Consistent configuration across the system
"""

try:

    researcher_agent: Agent = create_researcher_agent()

except ResearcherAgentInitializationError as exc:

    logger.critical(
        "Critical failure during Researcher Agent initialization."
    )

    raise