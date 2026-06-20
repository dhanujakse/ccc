import logging
from arena_agent.models.router import OpenRouterClient

logger = logging.getLogger("arena_agent.agents.reflection")

class Reflector:
    """
    Reflection Agent: Identifies weak sections in the current solution and refines them
    without rewriting the entire answer, optimizing token efficiency.
    """
    def __init__(self, client: OpenRouterClient):
        self.client = client

    async def reflect_and_improve(self, task: str, current_solution: str, judge_feedback: str) -> str:
        logger.info("[Reflector] Analyzing solution weaknesses and reflecting...")
        
        prompt = f"""You are the Reflection Node in an autonomous agent.
Analyze the task, the current solution, and the judge's critiques.
Your goal is to optimize the solution by targeting ONLY the weak or incorrect sections.

Task:
{task}

Current Solution:
{current_solution}

Judge Feedback & Criticisms:
{judge_feedback}

Instructions:
1. Identify the weak, missing, or incorrect parts in the current solution.
2. Formulate improvements for those sections.
3. Combine the untouched good parts and the corrected parts into a single, polished, correct solution.
4. Output only the final improved solution.
"""
        messages = [
            {"role": "system", "content": "You are a senior refactoring and code review agent. Improve the solution iteratively."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            improved_solution = await self.client.generate("reflection", messages, temperature=0.1)
            return improved_solution.strip()
        except Exception as e:
            logger.error(f"[Reflector] Reflection failed: {e}")
            return current_solution  # Return the original if reflection failed
