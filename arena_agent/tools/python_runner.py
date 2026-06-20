import logging
from typing import Dict, Any
from arena_agent.tools.code_runner import execute_code

logger = logging.getLogger("arena_agent.tools.python_runner")

def execute_python_code(code: str) -> Dict[str, Any]:
    """
    Deprecated: Use execute_code from code_runner instead.
    Executes a block of Python code.
    """
    return execute_code(code, "python")
