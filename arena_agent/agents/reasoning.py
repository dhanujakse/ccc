import logging
from arena_agent.models.router import OpenRouterClient

logger = logging.getLogger("arena_agent.agents.reasoning")

class Reasoner:
    """
    Reasoning Agent: Executes detailed chain-of-thought analysis for math, logic, or complex tasks.
    """
    def __init__(self, client: OpenRouterClient):
        self.client = client

    async def reason_task(self, task: str, plan: str, research_notes: str = "") -> str:
        logger.info("[Reasoner] Performing chain-of-thought reasoning...")
        
        prompt = f"""You are the Reasoning Node in an autonomous agent.
Analyze the task, plan, and any research notes provided. Produce a step-by-step mathematical/logical reasoning chain, then conclude with the solution.

Task:
{task}

Plan:
{plan}

Research Notes:
{research_notes}

Provide your detailed reasoning steps, clearly showing your mathematical derivations or logical deductions.
Conclude with a clear, final answer marked as 'Final Answer: <content>'.
"""
        messages = [
            {"role": "system", "content": "You are a master of logic and mathematics. Think deeply and trace your steps carefully."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            reasoning_output = await self.client.generate("reasoning", messages, temperature=0.1)
            return reasoning_output.strip()
        except Exception as e:
            logger.error(f"[Reasoner] Reasoning failed: {e}")
            return f"Reasoning Fallback: Direct task analysis could not be calculated. Error details: {str(e)}"
