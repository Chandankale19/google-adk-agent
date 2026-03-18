import pytest
from my_adk_project.tools.search_tools import web_search

def test_web_search_valid_query():
    # Test that the tool returns expected structure, not just a string
    result = web_search("Google ADK 2026")
    assert "Agent Development Kit" in result
    assert isinstance(result, str)

def test_web_search_empty_query():
    with pytest.raises(ValueError):
        web_search("")