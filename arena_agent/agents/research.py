import logging
from typing import Dict, Any, List
from arena_agent.models.router import OpenRouterClient
from arena_agent.tools.tavily import tavily_search
from arena_agent.tools.google_search import google_search
from arena_agent.tools.firecrawl import firecrawl_extract

logger = logging.getLogger("arena_agent.agents.research")

class Researcher:
    """
    Research Agent: Extracts search queries, conducts adaptive web searches,
    extracts pages via Firecrawl, and synthesizes information.
    """
    def __init__(self, client: OpenRouterClient):
        self.client = client

    async def conduct_research(self, task: str, plan: str) -> str:
        logger.info("[Researcher] Conducting research...")
        
        # Determine the best query to search
        query_prompt = f"""Based on the task and plan below, output a single optimal search query to gather factual information. Output ONLY the raw search query string.

Task:
{task}

Plan:
{plan}
"""
        messages = [
            {"role": "system", "content": "You are a research analyst. Output only the search query."},
            {"role": "user", "content": query_prompt}
        ]
        
        search_query = task  # Default fallback
        try:
            res = await self.client.generate("research", messages, temperature=0.0)
            search_query = res.strip().strip('"')
            logger.info(f"[Researcher] Generated query: '{search_query}'")
        except Exception as e:
            logger.warning(f"[Researcher] Query generation failed: {e}. Using task as query.")

        # Search hierarchy: Tavily first, Google second
        logger.info(f"[Researcher] Querying Tavily...")
        results = tavily_search(search_query)
        
        # If Tavily returned error or mock/empty, try Google
        if not results or "error" in results[0] or "Mock" in results[0].get("title", ""):
            logger.info(f"[Researcher] Tavily failed or was mock. Querying Google Custom Search...")
            google_results = google_search(search_query)
            if google_results and "error" not in google_results[0]:
                results = google_results

        # Format search notes
        search_notes = ""
        for i, res in enumerate(results):
            title = res.get("title", "No Title")
            link = res.get("link", "")
            snippet = res.get("snippet", "")
            search_notes += f"[{i+1}] Title: {title}\nURL: {link}\nSnippet: {snippet}\n\n"

        # Synthesize results
        synth_prompt = f"""Synthesize the following search results into a clean set of research notes to help solve the task. Include facts, statistics, and citations.

Task: {task}
Search Query: {search_query}

Search Results:
{search_notes}

Output only the synthesized research notes. Keep it concise.
"""
        synth_messages = [
            {"role": "system", "content": "You are a professional synthesis engine. Output clean, fact-checked research notes."},
            {"role": "user", "content": synth_prompt}
        ]
        
        try:
            research_notes = await self.client.generate("research", synth_messages, temperature=0.2)
            return research_notes.strip()
        except Exception as e:
            logger.error(f"[Researcher] Synthesis failed: {e}")
            return f"Raw Search Snippets:\n{search_notes}"
