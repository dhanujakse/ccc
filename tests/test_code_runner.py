import unittest
from arena_agent.tools.code_runner import execute_code

class TestCodeRunner(unittest.TestCase):
    def test_python_execution(self):
        code = "print('Hello ' + 'Python')"
        res = execute_code(code, "python")
        
        self.assertTrue(res["success"])
        self.assertEqual(res["exit_code"], 0)
        self.assertEqual(res["stdout"].strip(), "Hello Python")
        self.assertEqual(res["stderr"].strip(), "")

    def test_typescript_execution(self):
        code = "const val: string = 'Hello TypeScript';\nconsole.log(val);"
        res = execute_code(code, "typescript")
        
        print("\nTypeScript run result:")
        print("Success:", res["success"])
        print("Exit code:", res["exit_code"])
        print("Stdout:", repr(res["stdout"]))
        print("Stderr:", repr(res["stderr"]))
        
        self.assertTrue(res["success"])
        self.assertEqual(res["exit_code"], 0)
        self.assertEqual(res["stdout"].strip(), "Hello TypeScript")
        self.assertEqual(res["stderr"].strip(), "")

if __name__ == "__main__":
    unittest.main()
