import os
import json
import logging
from typing import List, Dict, Any, Optional
from openai import AsyncOpenAI
from arena_agent.config import OPENROUTER_API_KEY, OPENROUTER_BASE_URL, DEFAULT_MODELS
from arena_agent.models.token_manager import TokenBudgetManager

logger = logging.getLogger("arena_agent.router")

class OpenRouterClient:
    """
    Communicates with OpenRouter, handles dynamic model selection and token budget reporting.
    """
    def __init__(self, token_manager: Optional[TokenBudgetManager] = None):
        self.token_manager = token_manager
        
        # Determine if we have a valid key. If not, we run in simulated mode for testing/safety.
        self.api_key = OPENROUTER_API_KEY
        self.simulated = not bool(self.api_key)
        
        if self.simulated:
            logger.warning("[Router] No OPENROUTER_API_KEY environment variable set. Running in SIMULATED mode.")
            self.client = None
        else:
            self.client = AsyncOpenAI(
                base_url=OPENROUTER_BASE_URL,
                api_key=self.api_key,
            )

    def set_token_manager(self, token_manager: TokenBudgetManager):
        self.token_manager = token_manager

    async def generate(
        self,
        node_name: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: Optional[int] = None,
        response_format: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Sends a request to the appropriate OpenRouter model based on the node name.
        """
        # Resolve model
        model = DEFAULT_MODELS.get(node_name, DEFAULT_MODELS["evaluation"])
        
        if self.token_manager and self.token_manager.is_budget_exceeded():
            logger.error(f"[Router] Budget exceeded! Refusing to send request to model {model}.")
            raise ValueError("Token budget exceeded")

        logger.info(f"[Router] Routing request for Node '{node_name}' to Model '{model}'")

        if self.simulated:
            return await self._simulate_response(node_name, messages)

        extra_headers = {
            "HTTP-Referer": "https://github.com/google-deepmind/antigravity",
            "X-Title": "Arena Cognitive Agent"
        }

        try:
            # Set default max_tokens to prevent OpenRouter 402 Payment Required on low-credit accounts
            resolved_max_tokens = max_tokens if max_tokens is not None else 2000
            
            kwargs = {
                "model": model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": resolved_max_tokens,
                "extra_headers": extra_headers
            }
            if response_format:
                kwargs["response_format"] = response_format

            response = await self.client.chat.completions.create(**kwargs)
            
            content = response.choices[0].message.content or ""
            
            # Record token usage
            prompt_tokens = response.usage.prompt_tokens if response.usage else 0
            completion_tokens = response.usage.completion_tokens if response.usage else 0
            
            if self.token_manager:
                self.token_manager.record_usage(model, prompt_tokens, completion_tokens)
                
            return content

        except Exception as e:
            logger.error(f"[Router] OpenRouter request failed: {e}")
            raise e

    async def _simulate_response(self, node_name: str, messages: List[Dict[str, str]]) -> str:
        """
        Provides mock responses for local testing/verification without API keys.
        """
        # Get the last message content
        last_msg = messages[-1]["content"] if messages else ""
        logger.info(f"[Simulation] Simulating output for node '{node_name}'")
        
        # Add mock usage tokens
        if self.token_manager:
            model = DEFAULT_MODELS.get(node_name, "simulation-model")
            self.token_manager.record_usage(model, 150, 250)

        if node_name == "evaluation":
            # Return JSON structure for evaluation
            return json.dumps({
                "category": "coding" if "code" in last_msg.lower() or "python" in last_msg.lower() else "general",
                "complexity": "easy",
                "confidence": 0.9,
                "estimated_tokens": 5000,
                "required_tools": ["python_runner"],
                "need_search": False,
                "need_reflection": False
            })
        elif node_name == "judge":
            return json.dumps({
                "confidence_score": 0.95,
                "is_correct": True,
                "feedback": "The simulated solution is correct and verified."
            })
        elif node_name == "planning":
            return "Simulated Plan:\n1. Understand the simulated request.\n2. Formulate correct mock output."
        elif node_name == "coding":
            # Extract prompt requirements
            return "```python\n# Simulated python response\nprint('Hello World')\n```"
        else:
            return f"This is a simulated response from the '{node_name}' node in the agent cognitive loop."
