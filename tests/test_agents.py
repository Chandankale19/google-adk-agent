import pytest
from google.adk.evaluation import AgentEvaluator
from my_adk_project.agents.host_agent import host_agent

@pytest.mark.asyncio
async def test_agent_trajectory():
    # AgentEvaluator runs the agent and compares its steps to your JSON
    results = await AgentEvaluator.evaluate(
        agent=host_agent,
        dataset_path="tests/eval_cases.json",
        config_path="tests/test_config.json"
    )
    
    # Assert that the average score meets your production threshold
    assert results.summary.score >= 0.8