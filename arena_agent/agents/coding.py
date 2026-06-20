import logging
import re
from typing import Dict, Any, Tuple
from arena_agent.models.router import OpenRouterClient
from arena_agent.tools.code_runner import execute_code

logger = logging.getLogger("arena_agent.agents.coding")

class CodingAgent:
    """
    Coding Agent: Writes code in a specified language, runs it, checks for errors, and self-corrects in a loop.
    """
    def __init__(self, client: OpenRouterClient, max_retries: int = 4):
        self.client = client
        self.max_retries = max_retries

    def _extract_code(self, response: str, language: str = "python") -> str:
        """Extracts code blocks of a specific language from markdown."""
        lang = language.lower().strip()
        # Try finding language-specific block first
        pattern = rf"```{lang}\s*(.*?)\s*```"
        match = re.search(pattern, response, re.DOTALL | re.IGNORECASE)
        if match:
            return match.group(1)
        
        # Fallback: check for any markdown code block
        pattern_generic = r"```\s*(.*?)\s*```"
        match_generic = re.search(pattern_generic, response, re.DOTALL)
        if match_generic:
            return match_generic.group(1)
            
        return response

    async def solve_coding_task(self, task: str, plan: str, research_notes: str = "", language: str = "python") -> Dict[str, Any]:
        logger.info(f"[CodingAgent] Generating initial {language} code...")
        
        prompt = f"""You are the Coding Node in an autonomous agent.
Write a complete, working {language} script to solve the following task. Ensure the script includes assertions, prints the final answer, or handles output requirements correctly.

Task:
{task}

Plan:
{plan}

Research/Factual Notes:
{research_notes}

Write a complete, self-contained {language} script. Wrap your code inside a ```{language} ``` code block.
"""
        messages = [
            {"role": "system", "content": f"You are an expert {language} engineer. Output complete, working code within code blocks."},
            {"role": "user", "content": prompt}
        ]
        
        retry_count = 0
        current_code = ""
        
        while retry_count <= self.max_retries:
            logger.info(f"[CodingAgent] Generation attempt {retry_count + 1} for {language}...")
            response = await self.client.generate("coding", messages, temperature=0.1)
            current_code = self._extract_code(response, language)
            
            # Execute code
            run_result = execute_code(current_code, language)
            
            if run_result["success"]:
                logger.info(f"[CodingAgent] Code executed successfully! Stderr was empty/exit code 0.")
                return {
                    "success": True,
                    "code": current_code,
                    "stdout": run_result["stdout"],
                    "stderr": run_result["stderr"],
                    "attempts": retry_count + 1
                }
            
            # If execution failed, prepare feedback prompt for correction
            logger.warning(f"[CodingAgent] Code execution failed. Error:\n{run_result['stderr']}")
            
            messages.append({"role": "assistant", "content": f"```{language}\n{current_code}\n```"})
            
            correction_prompt = f"""The code execution failed. Please fix the error and provide the updated complete code.

Stdout:
{run_result['stdout']}

Stderr / Error:
{run_result['stderr']}

Rules:
1. Make sure to fix any syntax errors, module import issues, or logic bugs.
2. Output the full corrected {language} script wrapped in ```{language} and ```.
"""
            messages.append({"role": "user", "content": correction_prompt})
            retry_count += 1
            
        logger.error("[CodingAgent] Exceeded maximum retries for coding task.")
        return {
            "success": False,
            "code": current_code,
            "stdout": "",
            "stderr": "Exceeded maximum coding execution retries. Last error: " + (run_result.get("stderr") or ""),
            "attempts": retry_count
        }
