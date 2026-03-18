"""
host_agent.py

This module defines the Host Agent for the Google ADK multi-agent system.

The Host Agent acts as the primary entry point for all user interactions.
It receives incoming prompts from users and delegates the processing of
those prompts to the appropriate internal workflow agents.

In a production AI research system, the Host Agent typically performs
the following responsibilities:

1. Accept user input from CLI, API, or application layer
2. Validate and sanitize incoming prompts
3. Route the request to the appropriate internal agent workflow
4. Handle errors gracefully
5. Provide logging and observability for debugging and monitoring

Architecture:

User
  ↓
Host Agent
  ↓
Manager Agent
  ↓
Specialized agents (Researcher, Writer, etc.)

Author: Production AI System
"""

from __future__ import annotations

import logging
import traceback
from typing import Optional

from google.adk.agents import Agent

# Import internal project modules
from google_adk_project.agents.manager_agent import manager_agent
from google_adk_project.shared.config import settings, ModelConfig


# -----------------------------------------------------------------------------
# Logger Initialization
# -----------------------------------------------------------------------------

logger = logging.getLogger(__name__)


# -----------------------------------------------------------------------------
# Custom Exception Definitions
# -----------------------------------------------------------------------------

class HostAgentInitializationError(Exception):
    """
    Exception raised when the Host Agent fails to initialize properly.

    This can occur due to:
    - Missing configuration
    - Manager agent initialization failure
    - Dependency issues
    """
    pass


class InvalidUserInputError(Exception):
    """
    Exception raised when the user provides invalid input.

    Examples:
    - Empty prompt
    - Non-string prompt
    - Prompt exceeding allowed length
    """
    pass


# -----------------------------------------------------------------------------
# Input Validation Utilities
# -----------------------------------------------------------------------------

def validate_user_prompt(prompt: str) -> str:
    """
    Validates the incoming user prompt.

    This function ensures the user input meets the minimum
    requirements before it is passed to the agent system.

    Parameters
    ----------
    prompt : str
        Raw input prompt provided by the user.

    Returns
    -------
    str
        Sanitized prompt string.

    Raises
    ------
    InvalidUserInputError
        If the prompt is invalid.
    """

    try:

        if prompt is None:
            raise InvalidUserInputError("User prompt cannot be None.")

        if not isinstance(prompt, str):
            raise InvalidUserInputError(
                f"Prompt must be a string. Received type: {type(prompt)}"
            )

        cleaned_prompt = prompt.strip()

        if cleaned_prompt == "":
            raise InvalidUserInputError("Prompt cannot be empty.")

        if len(cleaned_prompt) > settings.MAX_PROMPT_LENGTH:
            raise InvalidUserInputError(
                f"Prompt exceeds maximum allowed length: "
                f"{settings.MAX_PROMPT_LENGTH}"
            )

        return cleaned_prompt

    except InvalidUserInputError:
        raise

    except Exception as exc:
        logger.error("Unexpected error during prompt validation")
        logger.error(traceback.format_exc())
        raise InvalidUserInputError(str(exc)) from exc


# -----------------------------------------------------------------------------
# Host Agent Factory
# -----------------------------------------------------------------------------

def create_host_agent() -> Agent:
    """
    Factory function responsible for creating the Host Agent.

    Using a factory pattern ensures the agent initialization
    logic is isolated and easier to test.

    Returns
    -------
    Agent
        Configured Host Agent instance.

    Raises
    ------
    HostAgentInitializationError
        If the agent cannot be created.
    """

    try:

        logger.info("Initializing Host Agent...")

        # ---------------------------------------------------------------------
        # Validate manager agent dependency
        # ---------------------------------------------------------------------

        if manager_agent is None:
            raise HostAgentInitializationError(
                "Manager agent dependency is not initialized."
            )

        # ---------------------------------------------------------------------
        # Create Host Agent
        # ---------------------------------------------------------------------

        host_agent = Agent(
            name="ResearchWritingHost",

            # model = "gemini-2.5-pro",
            model=ModelConfig.DEFAULT_MODEL,
            
            description=(
                "Primary entry-point agent responsible for receiving "
                "user requests and delegating tasks to the internal "
                "research and writing workflow agents."
            ),

            sub_agents=[manager_agent],
        )

        logger.info("Host Agent successfully initialized.")

        return host_agent

    except HostAgentInitializationError:
        raise

    except Exception as exc:

        logger.error("Host Agent initialization failed.")
        logger.error(traceback.format_exc())

        raise HostAgentInitializationError(
            "Failed to initialize Host Agent."
        ) from exc


# -----------------------------------------------------------------------------
# Global Host Agent Instance
# -----------------------------------------------------------------------------

try:
    """
    Initialize the global Host Agent instance.

    This instance will be used by the ADK runtime when the system starts.
    """

    host_agent: Agent = create_host_agent()

except Exception as exc:
    logger.critical("Critical failure during Host Agent startup.")
    logger.critical(traceback.format_exc())
    raise


# -----------------------------------------------------------------------------
# Health Check Utility
# -----------------------------------------------------------------------------

def health_check() -> bool:
    """
    Performs a health check for the Host Agent.

    This function verifies that the Host Agent and its dependencies
    are properly initialized.

    Returns
    -------
    bool
        True if the system is healthy, otherwise False.
    """

    try:

        if host_agent is None:
            logger.error("Host agent instance is None.")
            return False

        if manager_agent is None:
            logger.error("Manager agent dependency missing.")
            return False

        logger.info("Host Agent health check passed.")

        return True

    except Exception:

        logger.error("Health check failed.")
        logger.error(traceback.format_exc())

        return False


# -----------------------------------------------------------------------------
# Debug Utility
# -----------------------------------------------------------------------------

def debug_agent_structure() -> None:
    """
    Prints the internal agent hierarchy.

    Useful for debugging complex multi-agent systems.
    """

    try:

        logger.info("Host Agent Structure")

        logger.info(f"Host Agent: {host_agent.name}")

        for agent in host_agent.sub_agents:
            logger.info(f"Sub-Agent: {agent.name}")

    except Exception:
        logger.error("Failed to print agent structure.")
        logger.error(traceback.format_exc())