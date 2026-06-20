import logging
from typing import Dict, Any

logger = logging.getLogger("arena_agent.token_manager")

class TokenBudgetManager:
    """
    Tracks token consumption (prompt and completion) and handles budgets.
    """
    def __init__(self, token_limit: int):
        self.token_limit = token_limit
        self.prompt_tokens_used = 0
        self.completion_tokens_used = 0
        self.cost_estimate = 0.0  # Simple tracking in USD

    def record_usage(self, model: str, prompt_tokens: int, completion_tokens: int):
        self.prompt_tokens_used += prompt_tokens
        self.completion_tokens_used += completion_tokens
        
        # Simple approximate pricing per 1M tokens for logging/estimation
        # We can dynamically estimate cost
        price_per_1m_input = 0.15
        price_per_1m_output = 0.60
        
        if "pro" in model or "r1" in model or "o1" in model:
            price_per_1m_input = 2.50
            price_per_1m_output = 10.00
        elif "coder" in model or "70b" in model:
            price_per_1m_input = 0.70
            price_per_1m_output = 0.90

        added_cost = (prompt_tokens * price_per_1m_input + completion_tokens * price_per_1m_output) / 1_000_000
        self.cost_estimate += added_cost
        
        logger.info(
            f"[Tokens] Added usage for {model}: Input={prompt_tokens}, Output={completion_tokens}. "
            f"Total used: {self.total_tokens_used()}/{self.token_limit} ({self.percent_consumed():.1f}%)"
        )

    def total_tokens_used(self) -> int:
        return self.prompt_tokens_used + self.completion_tokens_used

    def is_budget_exceeded(self) -> bool:
        return self.total_tokens_used() >= self.token_limit

    def percent_consumed(self) -> float:
        if self.token_limit <= 0:
            return 0.0
        return (self.total_tokens_used() / self.token_limit) * 100

    def get_summary(self) -> Dict[str, Any]:
        return {
            "token_limit": self.token_limit,
            "prompt_tokens": self.prompt_tokens_used,
            "completion_tokens": self.completion_tokens_used,
            "total_tokens": self.total_tokens_used(),
            "percent_consumed": self.percent_consumed(),
            "cost_estimate_usd": round(self.cost_estimate, 6),
            "budget_exceeded": self.is_budget_exceeded()
        }
