import requests
import logging
from typing import List, Dict, Any
from arena_agent.config import TAVILY_API_KEY

logger = logging.getLogger("arena_agent.tools.tavily")

def tavily_search(query: str, num_results: int = 5) -> List[Dict[str, Any]]:
    """
    Queries Tavily Search API. Falls back to mock results if API key is missing.
    """
    if not TAVILY_API_KEY:
        logger.warning("[Tavily] TAVILY_API_KEY not set. Returning mock results.")
        return [
            {
                "title": f"Mock Tavily Result for '{query}'",
                "link": "https://example.com/mock-tavily-search",
                "snippet": f"This is a simulated Tavily search result for query: {query}. Set TAVILY_API_KEY for live index searching."
            }
        ]

    url = "https://api.tavily.com/search"
    payload = {
        "api_key": TAVILY_API_KEY,
        "query": query,
        "max_results": num_results
    }

    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        results = []
        for item in data.get("results", []):
            results.append({
                "title": item.get("title"),
                "link": item.get("url"),
                "snippet": item.get("content")
            })
        return results
    except Exception as e:
        logger.error(f"[Tavily] Search failed: {e}")
        return [{"error": f"Search execution failed: {str(e)}"}]
