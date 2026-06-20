import unittest
from arena_agent.models.token_manager import TokenBudgetManager

class TestTokenBudgetManager(unittest.TestCase):
    def test_usage_tracking(self):
        manager = TokenBudgetManager(token_limit=1000)
        manager.record_usage("simulation-model", prompt_tokens=200, completion_tokens=300)
        
        self.assertEqual(manager.total_tokens_used(), 500)
        self.assertEqual(manager.percent_consumed(), 50.0)
        self.assertFalse(manager.is_budget_exceeded())
        
    def test_budget_exceeded(self):
        manager = TokenBudgetManager(token_limit=1000)
        manager.record_usage("simulation-model", prompt_tokens=600, completion_tokens=500)
        
        self.assertTrue(manager.is_budget_exceeded())
        self.assertGreater(manager.percent_consumed(), 100.0)

if __name__ == "__main__":
    unittest.main()
