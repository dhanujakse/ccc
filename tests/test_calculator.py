import unittest
from arena_agent.tools.calculator import evaluate_expression

class TestCalculator(unittest.TestCase):
    def test_basic_math(self):
        self.assertEqual(evaluate_expression("2 + 2"), "4")
        self.assertEqual(evaluate_expression("10 * 5"), "50")
        self.assertEqual(evaluate_expression("10 / 2"), "5.0")
        self.assertEqual(evaluate_expression("2 ** 3"), "8")
        
    def test_negative_numbers(self):
        self.assertEqual(evaluate_expression("-5 + 10"), "5")
        
    def test_safety_check(self):
        # Arbitrary code execution block should fail or error out gracefully
        result = evaluate_expression("__import__('os').system('echo hello')")
        self.assertTrue(result.startswith("Error:"))

if __name__ == "__main__":
    unittest.main()
