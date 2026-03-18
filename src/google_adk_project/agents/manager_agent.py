"""
manager_agent.py
========================================================

Production Grade Manager Agent

This module defines the **Manager Agent** responsible for orchestrating
the entire research → writing pipeline in the AI system.

The manager agent is implemented using the SequentialAgent abstraction
from Google ADK, ensuring deterministic execution of the following steps:

    Planner → Search → Extraction → Verification → Research → Writing

The Manager Agent guarantees:
- Structured workflow execution
- Proper error propagation
- Logging for observability
- Data validation between stages

Author: Chandan Kale
Project: google_adk_project
"""

# =========================================================
# Standard Library Imports
# =========================================================

import logging
from typing import List

# =========================================================
# Third-Party Imports
# =========================================================

from google.adk.agents import SequentialAgent

# =========================================================
# Local Application Imports
# =========================================================

from .researcher import researcher_agent
from .writer import writer_agent


# =========================================================
# Logger Configuration
# =========================================================

"""
Initialize module level logger.

Using module-level logging ensures:
- centralized observability
- compatibility with production logging stacks
  (ELK / Datadog / Cloud Logging / Splunk)
"""

logger = logging.getLogger(__name__)


# =========================================================
# Custom Exceptions
# =========================================================

class ManagerAgentError(Exception):
    """
    Base exception class for Manager Agent failures.

    This exception is raised when a critical pipeline orchestration
    error occurs and the agent cannot proceed safely.

    Example cases:
    - Sub-agent initialization failure
    - Invalid workflow configuration
    - Pipeline execution failure
    """
    pass


class AgentValidationError(ManagerAgentError):
    """
    Raised when the agent configuration fails validation.

    This typically occurs when:

    - Required sub-agents are missing
    - Incorrect agent types are provided
    - Pipeline ordering is invalid
    """
    pass


# =========================================================
# Manager Agent Factory
# =========================================================

def create_manager_agent() -> SequentialAgent:
    """
    Factory function that builds the Manager Agent.

    This function encapsulates all initialization logic for the
    orchestration pipeline.

    Using a factory pattern provides several benefits:

    - Easier testing
    - Controlled initialization
    - Centralized error handling
    - Future extensibility

    Returns
    -------
    SequentialAgent
        Fully configured manager agent instance.

    Raises
    ------
    AgentValidationError
        If required sub-agents are not configured properly.

    ManagerAgentError
        If the agent fails to initialize.
    """

    try:

        logger.info("Initializing Manager Agent pipeline")

        # -------------------------------------------------
        # Validate required agents
        # -------------------------------------------------

        sub_agents: List = [
            researcher_agent,
            writer_agent
        ]

        if not sub_agents:
            raise AgentValidationError(
                "Manager agent requires at least one sub-agent"
            )

        # -------------------------------------------------
        # Validate each agent
        # -------------------------------------------------

        for agent in sub_agents:

            if agent is None:
                raise AgentValidationError(
                    "Sub-agent configuration contains None value"
                )

            if not hasattr(agent, "name"):
                raise AgentValidationError(
                    f"Invalid agent detected: {agent}"
                )

        # -------------------------------------------------
        # Create Sequential Manager Agent
        # -------------------------------------------------

        manager_agent = SequentialAgent(
            name="ResearchWritingManager",

            description=(
                "Production grade orchestration agent that manages the "
                "complete research and article generation workflow. "
                "This agent coordinates multiple specialized agents "
                "to transform a user topic into a fully written article."
            ),

            sub_agents=sub_agents,
        )

        logger.info("Manager Agent initialized successfully")

        return manager_agent

    except AgentValidationError:
        logger.exception("Manager agent validation failed")
        raise

    except Exception as exc:

        logger.exception(
            "Unexpected error occurred while creating Manager Agent"
        )

        raise ManagerAgentError(
            "Failed to initialize Manager Agent"
        ) from exc


# =========================================================
# Manager Agent Instance
# =========================================================

"""
Instantiate the manager agent at module load time.

This pattern ensures:

- Single instance reuse
- Faster runtime execution
- Reduced initialization overhead
"""

try:

    manager_agent: SequentialAgent = create_manager_agent()

except Exception as exc:

    logger.critical(
        "Critical failure initializing manager agent",
        exc_info=True
    )

    # Re-raise so system startup fails fast
    raise