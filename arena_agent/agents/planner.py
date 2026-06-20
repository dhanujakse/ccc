import logging
from arena_agent.models.router import OpenRouterClient

logger = logging.getLogger("arena_agent.agents.planner")

class Planner:
    """
    Planning Agent: Generates execution strategies and structured steps to solve tasks.
    """
    def __init__(self, client: OpenRouterClient):
        self.client = client

    async def create_plan(self, task: str, evaluation: dict) -> str:
        logger.info("[Planner] Creating execution plan...")
        
        prompt = f"""You are the Planning Node in an autonomous agent cognitive architecture.
Generate a structured, logical plan of execution to solve the user's task.

Task:
\"\"\"{task}\"\"\"

Evaluation Metadata:
Category: {evaluation.get('category')}
Complexity: {evaluation.get('complexity')}
Required Tools: {evaluation.get('required_tools')}

Please outline:
1. The logical sub-steps required.
2. What data/information needs to be collected or computed.
3. How to verify the final answer.

Output only the plan as clean markdown list. Keep it concise.
"""
        messages = [
            {"role": "system", "content": "You are a professional software architect and planner. Create clear, concise plans."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            plan = await self.client.generate("planning", messages, temperature=0.2)
            return plan.strip()
        except Exception as e:
            logger.error(f"[Planner] Planning failed: {e}")
            return f"Plan fallback:\n1. Execute task directly: '{task}'."
