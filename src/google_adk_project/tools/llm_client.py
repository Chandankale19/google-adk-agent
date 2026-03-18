"""
Reusable LLM client wrapper with retry handling.

Handles:
- API rate limits (429)
- temporary API failures
- network errors
"""

import asyncio
import logging
from google.genai.errors import ClientError
from google_adk_project.shared.config import ModelConfig

logger = logging.getLogger(__name__)


async def execute_with_retry(agent, prompt):
    """
    Execute an agent call with automatic retry.

    Parameters
    ----------
    agent : Agent
        The ADK agent instance.

    prompt : str
        User query or input.

    Returns
    -------
    response
        LLM response object.

    Raises
    ------
    RuntimeError
        If retries exceed configured limit.
    """

    retries = ModelConfig.MAX_RETRIES

    for attempt in range(retries):

        try:

            logger.info(
                "Executing LLM request (attempt %s/%s)",
                attempt + 1,
                retries
            )

            result = await agent.run_async(prompt)

            return result

        except ClientError as error:

            if "429" in str(error):

                wait_time = ModelConfig.RETRY_DELAY_SECONDS

                logger.warning(
                    "Rate limit exceeded. Retrying in %s seconds.",
                    wait_time
                )

                await asyncio.sleep(wait_time)

            else:

                logger.exception("Unexpected LLM error")

                raise

    raise RuntimeError(
        "LLM request failed after maximum retry attempts"
    )