import requests
import logging
from typing import Dict, Any, Optional
from arena_agent.config import FIRECRAWL_API_KEY

logger = logging.getLogger("arena_agent.tools.firecrawl")

def firecrawl_extract(url_to_crawl: str) -> Dict[str, Any]:
    """
    Extracts clean Markdown from a page using Firecrawl API. Falls back if key is missing.
    """
    if not FIRECRAWL_API_KEY:
        logger.warning("[Firecrawl] FIRECRAWL_API_KEY not set. Returning mock extraction.")
        return {
            "success": True,
            "markdown": f"# Mock Content for {url_to_crawl}\n\nThis is a mock page extraction. Configure FIRECRAWL_API_KEY to fetch clean, reader-friendly markdown from this URL."
        }

    # Standard Firecrawl endpoint is usually https://api.firecrawl.dev/v1/scrape or similar
    url = "https://api.firecrawl.dev/v1/scrape"
    headers = {
        "Authorization": f"Bearer {FIRECRAWL_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "url": url_to_crawl,
        "formats": ["markdown"]
    }

    try:
        response = requests.post(url, json=payload, headers=headers, timeout=20)
        response.raise_for_status()
        data = response.json()
        
        if data.get("success"):
            markdown_content = data.get("data", {}).get("markdown", "")
            return {
                "success": True,
                "markdown": markdown_content
            }
        else:
            return {
                "success": False,
                "error": data.get("error", "Extraction unsuccessful")
            }
    except Exception as e:
        logger.error(f"[Firecrawl] Scrape failed: {e}")
        return {
            "success": False,
            "error": str(e)
        }
