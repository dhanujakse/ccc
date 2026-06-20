import json
import logging
from typing import Dict, Any
from arena_agent.models.router import OpenRouterClient

logger = logging.getLogger("arena_agent.agents.evaluation")

class Evaluator:
    """
    Phase 0 Evaluator: Performs initial fast analysis of the task using the cheapest model.
    """
    def __init__(self, client: OpenRouterClient):
        self.client = client

    async def evaluate_task(self, task: str) -> Dict[str, Any]:
        """
        Analyzes the task and returns complexity, category, and resource parameters.
        """
        logger.info("[Evaluator] Performing Phase 0 Task Evaluation...")
        
        prompt = f"""You are the Phase 0 Evaluation Engine for an autonomous agent.
Your goal is to perform a fast evaluation of the task to determine execution parameters.

Task:
\"\"\"{task}\"\"\"

Analyze the task and return a raw JSON object containing exactly these fields (do not wrap in markdown or add code fences):
{{
  "category": "coding", "math", "research", or "general",
  "complexity": "easy", "medium", or "hard",
  "language": "python", "typescript", "javascript", "bash", or "none" (if coding, identify the programming language; otherwise "none"),
  "confidence": 0.0 to 1.0 (estimate how confident you are that the task can be solved directly),
  "estimated_tokens": integer representing estimated token budget,
  "required_tools": array of strings (e.g. ["python_runner", "calculator", "google_search", "tavily", "firecrawl"]),
  "need_search": boolean (whether searching the web is required),
  "need_reflection": boolean (whether targeted reflection is required)
}}
"""

        messages = [
            {"role": "system", "content": "You are a precise task evaluator. Output only raw JSON."},
            {"role": "user", "content": prompt}
        ]

        try:
            raw_response = await self.client.generate("evaluation", messages, temperature=0.0)
            
            # Clean response from potential markdown code fences
            cleaned = raw_response.strip()
            if cleaned.startswith("```"):
                # strip opening ```json or ``` and closing ```
                lines = cleaned.splitlines()
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines[-1].startswith("```"):
                    lines = lines[:-1]
                cleaned = "\n".join(lines).strip()

            result = json.loads(cleaned)
            logger.info(f"[Evaluator] Parsed Task Metadata: Category={result.get('category')}, Language={result.get('language')}, Complexity={result.get('complexity')}, Confidence={result.get('confidence')}")
            return result
        except Exception as e:
            logger.error(f"[Evaluator] Evaluation failed: {e}. Falling back to default parameters.")
            # Default fallback parameters
            return {
                "category": "general",
                "complexity": "easy",
                "language": "none",
                "confidence": 0.5,
                "estimated_tokens": 15000,
                "required_tools": [],
                "need_search": True,
                "need_reflection": True
            }
        
# Helper test executor
if __name__ == "__main__":
    import asyncio
    async def test():
        client = OpenRouterClient()
        evaluator = Evaluator(client)
        res = await evaluator.evaluate_task("Calculate 1234 * 5678 and output it.")
        print(res)
    asyncio.run(test())
