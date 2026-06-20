import json
import logging
from typing import Dict, Any
from arena_agent.models.router import OpenRouterClient

logger = logging.getLogger("arena_agent.agents.judge")

class Judge:
    """
    Judge Agent: Evaluates solutions against task requirements, constraints,
    and runs checks to produce a numerical confidence score (0.0 to 1.0).
    """
    def __init__(self, client: OpenRouterClient):
        self.client = client

    async def evaluate_solution(self, task: str, solution: str, code_exec_output: str = "") -> Dict[str, Any]:
        logger.info("[Judge] Evaluating solution correctness and calculating confidence...")
        
        prompt = f"""You are the Judge Node in an autonomous agent.
Evaluate the proposed solution against the user's task.

Task:
{task}

Proposed Solution:
{solution}

Code Execution Output (if any):
{code_exec_output}

Analyze if the solution is complete, mathematically/logically correct, and matches all constraints.
Output your evaluation as a raw JSON object containing exactly these fields (do not wrap in markdown or add code fences):
{{
  "is_correct": boolean,
  "confidence_score": float (0.0 to 1.0 representing how confident you are that this solution is perfect),
  "feedback": "string detailing any errors, omissions, or formatting issues found. If correct, write 'None'."
}}
"""
        messages = [
            {"role": "system", "content": "You are a strict, objective grading system. Output only raw JSON."},
            {"role": "user", "content": prompt}
        ]
        
        try:
            raw_response = await self.client.generate("judge", messages, temperature=0.0)
            
            # Clean response from potential markdown code fences
            cleaned = raw_response.strip()
            if cleaned.startswith("```"):
                lines = cleaned.splitlines()
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines[-1].startswith("```"):
                    lines = lines[:-1]
                cleaned = "\n".join(lines).strip()

            result = json.loads(cleaned)
            logger.info(f"[Judge] Results parsed: Correct={result.get('is_correct')}, Confidence={result.get('confidence_score')}")
            return result
        except Exception as e:
            logger.error(f"[Judge] Failed to evaluate solution: {e}. Falling back to default evaluation.")
            raw_preview = raw_response[:100] if 'raw_response' in locals() else str(e)
            return {
                "is_correct": False,
                "confidence_score": 0.5,
                "feedback": f"Judge error: Failed to parse evaluation output. Reason: {raw_preview}"
            }
