from google.adk.tools import FunctionTool
from ddgs import DDGS

def web_search(query: str) -> str:
    """
    Searches the web for the given query and returns a summary of results.
    
    Args:
        query: The search terms to look up.
    """
    # For now, we'll use a placeholder. 
    # Later you can integrate Tavily or Google Search API here.

    results = []

    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=5):
            results.append(f"{r['title']} - {r['href']}")

    return "\n".join(results)
    return f"Search results for '{query}': Gemini 3 Flash is the latest model in 2026."
web_search_tool = FunctionTool(func=web_search)