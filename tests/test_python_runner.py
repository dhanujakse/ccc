import unittest
from arena_agent.tools.python_runner import execute_python_code

class TestPythonRunner(unittest.TestCase):
    def test_successful_execution(self):
        code = "print('Hello ' + 'World')"
        res = execute_python_code(code)
        
        self.assertTrue(res["success"])
        self.assertEqual(res["exit_code"], 0)
        self.assertEqual(res["stdout"].strip(), "Hello World")
        self.assertEqual(res["stderr"].strip(), "")

    def test_failing_execution(self):
        code = "raise ValueError('Simulated test failure')"
        res = execute_python_code(code)
        
        self.assertFalse(res["success"])
        self.assertNotEqual(res["exit_code"], 0)
        self.assertIn("ValueError", res["stderr"])

if __name__ == "__main__":
    unittest.main()
