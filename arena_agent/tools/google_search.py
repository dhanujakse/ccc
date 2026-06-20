import requests
import logging
from typing import List, Dict, Any
from arena_agent.config import GOOGLE_SEARCH_API_KEY, GOOGLE_CSE_ID

logger = logging.getLogger("arena_agent.tools.google_search")

def google_search(query: str, num_results: int = 5) -> List[Dict[str, Any]]:
    """
    Queries Google Custom Search API. Falls back to DuckDuckGo search if keys are missing.
    """
    if not GOOGLE_SEARCH_API_KEY or not GOOGLE_CSE_ID:
        logger.info("[GoogleSearch] Keys not set. Falling back to DuckDuckGo search...")
        try:
            from duckduckgo_search import DDGS
            with DDGS() as ddgs:
                ddg_results = list(ddgs.text(query, max_results=num_results))
                results = []
                for item in ddg_results:
                    results.append({
                        "title": item.get("title", "No Title"),
                        "link": item.get("href", ""),
                        "snippet": item.get("body", "")
                    })
                logger.info(f"[GoogleSearch/DDG] Successfully fetched {len(results)} results from DuckDuckGo.")
                return results
        except Exception as e:
            logger.error(f"[GoogleSearch/DDG] DuckDuckGo fallback search failed: {e}")
            return [
                {
                    "title": f"Mock Google Result for '{query}'",
                    "link": "https://example.com/mock-google-search",
                    "snippet": f"This is a simulated snippet matching your search query: {query}. Setup GOOGLE_SEARCH_API_KEY & GOOGLE_CSE_ID to fetch live results."
                }
            ]

    url = "https://www.googleapis.com/customsearch/v1"
    params = {
        "key": GOOGLE_SEARCH_API_KEY,
        "cx": GOOGLE_CSE_ID,
        "q": query,
        "num": num_results
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        results = []
        for item in data.get("items", []):
            results.append({
                "title": item.get("title"),
                "link": item.get("link"),
                "snippet": item.get("snippet")
            })
        return results
    except Exception as e:
        logger.error(f"[GoogleSearch] Search failed: {e}")
        return [{"error": f"Search execution failed: {str(e)}"}]
